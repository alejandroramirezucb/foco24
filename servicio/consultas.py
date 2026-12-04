from typing import Literal

from fastapi import APIRouter, Response

from servicio.almacen import Almacen
from servicio.exportacion import a_csv
from servicio.filtro import Filtro

MAXIMO_PANEL = 500
MAXIMO_EXPORTACION = 20000
Nivel = Literal["bajo", "medio", "alto"]


def crear_consultas(almacen: Almacen, zonas_de: dict[str, tuple[str, ...]]) -> APIRouter:
    rutas = APIRouter(prefix="/api")

    def filtro(provincia: str | None, nivel: str | None, zona: str | None) -> Filtro:
        return Filtro(zonas_de.get(provincia, ()) if provincia else None, nivel, zona)

    @rutas.get("/historial")
    def historial(limite: int = 120, provincia: str | None = None, nivel: Nivel | None = None,
                  zona: str | None = None) -> list[dict]:
        return almacen.recientes(min(max(limite, 1), MAXIMO_PANEL), filtro(provincia, nivel, zona))

    @rutas.get("/historial.csv")
    def exportar(provincia: str | None = None, nivel: Nivel | None = None, zona: str | None = None) -> Response:
        eventos = almacen.recientes(MAXIMO_EXPORTACION, filtro(provincia, nivel, zona))
        return Response(a_csv(eventos), media_type="text/csv; charset=utf-8",
                        headers={"Content-Disposition": 'attachment; filename="foco24_historial.csv"'})

    @rutas.get("/zonas/ultimas")
    def ultimas() -> list[dict]:
        return almacen.ultimos_por_zona()

    @rutas.get("/estado")
    def estado() -> dict:
        return {"registros": almacen.total()}

    return rutas
