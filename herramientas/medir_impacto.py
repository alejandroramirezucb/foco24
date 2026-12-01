import json
import sys
from pathlib import Path

import joblib
import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
ALTO = 0.38


def resumir(marca: np.ndarray, y: np.ndarray, dias: int) -> dict:
    focos = int(y.sum())
    aciertos = int((marca & (y == 1)).sum())
    return {"alertas": int(marca.sum()), "alertas_por_dia": float(marca.sum() / dias), "aciertos": aciertos,
            "falsas": int(marca.sum()) - aciertos, "perdidos": focos - aciertos,
            "cubiertos_pct": 100 * aciertos / focos, "precision_pct": 100 * aciertos / marca.sum()}


def reglas(X, prob: np.ndarray) -> dict:
    mapa_de_hoy = (X["viirs_hoy"] > 0).to_numpy()
    misma_carga = np.zeros(len(prob), dtype=bool)
    misma_carga[np.argsort(-prob)[: int(mapa_de_hoy.sum())]] = True
    return {"mapa_de_hoy": mapa_de_hoy, "modelo": prob >= ALTO, "modelo_misma_carga": misma_carga}


def por_mes(marcas: dict, y: np.ndarray, meses: np.ndarray) -> dict:
    return {int(m): {"focos": int(y[meses == m].sum()),
                     "modelo": int((marcas["modelo"] & (y == 1))[meses == m].sum()),
                     "mapa": int((marcas["mapa_de_hoy"] & (y == 1))[meses == m].sum())}
            for m in range(1, 13)}


def medir(X, y, prob: np.ndarray, info) -> dict:
    y = np.asarray(y)
    dias = int(info["fecha"].nunique())
    marcas = reglas(X, prob)
    fila = {"zona_dias": len(y), "focos": int(y.sum()), "dias": dias}
    fila |= {nombre: resumir(marca, y, dias) for nombre, marca in marcas.items()}
    fila["por_mes"] = por_mes(marcas, y, info["fecha"].dt.month.to_numpy())
    return fila


def main() -> None:
    p = joblib.load(RAIZ / "datos" / "particiones.joblib")
    candidato = joblib.load(RAIZ / "datos" / "candidatos" / "xgboost.joblib")
    salida = {"prueba": medir(p["X_pru"], p["y_pru"], candidato["prob_pru"], p["info_pru"]),
              "comprobacion": medir(p["X_comp"], p["y_comp"], candidato["prob_comp"], p["info_comp"])}
    texto = json.dumps(salida, indent=1)
    print(texto)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(texto, encoding="utf-8")


if __name__ == "__main__":
    main()
