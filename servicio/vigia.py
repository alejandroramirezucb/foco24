from collections import deque

import pandas as pd

from dominio.esquema import POR_NOMBRE

VIGILADAS = ["temperatura_max", "humedad_min", "deficit_vapor", "dias_sin_lluvia"]
VENTANA = 30
MINIMO = 20
DESVIO_ALERTA = 1.0


class Vigia:
    def __init__(self, referencia: pd.DataFrame):
        por_mes = referencia.groupby("mes")[VIGILADAS]
        self._medias = por_mes.mean()
        self._desvios = por_mes.std().replace(0, 1)
        self._ventana: deque[dict] = deque(maxlen=VENTANA)

    def observar(self, datos: dict) -> list[dict]:
        if datos.get("mes") in self._medias.index:
            self._ventana.append(datos)
        if len(self._ventana) < MINIMO:
            return []
        reciente = pd.DataFrame(self._ventana)
        meses = reciente["mes"]
        desvios = (reciente[VIGILADAS] - self._medias.loc[meses].values) / self._desvios.loc[meses].values
        desplazamiento = desvios.mean()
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
