import argparse
import json
import time
from datetime import UTC, datetime
from itertools import cycle
from random import uniform
from threading import Thread

import httpx

from dominio.calibracion import ESCENARIOS, Calibracion
from dominio.rutas import MODELOS, ZONAS, variable_de_entorno
from dominio.zonas import Zona, cargar_zonas
from proveedor.calendario import hoy_en_bolivia
from proveedor.calibrador import Calibrador
from proveedor.emisor import Emisor
from proveedor.entrega import Entrega
from proveedor.escenarios import Escenario
from proveedor.firms import Firms
from proveedor.fuente import REFRESCO_CLIMA_S, FuenteReal
from proveedor.inpe import Inpe
from proveedor.mapa import Mapa
from proveedor.memoria_clima import ClimaGuardado
from proveedor.open_meteo import OpenMeteo
from proveedor.refresco import refrescar
from proveedor.sintetica import FuenteSintetica

ESPERA_SIN_DATOS_S = 1


def informador(emisor: Emisor):
    vistos = set()
    sesion = datetime.now(UTC).isoformat()

    def informar(estado: dict) -> None:
        if (estado["nombre"], estado["intento_en"]) not in vistos:
            vistos.add((estado["nombre"], estado["intento_en"]))
            print(json.dumps(estado, ensure_ascii=False), flush=True)
        emisor.fuente({**estado, "sesion": sesion})

    return informar


def crear_fuente(tipo: str, cliente: httpx.Client, zonas: list[Zona], emisor: Emisor,
                 calibrador: Calibrador) -> FuenteReal | FuenteSintetica:
    informar = informador(emisor)
    if tipo == "sintetica":
        return FuenteSintetica(MODELOS, informar, calibrador)
    firms = Firms(cliente, variable_de_entorno("FIRMS_MAP_KEY"))
    clima = ClimaGuardado(OpenMeteo(cliente), emisor, REFRESCO_CLIMA_S, hoy_en_bolivia)
    return FuenteReal(clima, Inpe(cliente), firms, zonas, informar, Mapa(zonas, emisor.focos))


def esperar_registro(fuente: FuenteReal | FuenteSintetica, zona: Zona, refresco: Thread) -> dict:
    while (registro := fuente.crear(zona)) is None:
        if not refresco.is_alive():
            raise SystemExit("El refresco de las fuentes se detuvo")
        time.sleep(ESPERA_SIN_DATOS_S)
    return registro


def ejecutar(servicio: str, intervalo: tuple[float, float], escenario: Escenario, tipo: str) -> None:
    zonas = list(cargar_zonas(ZONAS).values())
    cliente = httpx.Client(timeout=60)
    emisor = Emisor(servicio)
    entrega = Entrega(emisor)
    calibrador = Calibrador(emisor if tipo == "sintetica" else None, Calibracion(fallas=escenario.nombre))
    fuente = crear_fuente(tipo, cliente, zonas, emisor, calibrador)
    refresco = refrescar(fuente.actualizar)
    for zona in cycle(zonas):
        registro = esperar_registro(fuente, zona, refresco)
        calibracion = calibrador.actual()
        if escenario.nombre != calibracion.fallas:
            escenario = Escenario(calibracion.fallas, escenario.proporcion)
        entrega.enviar({**registro, "datos": escenario.aplicar(registro["datos"])})
        time.sleep(uniform(*calibracion.intervalo(intervalo)))


def main() -> None:
    parser = argparse.ArgumentParser(description="Proveedor de Foco24: datos reales o generador sintético")
    fuente = variable_de_entorno("FOCO24_FUENTE") or "real"
    parser.add_argument("--fuente", choices=("real", "sintetica"), default=fuente)
    parser.add_argument("--servicio", default="http://127.0.0.1:8000")
    parser.add_argument("--intervalo-min", type=float, default=4.0)
    parser.add_argument("--intervalo-max", type=float, default=10.0)
    parser.add_argument("--escenario", choices=ESCENARIOS, default="normal")
    parser.add_argument("--proporcion", type=float, default=0.2)
    argumentos = parser.parse_args()
    escenario = Escenario(argumentos.escenario, argumentos.proporcion)
    try:
        ejecutar(argumentos.servicio, (argumentos.intervalo_min, argumentos.intervalo_max), escenario, argumentos.fuente)
    except KeyboardInterrupt:
        print(json.dumps({"estado": "detenido"}), flush=True)


if __name__ == "__main__":
    main()
