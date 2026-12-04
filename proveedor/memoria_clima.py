from collections.abc import Callable
from dataclasses import asdict
from datetime import UTC, date, datetime, timedelta
from typing import Protocol

from dominio.zonas import Zona
from proveedor.consulta import ERRORES
from proveedor.open_meteo import OpenMeteo
from proveedor.variables import Clima

NOMBRE = "open_meteo"


class Memoria(Protocol):
    def recuerdo(self, nombre: str) -> dict | None: ...

    def recordar(self, nombre: str, contenido: dict) -> None: ...


class ClimaGuardado:
    def __init__(self, open_meteo: OpenMeteo, memoria: Memoria, vigencia_s: int, hoy: Callable[[], date]):
        self._open_meteo, self._memoria = open_meteo, memoria
        self._vigencia, self._hoy = timedelta(seconds=vigencia_s), hoy

    def pronostico(self, zonas: list[Zona]) -> dict[str, Clima]:
        recuerdo = self._memoria.recuerdo(NOMBRE)
        if recuerdo and datetime.now(UTC) - datetime.fromisoformat(recuerdo["guardado_en"]) < self._vigencia:
            return leer(recuerdo["contenido"])
        try:
            climas = self._open_meteo.pronostico(zonas)
        except ERRORES:
            if recuerdo and self._cubre_manana(recuerdo["contenido"]):
                return leer(recuerdo["contenido"])
            raise
        self._memoria.recordar(NOMBRE, {zona: asdict(clima) for zona, clima in climas.items()})
        return climas

    def _cubre_manana(self, contenido: dict) -> bool:
        manana = (self._hoy() + timedelta(days=1)).isoformat()
        return all(manana in clima["fechas"] for clima in contenido.values())


def leer(contenido: dict) -> dict[str, Clima]:
    return {zona: Clima(**clima) for zona, clima in contenido.items()}
