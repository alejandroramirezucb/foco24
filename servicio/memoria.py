from datetime import UTC, datetime

from fastapi import APIRouter, HTTPException

from servicio.almacen import Almacen

RECORDABLES = {"open_meteo"}


def crear_rutas_memoria(almacen: Almacen) -> APIRouter:
    rutas = APIRouter(prefix="/api/memoria")

    def conocido(nombre: str) -> str:
        if nombre not in RECORDABLES:
            raise HTTPException(status_code=404, detail=f"No se recuerda {nombre}")
        return nombre

    @rutas.get("/{nombre}")
    def leer(nombre: str) -> dict:
        recuerdo = almacen.recuerdo(conocido(nombre))
        if recuerdo is None:
            raise HTTPException(status_code=404, detail=f"Aún no hay nada guardado de {nombre}")
        return recuerdo

    @rutas.put("/{nombre}")
    def guardar(nombre: str, contenido: dict) -> dict:
        guardado_en = datetime.now(UTC).isoformat()
        almacen.recordar(conocido(nombre), guardado_en, contenido)
        return {"guardado_en": guardado_en}

    return rutas
