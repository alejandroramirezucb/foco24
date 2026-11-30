from collections import deque

import numpy as np
import pandas as pd

from dominio.esquema import POR_NOMBRE

VIGILADAS = ["temperatura_max", "humedad_min", "deficit_vapor", "dias_sin_lluvia"]
VENTANA = 30
MINIMO = 20
DESVIO_ALERTA = 1.0


class Vigia:
    def __init__(self, referencia: pd.DataFrame):
        por_mes = referencia.groupby("mes")[VIGILADAS]
        medias, desvios = por_mes.mean(), por_mes.std().replace(0, 1)
        self._medias = {int(mes): fila.to_numpy(dtype=float) for mes, fila in medias.iterrows()}
        self._desvios = {int(mes): fila.to_numpy(dtype=float) for mes, fila in desvios.iterrows()}
        self._ventana: deque[np.ndarray] = deque(maxlen=VENTANA)

    def observar(self, datos: dict) -> list[dict]:
        mes = datos.get("mes")
        if mes is not None and int(mes) in self._medias:
            valores = np.array([np.nan if datos.get(nombre) is None else datos[nombre] for nombre in VIGILADAS],
                               dtype=float)
            self._ventana.append((valores - self._medias[int(mes)]) / self._desvios[int(mes)])
        if len(self._ventana) < MINIMO:
            return []
        desplazamiento = pd.Series(np.nanmean(np.vstack(self._ventana), axis=0), index=VIGILADAS)
        fuera = desplazamiento[desplazamiento.abs() > DESVIO_ALERTA]
        return [self._alerta(fuera)] if len(fuera) else []

    @staticmethod
    def _alerta(fuera: pd.Series) -> dict:
        partes = [
            f"{POR_NOMBRE[nombre].etiqueta.lower()} {valor:+.1f}".replace(".", ",")
            for nombre, valor in fuera.items()
        ]
        return {
            "tipo": "deriva",
            "variables": list(fuera.index),
            "mensaje": f"Lejos del entrenamiento en desvíos: {'; '.join(partes)}",
        }
