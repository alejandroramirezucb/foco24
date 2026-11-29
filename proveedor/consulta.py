import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime

import httpx

ERRORES = (httpx.HTTPError, KeyError, ValueError)
REINTENTO_S = 60
REPETICION_S = 60


@dataclass
class Consulta:
    nombre: str
    cada_s: int
    leer: Callable[[], str]
    ultima: float = float("-inf")
    informado: float = float("-inf")
    respuesta_en: str | None = None
    informe: dict | None = None

    def pendiente(self) -> dict | None:
        if time.monotonic() - self.ultima > self.cada_s:
            self.informe = self._ejecutar()
        elif time.monotonic() - self.informado < REPETICION_S:
            return None
        self.informado = time.monotonic()
        return self.informe

    def _ejecutar(self) -> dict:
        arranque, inicio = time.monotonic(), time.perf_counter()
        momento = datetime.now(UTC).isoformat()
        try:
            resumen, estado = self.leer(), "actualizada"
            self.ultima, self.respuesta_en = arranque, momento
        except ERRORES as error:
            resumen, estado = str(error), "sin_respuesta"
            self.ultima = time.monotonic() - self.cada_s + REINTENTO_S
        return {
            "nombre": self.nombre,
            "estado": estado,
            "duracion_ms": round((time.perf_counter() - inicio) * 1000, 1),
            "cada_s": self.cada_s,
            "resumen": resumen,
            "intento_en": momento,
            "respuesta_en": self.respuesta_en,
        }
