import time
from collections.abc import Callable

PASO_S = 0.5


def esperar(segundos: float, cambio: Callable[[], bool], dormir: Callable[[float], None] = time.sleep,
            paso: float = PASO_S) -> None:
    restante = segundos
    while restante > 0 and not cambio():
        tramo = min(paso, restante)
        dormir(tramo)
        restante -= tramo
