from collections import Counter
from math import floor

NORTE, OESTE, SUR, ESTE = -13.0, -65.0, -21.0, -57.0
LADO = 0.5
VECINDAD = [(df, dc) for df in (-1, 0, 1) for dc in (-1, 0, 1) if (df, dc) != (0, 0)]

Celda = tuple[int, int]


def dentro(latitud: float, longitud: float) -> bool:
    return SUR < latitud <= NORTE and OESTE <= longitud < ESTE


def celda(latitud: float, longitud: float) -> Celda:
    return floor((NORTE - latitud) / LADO), floor((longitud - OESTE) / LADO)


def centro(fila: int, columna: int) -> tuple[float, float]:
    return round(NORTE - (fila + 0.5) * LADO, 2), round(OESTE + (columna + 0.5) * LADO, 2)


class Conteo:
    def __init__(self, puntos: list[tuple[float, float]], pesos: list[float] | None = None):
        self._por_celda = Counter()
        for (lat, lon), peso in zip(puntos, pesos or [1] * len(puntos), strict=True):
            if dentro(lat, lon):
                self._por_celda[celda(lat, lon)] += peso

    def en(self, fila: int, columna: int) -> float:
        return self._por_celda[(fila, columna)]

    def vecinos(self, fila: int, columna: int) -> float:
        return sum(self._por_celda[(fila + df, columna + dc)] for df, dc in VECINDAD)
