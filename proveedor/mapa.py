import time
from collections.abc import Callable
from datetime import UTC, datetime

from dominio.grilla import celda
from dominio.zonas import Zona
from proveedor.inpe import Foco

PRECISION = 2
REPETICION_S = 60


def puntos_en_zonas(focos: list[Foco], zonas: list[Zona]) -> list[list[float]]:
    celdas = {(zona.fila, zona.columna) for zona in zonas}
    puntos = {(round(foco.latitud, PRECISION), round(foco.longitud, PRECISION))
              for foco in focos if celda(foco.latitud, foco.longitud) in celdas}
    return [list(punto) for punto in sorted(puntos)]


class Mapa:
    def __init__(self, zonas: list[Zona], publicar: Callable[[dict], None]):
        self._zonas = zonas
        self._publicar = publicar
        self._cuerpo: dict | None = None
        self._publicado = float("-inf")

    def cargar(self, focos: list[Foco]) -> None:
        self._cuerpo = {"fuente": "inpe", "actualizado_en": datetime.now(UTC).isoformat(),
                        "puntos": puntos_en_zonas(focos, self._zonas)}
        self._publicado = float("-inf")

    def publicar(self) -> None:
        if self._cuerpo and time.monotonic() - self._publicado >= REPETICION_S:
            self._publicado = time.monotonic()
            self._publicar(self._cuerpo)
