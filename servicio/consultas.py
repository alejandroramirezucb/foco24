from typing import Literal

from fastapi import APIRouter, Response

from servicio.almacen import Almacen, Filtro
from servicio.exportacion import a_csv

MAXIMO_PANEL = 500
MAXIMO_EXPORTACION = 20000
Nivel = Literal["bajo", "medio", "alto"]


def crear_consultas(almacen: Almacen) -> APIRouter:
    rutas = APIRouter(prefix="/api")

    @rutas.get("/historial")
    def historial(limite: int = 120, provincia: str | None = None, nivel: Nivel | None = None,
                  zona: str | None = None) -> list[dict]:
        return almacen.recientes(min(max(limite, 1), MAXIMO_PANEL), Filtro(provincia, nivel, zona))

    @rutas.get("/historial.csv")
    def exportar(provincia: str | None = None, nivel: Nivel | None = None, zona: str | None = None) -> Response:
        eventos = almacen.recientes(MAXIMO_EXPORTACION, Filtro(provincia, nivel, zona))
        return Response(a_csv(eventos), media_type="text/csv; charset=utf-8",
                        headers={"Content-Disposition": 'attachment; filename="foco24_historial.csv"'})

    @rutas.get("/zonas/ultimas")
    def ultimas() -> list[dict]:
        return almacen.ultimos_por_zona()

    @rutas.get("/estado")
    def estado() -> dict:
        return {"registros": almacen.total()}

    return rutas
