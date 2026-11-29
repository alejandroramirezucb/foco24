import json
from dataclasses import dataclass
from pathlib import Path

import joblib
import pandas as pd

from dominio.esquema import NOMBRES
from dominio.riesgo import Umbrales

ARCHIVO_ACTUAL = "actual.txt"


@dataclass(frozen=True)
class ModeloCargado:
    version: str
    pipeline: object
    ficha: dict
    referencia: pd.DataFrame

    @property
    def umbrales(self) -> Umbrales:
        return Umbrales(**self.ficha["umbrales"])


def guardar(directorio: Path, version: str, pipeline, ficha: dict, referencia: pd.DataFrame) -> Path:
    destino = directorio / version
    destino.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, destino / "pipeline.joblib")
    (destino / "ficha.json").write_text(json.dumps(ficha, ensure_ascii=False, indent=2), encoding="utf-8")
    referencia[list(NOMBRES)].to_csv(destino / "referencia.csv", index=False)
    (directorio / ARCHIVO_ACTUAL).write_text(version, encoding="utf-8")
    return destino


def version_actual(directorio: Path) -> str:
    return (directorio / ARCHIVO_ACTUAL).read_text(encoding="utf-8").strip()


def leer_referencia(directorio: Path) -> pd.DataFrame:
    return pd.read_csv(directorio / version_actual(directorio) / "referencia.csv")


def cargar(directorio: Path) -> ModeloCargado:
    version = version_actual(directorio)
    origen = directorio / version
    ficha = json.loads((origen / "ficha.json").read_text(encoding="utf-8"))
    if tuple(ficha["variables"]) != NOMBRES:
        raise ValueError(f"El modelo {version} no usa el esquema vigente")
    return ModeloCargado(
        version=version,
        pipeline=joblib.load(origen / "pipeline.joblib"),
        ficha=ficha,
        referencia=leer_referencia(directorio),
    )
