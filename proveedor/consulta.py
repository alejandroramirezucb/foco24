import time
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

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
    fallos: int = 0

    def pendiente(self) -> dict | None:
        if time.monotonic() - self.ultima > self.cada_s:
            self.informe = self._ejecutar()
        elif time.monotonic() - self.informado < REPETICION_S:
            return None
        self.informado = time.monotonic()
        return self.informe

    def _ejecutar(self) -> dict:
        arranque, inicio = time.monotonic(), time.perf_counter()
        momento = datetime.now(UTC)
        try:
            resumen, estado, proxima = self.leer(), "actualizada", momento + timedelta(seconds=self.cada_s)
            self.ultima, self.respuesta_en, self.fallos = arranque, momento.isoformat(), 0
        except ERRORES as error:
            resumen, estado = motivo(error), "sin_respuesta"
            espera = min(REINTENTO_S * 2**self.fallos, self.cada_s)
            proxima = datetime.now(UTC) + timedelta(seconds=espera)
            self.ultima, self.fallos = time.monotonic() - self.cada_s + espera, self.fallos + 1
        return {
            "nombre": self.nombre,
            "estado": estado,
            "duracion_ms": round((time.perf_counter() - inicio) * 1000, 1),
            "cada_s": self.cada_s,
            "resumen": resumen,
            "intento_en": momento.isoformat(),
            "respuesta_en": self.respuesta_en,
            "proxima_en": proxima.isoformat(),
        }


def motivo(error: Exception) -> str:
    if isinstance(error, httpx.HTTPStatusError):
        try:
            return f"{error.response.status_code}: {error.response.json()['reason']}"
        except (ValueError, KeyError, TypeError, httpx.StreamError):
            return f"{error.response.status_code}: {error.response.reason_phrase}"
    return str(error)
