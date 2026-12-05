import threading
import time
from collections import deque
from datetime import datetime
from itertools import pairwise
from statistics import median
from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

HISTORIA = 20
VIGENCIA_S = 180


class EstadoFuente(BaseModel):
    nombre: str
    estado: Literal["actualizada", "sin_respuesta"]
    duracion_ms: float
    cada_s: int
    resumen: str
    intento_en: datetime
    respuesta_en: datetime | None = None
    proxima_en: datetime | None = None
    sesion: str | None = None


class Fuentes:
    def __init__(self, reloj=time.monotonic):
        self._reloj = reloj
        self._ultimos: dict[str, dict] = {}
        self._recibidos: dict[str, float] = {}
        self._respuestas: dict[str, deque[datetime]] = {}
        self._sesiones: dict[str, str | None] = {}
        self._candado = threading.Lock()

    def registrar(self, estado: EstadoFuente) -> dict:
        with self._candado:
            return self._registrar(estado)

    def _registrar(self, estado: EstadoFuente) -> dict:
        if self._sesiones.get(estado.nombre, estado.sesion) != estado.sesion:
            self._respuestas.pop(estado.nombre, None)
        self._sesiones[estado.nombre] = estado.sesion
        respuestas = self._respuestas.setdefault(estado.nombre, deque(maxlen=HISTORIA))
        if estado.respuesta_en and (not respuestas or respuestas[-1] != estado.respuesta_en):
            respuestas.append(estado.respuesta_en)
        self._recibidos[estado.nombre] = self._reloj()
        self._ultimos[estado.nombre] = {
            **estado.model_dump(mode="json"),
            "intervalo_s": intervalo_mediano(list(respuestas)),
        }
        return self._ultimos[estado.nombre]

    def listar(self) -> list[dict]:
        ahora = self._reloj()
        with self._candado:
            return [estado for nombre, estado in self._ultimos.items() if ahora - self._recibidos[nombre] <= VIGENCIA_S]


def intervalo_mediano(momentos: list[datetime]) -> float | None:
    pasos = [(despues - antes).total_seconds() for antes, despues in pairwise(momentos)]
    return round(median(pasos), 1) if pasos else None


def crear_rutas_fuentes(fuentes: Fuentes) -> APIRouter:
    rutas = APIRouter(prefix="/api/fuentes")

    @rutas.post("", status_code=201)
    def recibir(estado: EstadoFuente) -> dict:
        return fuentes.registrar(estado)

    @rutas.get("")
    def listar() -> list[dict]:
        return fuentes.listar()

    return rutas
