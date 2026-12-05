from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel, Field

from dominio.calibracion import CLIMAS, ESCENARIOS, FUEGOS, FUENTES_DE_DATOS, RITMOS


class Calibracion(BaseModel):
    mes: int | None = Field(default=None, ge=1, le=12)
    clima: Literal[tuple(CLIMAS)] = "normal"
    fuego: Literal[FUEGOS] = "natural"
    fallas: Literal[ESCENARIOS] = "normal"
    ritmo: Literal[tuple(RITMOS)] = "normal"
    fuente: Literal[FUENTES_DE_DATOS] = "real"


def crear_rutas_generador() -> APIRouter:
    rutas = APIRouter(prefix="/api/generador")
    actual = Calibracion()

    @rutas.get("")
    def leer() -> Calibracion:
        return actual

    @rutas.put("")
    def calibrar(calibracion: Calibracion) -> Calibracion:
        nonlocal actual
        actual = calibracion
        return actual

    return rutas
