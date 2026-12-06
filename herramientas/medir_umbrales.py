import json
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import precision_recall_curve

RAIZ = Path(__file__).resolve().parents[1]
METAS_SENSIBILIDAD = [0.70, 0.75, 0.80, 0.85, 0.90]
RAZONES_DE_COSTO = [0.5, 1.0, 1.5, 2.0, 3.0, 5.0]
ALTO = 0.38


def redondear(valor: float) -> float:
    return float(Decimal(str(valor)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def umbral_por_sensibilidad(y: np.ndarray, prob: np.ndarray, meta: float) -> float:
    _, sensibilidad, cortes = precision_recall_curve(y, prob)
    return redondear(cortes[np.where(sensibilidad[:-1] >= meta)[0].max()])


def umbral_por_costo(y: np.ndarray, prob: np.ndarray, razon: float) -> float:
    cortes = np.unique(np.round(prob, 2))
    costos = [razon * ((prob < c) & (y == 1)).sum() + ((prob >= c) & (y == 0)).sum() for c in cortes]
    return float(cortes[int(np.argmin(costos))])


def efecto(y: np.ndarray, prob: np.ndarray, corte: float, dias: int) -> dict:
    marca = prob >= corte
    aciertos = int((marca & (y == 1)).sum())
    return {"zona_dias_marcados_pct": 100 * marca.mean(), "zonas_por_dia": marca.sum() / dias,
            "focos_cubiertos_pct": 100 * aciertos / y.sum(), "precision_pct": 100 * aciertos / marca.sum(),
            "focos_sin_marca_pct": 100 * (1 - aciertos / y.sum())}


def tasa_entre(y: np.ndarray, prob: np.ndarray, desde: float, hasta: float) -> float:
    franja = (prob >= desde) & (prob < hasta)
    return 100 * y[franja].mean() if franja.any() else float("nan")


def medio(y_ent, oof, y_pru, prob_pru, dias_ent, dias_pru) -> dict:
    filas, anterior = {}, None
    for meta in METAS_SENSIBILIDAD:
        corte = umbral_por_sensibilidad(y_ent, oof, meta)
        fila = {"umbral": corte, "validacion": efecto(y_ent, oof, corte, dias_ent),
                "prueba": efecto(y_pru, prob_pru, corte, dias_pru),
                "franja_medio_validacion_pct": tasa_entre(y_ent, oof, corte, ALTO),
                "franja_medio_prueba_pct": tasa_entre(y_pru, prob_pru, corte, ALTO)}
        if anterior is not None:
            fila["tasa_agregada_validacion_pct"] = tasa_entre(y_ent, oof, corte, anterior)
            fila["tasa_agregada_prueba_pct"] = tasa_entre(y_pru, prob_pru, corte, anterior)
        filas[f"{round(100 * meta)}"], anterior = fila, corte
    return filas


def costo(y_ent, oof, y_pru, prob_pru, dias_ent, dias_pru) -> dict:
    filas = {}
    for razon in RAZONES_DE_COSTO:
        corte = umbral_por_costo(y_ent, oof, razon)
        filas[str(razon)] = {"umbral": corte, "umbral_teorico": 1 / (1 + razon),
                             "validacion": efecto(y_ent, oof, corte, dias_ent),
                             "prueba": efecto(y_pru, prob_pru, corte, dias_pru)}
    return filas


def razon_implicita(y: np.ndarray, prob: np.ndarray) -> dict:
    razones = np.round(np.arange(0.5, 5.01, 0.05), 2)
    elegidos = [r for r in razones if abs(umbral_por_costo(y, prob, r) - ALTO) < 0.005]
    return {"teorica": (1 - ALTO) / ALTO, "rango_que_elige_0_38": [min(elegidos), max(elegidos)] if elegidos else None}


def main() -> None:
    p = joblib.load(RAIZ / "datos" / "particiones.joblib")
    candidato = joblib.load(RAIZ / "datos" / "candidatos" / "xgboost.joblib")
    y_ent, y_pru = np.asarray(p["y_ent"]), np.asarray(p["y_pru"])
    oof, prob_pru = candidato["oof"], candidato["prob_pru"]
    dias_ent = int(p["info_ent"]["fecha"].nunique())
    dias_pru = int(p["info_pru"]["fecha"].nunique())
    argumentos = (y_ent, oof, y_pru, prob_pru, dias_ent, dias_pru)
    salida = {"tasa_base_validacion_pct": 100 * y_ent.mean(), "tasa_base_prueba_pct": 100 * y_pru.mean(),
              "medio": medio(*argumentos), "costo": costo(*argumentos), "razon_implicita": razon_implicita(y_ent, oof)}
    texto = json.dumps(salida, indent=1)
    print(texto)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(texto, encoding="utf-8")


if __name__ == "__main__":
    main()
