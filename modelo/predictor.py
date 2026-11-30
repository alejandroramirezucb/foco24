from dataclasses import dataclass

import numpy as np
import pandas as pd

from dominio.esquema import NOMBRES, POR_NOMBRE
from modelo.repositorio import ModeloCargado

RAZONES_VISIBLES = 4


@dataclass(frozen=True)
class Razon:
    variable: str
    etiqueta: str
    valor: float | None
    unidad: str
    aporte: float


class Predictor:
    def __init__(self, modelo: ModeloCargado):
        self._pipeline = modelo.pipeline
        self._usar_un_hilo()
        self._medianas = modelo.referencia[list(NOMBRES)].median().to_numpy(dtype=float)
        self._diagonal = np.arange(len(NOMBRES))

    def predecir(self, datos: dict) -> tuple[float, list[Razon]]:
        filas = self._filas_contrafactuales(datos)
        probabilidades = self._pipeline.predict_proba(filas)[:, 1]
        base = float(probabilidades[0])
        aportes = base - probabilidades[1:]
        return base, self._razones(datos, aportes)

    def _usar_un_hilo(self) -> None:
        nombre, estimador = self._pipeline.steps[-1]
        if "n_jobs" in estimador.get_params():
            self._pipeline.set_params(**{f"{nombre}__n_jobs": 1})

    def _filas_contrafactuales(self, datos: dict) -> pd.DataFrame:
        original = np.array([np.nan if datos.get(nombre) is None else datos[nombre] for nombre in NOMBRES],
                            dtype=float)
        filas = np.tile(original, (len(NOMBRES) + 1, 1))
        filas[self._diagonal + 1, self._diagonal] = self._medianas
        return pd.DataFrame(filas, columns=list(NOMBRES))

    def _razones(self, datos: dict, aportes: np.ndarray) -> list[Razon]:
        orden = np.argsort(-np.abs(aportes))[:RAZONES_VISIBLES]
        return [self._razon(NOMBRES[i], datos.get(NOMBRES[i]), aportes[i]) for i in orden]

    @staticmethod
    def _razon(nombre: str, valor: float | None, aporte: float) -> Razon:
        variable = POR_NOMBRE[nombre]
        return Razon(nombre, variable.etiqueta, valor, variable.unidad, round(float(aporte) * 100, 2))
