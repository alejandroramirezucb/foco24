import argparse
import json
from dataclasses import asdict

import uvicorn

from dominio.rutas import BASE_DE_DATOS, MODELOS, ZONAS
from dominio.zonas import cargar_zonas
from modelo import repositorio
from modelo.predictor import Predictor
from servicio.almacen import Almacen
from servicio.app import crear_app
from servicio.difusor import Difusor
from servicio.procesador import Procesador
from servicio.vigia import Vigia


def construir():
    modelo = repositorio.cargar(MODELOS)
    zonas = cargar_zonas(ZONAS)
    almacen = Almacen(BASE_DE_DATOS)
    difusor = Difusor()
    procesador = Procesador(Predictor(modelo), Vigia(modelo.referencia), almacen,
                            difusor, zonas, modelo.version, modelo.umbrales)
    zonas_planas = [asdict(zona) for zona in zonas.values()]
    return crear_app(procesador, almacen, difusor, zonas_planas, modelo.ficha)


def main() -> None:
    parser = argparse.ArgumentParser(description="Servicio de predicción de Foco 24")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--puerto", type=int, default=8000)
    argumentos = parser.parse_args()
    app = construir()
    print(json.dumps({"servicio": f"http://{argumentos.host}:{argumentos.puerto}"}))
    uvicorn.run(app, host=argumentos.host, port=argumentos.puerto, log_level="warning")


if __name__ == "__main__":
    main()
