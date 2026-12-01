import json
import sys
import time
from pathlib import Path

import httpx
import joblib
import numpy as np
import pandas as pd
from sklearn.metrics import (
    average_precision_score,
    f1_score,
    precision_score,
    recall_score,
)

RAIZ = Path(__file__).resolve().parents[1]
CACHE = RAIZ / "datos" / "crudos" / "pronosticos_2025"
URL = "https://previous-runs-api.open-meteo.com/v1/forecast"
HORARIAS = ["temperature_2m", "relative_humidity_2m", "precipitation", "wind_speed_10m", "vapour_pressure_deficit",
            "soil_moisture_0_to_1cm", "soil_moisture_1_to_3cm", "soil_moisture_3_to_9cm"]
CLIMA = ["temperatura_max", "humedad_min", "precipitacion", "viento_max", "deficit_vapor"]
ALTO = 0.38


def descargar(zona: dict) -> pd.DataFrame:
    archivo = CACHE / f"{zona['id']}.json"
    if not archivo.exists():
        parametros = {"latitude": zona["latitud"], "longitude": zona["longitud"], "timezone": "America/La_Paz",
                      "hourly": ",".join(f"{v}_previous_day1" for v in HORARIAS),
                      "start_date": "2025-01-01", "end_date": "2025-12-31"}
        respuesta = httpx.get(URL, params=parametros, timeout=120)
        respuesta.raise_for_status()
        archivo.write_text(respuesta.text, encoding="utf-8")
        time.sleep(1)
    horas = pd.DataFrame(json.loads(archivo.read_text(encoding="utf-8"))["hourly"])
    horas.columns = [c.replace("_previous_day1", "") for c in horas.columns]
    horas["fecha"] = pd.to_datetime(horas["time"]).dt.normalize()
    suelo = (horas["soil_moisture_0_to_1cm"] + 2 * horas["soil_moisture_1_to_3cm"] + 4 * horas["soil_moisture_3_to_9cm"]) / 7
    horas = horas.assign(suelo=suelo)
    diario = horas.groupby("fecha").agg(temperatura_max=("temperature_2m", "max"), humedad_min=("relative_humidity_2m", "min"),
                                        precipitacion=("precipitation", lambda s: s.sum(min_count=1)),
                                        viento_max=("wind_speed_10m", "max"), deficit_vapor=("vapour_pressure_deficit", "max"),
                                        humedad_suelo=("suelo", "mean"))
    return diario.assign(zona=zona["id"]).reset_index()


def metricas(y, prob) -> dict:
    alerta = prob >= ALTO
    return {"pr_auc": average_precision_score(y, prob), "precision": 100 * precision_score(y, alerta),
            "sensibilidad": 100 * recall_score(y, alerta), "f1": 100 * f1_score(y, alerta), "alertas": int(alerta.sum())}


def main() -> None:
    CACHE.mkdir(parents=True, exist_ok=True)
    p = joblib.load(RAIZ / "datos" / "particiones.joblib")
    modelo = joblib.load(RAIZ / "datos" / "candidatos" / "xgboost.joblib")["modelo"]
    zonas = {z["id"]: z for z in json.loads((RAIZ / "datos" / "zonas.json").read_text(encoding="utf-8"))}
    info = p["info_pru"].reset_index(drop=True)
    pronostico = pd.concat([descargar(zonas[z]) for z in sorted(info["zona"].unique())])
    unido = info.merge(pronostico, on=["zona", "fecha"], how="left")
    X_obs = p["X_pru"].reset_index(drop=True)
    X_pro = X_obs.copy()
    X_pro[CLIMA] = unido[CLIMA].to_numpy()
    y = np.asarray(p["y_pru"])
    salida = {"faltantes_pronostico": {v: int(X_pro[v].isna().sum()) for v in CLIMA},
              "error_medio_absoluto": {v: float((X_pro[v] - X_obs[v]).abs().mean()) for v in CLIMA},
              "observado": metricas(y, modelo.predict_proba(X_obs)[:, 1]),
              "pronosticado": metricas(y, modelo.predict_proba(X_pro)[:, 1])}
    print(json.dumps(salida, indent=1))
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(json.dumps(salida, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
