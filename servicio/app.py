import json
from dataclasses import asdict

from fastapi import FastAPI, HTTPException
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles

from dominio.esquema import VARIABLES
from dominio.rutas import PANEL
from servicio.almacen import Almacen
from servicio.consultas import crear_consultas
from servicio.contrato import Registro
from servicio.difusor import Difusor
from servicio.focos import crear_rutas_focos
from servicio.fuentes import Fuentes, crear_rutas_fuentes
from servicio.generador import crear_rutas_generador
from servicio.memoria import crear_rutas_memoria
from servicio.procesador import Procesador, ZonaDesconocida

LATIDO_SEGUNDOS = 15
COMPRIMIR_DESDE_BYTES = 1024


class Panel(StaticFiles):
    def file_response(self, ruta, *argumentos, **opciones):
        respuesta = super().file_response(ruta, *argumentos, **opciones)
        if str(ruta).endswith(".html"):
            respuesta.headers["Cache-Control"] = "no-cache"
        return respuesta


def crear_app(procesador: Procesador, almacen: Almacen, difusor: Difusor,
              zonas: list[dict], ficha: dict) -> FastAPI:
    app = FastAPI(title="Foco24")
    app.add_middleware(GZipMiddleware, minimum_size=COMPRIMIR_DESDE_BYTES)
    zonas_de = {provincia: tuple(zona["id"] for zona in zonas if provincia in zona["provincias"])
                for provincia in sorted({nombre for zona in zonas for nombre in zona["provincias"]})}
    app.include_router(crear_consultas(almacen, zonas_de))
    app.include_router(crear_rutas_fuentes(Fuentes()))
    app.include_router(crear_rutas_generador())
    app.include_router(crear_rutas_focos())
    app.include_router(crear_rutas_memoria(almacen))

    @app.post("/api/registros", status_code=201)
    def recibir(registro: Registro) -> dict:
        try:
            return procesador.procesar(registro)
        except ZonaDesconocida as error:
            raise HTTPException(status_code=422, detail=str(error)) from error

    @app.get("/api/configuracion")
    def configuracion() -> dict:
        return {
            "zonas": zonas,
            "variables": [asdict(variable) for variable in VARIABLES],
            "umbrales": ficha["umbrales"],
            "modelo": ficha,
        }

    @app.get("/api/eventos")
    async def eventos() -> StreamingResponse:
        return StreamingResponse(_flujo(difusor), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache"})

    if PANEL.exists():
        app.mount("/", Panel(directory=PANEL, html=True), name="panel")
    return app


async def _flujo(difusor: Difusor):
    yield "retry: 2000\n\n"
    async for evento in difusor.escuchar(LATIDO_SEGUNDOS):
        if evento is None:
            yield ": latido\n\n"
        else:
            yield f"id: {evento['id']}\ndata: {json.dumps(evento, ensure_ascii=False)}\n\n"
