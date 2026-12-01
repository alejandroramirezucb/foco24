import json
import sys
from pathlib import Path

import joblib
import numpy as np
from sklearn.base import clone
from sklearn.metrics import average_precision_score, f1_score, precision_recall_curve
from sklearn.model_selection import LeaveOneGroupOut

RAIZ = Path(__file__).resolve().parents[1]
VARIABLE = "terra_noche"


def validar(modelo, X, y, grupos) -> dict:
    oof = np.zeros(len(y))
    por_anio = []
    for entrenamiento, validacion in LeaveOneGroupOut().split(X, y, grupos):
        ajustado = clone(modelo).fit(X.iloc[entrenamiento], y[entrenamiento])
        oof[validacion] = ajustado.predict_proba(X.iloc[validacion])[:, 1]
        por_anio.append(average_precision_score(y[validacion], oof[validacion]))
    precision, sensibilidad, umbrales = precision_recall_curve(y, oof)
    f1 = 2 * precision * sensibilidad / np.maximum(precision + sensibilidad, 1e-12)
    umbral = umbrales[np.argmax(f1[:-1])]
    return {"pr_auc_por_anio": por_anio, "pr_auc": float(np.mean(por_anio)),
            "f1": 100 * f1_score(y, oof >= umbral), "umbral": float(umbral)}


def main() -> None:
    p = joblib.load(RAIZ / "datos" / "particiones.joblib")
    modelo = joblib.load(RAIZ / "datos" / "candidatos" / "xgboost.joblib")["modelo"]
    X, y, grupos = p["X_ent"].reset_index(drop=True), np.asarray(p["y_ent"]), np.asarray(p["grupos"])
    sin_variable = X.assign(**{VARIABLE: 0.0})
    salida = {"con": validar(modelo, X, y, grupos), "sin": validar(modelo, sin_variable, y, grupos)}
    salida["diferencia_pr_auc_milesimas"] = 1000 * (salida["con"]["pr_auc"] - salida["sin"]["pr_auc"])
    salida["anios_a_favor"] = int(sum(a > b for a, b in zip(salida["con"]["pr_auc_por_anio"], salida["sin"]["pr_auc_por_anio"])))
    texto = json.dumps(salida, indent=1)
    print(texto)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(texto, encoding="utf-8")


if __name__ == "__main__":
    main()
