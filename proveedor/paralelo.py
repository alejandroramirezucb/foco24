from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor

HILOS = 8


def en_paralelo[T, R](funcion: Callable[[T], R], elementos: Iterable[T], hilos: int = HILOS) -> list[R]:
    elementos = list(elementos)
    if len(elementos) < 2:
        return [funcion(elemento) for elemento in elementos]
    with ThreadPoolExecutor(min(hilos, len(elementos))) as grupo:
        return list(grupo.map(funcion, elementos))
