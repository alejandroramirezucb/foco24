from datetime import datetime

from fastapi import APIRouter
from pydantic import BaseModel, Field

Punto = tuple[float, float]


class Focos(BaseModel):
    fuente: str
    actualizado_en: datetime
    puntos: list[Punto] = Field(max_length=20000)


def crear_rutas_focos() -> APIRouter:
    rutas = APIRouter(prefix="/api/focos")
    vigentes: dict[str, dict] = {}

    @rutas.post("", status_code=201)
    def recibir(focos: Focos) -> dict:
        vigentes["actual"] = focos.model_dump(mode="json")
        return {"puntos": len(focos.puntos)}

    @rutas.get("")
    def listar() -> dict:
        return vigentes.get("actual", {"fuente": None, "actualizado_en": None, "puntos": []})

    return rutas
