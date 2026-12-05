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
from proveedor.espera import esperar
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


def crear_fuentes(cliente: httpx.Client, zonas: list[Zona], emisor: Emisor, calibrador: Calibrador) -> dict:
    informar = informador(emisor)
    firms = Firms(cliente, variable_de_entorno("FIRMS_MAP_KEY"))
    clima = ClimaGuardado(OpenMeteo(cliente), emisor, REFRESCO_CLIMA_S, hoy_en_bolivia)
    return {"real": FuenteReal(clima, Inpe(cliente), firms, zonas, informar, Mapa(zonas, emisor.focos)),
            "sintetica": FuenteSintetica(MODELOS, informar, calibrador)}


def esperar_registro(fuentes: dict, calibrador: Calibrador, zona: Zona, refrescos: list[Thread]) -> tuple[dict, Calibracion]:
    while (registro := fuentes[(calibracion := calibrador.actual()).fuente].crear(zona)) is None:
        if not all(refresco.is_alive() for refresco in refrescos):
            raise SystemExit("El refresco de las fuentes se detuvo")
        time.sleep(ESPERA_SIN_DATOS_S)
    return {**registro, "origen": calibracion.fuente}, calibracion


def ejecutar(servicio: str, intervalo: tuple[float, float], escenario: Escenario, tipo: str) -> None:
    zonas = list(cargar_zonas(ZONAS).values())
    emisor = Emisor(servicio)
    entrega = Entrega(emisor)
    calibrador = Calibrador(emisor, Calibracion(fallas=escenario.nombre, fuente=tipo))
    fuentes = crear_fuentes(httpx.Client(timeout=60), zonas, emisor, calibrador)
    refrescos = [refrescar(fuente.actualizar) for fuente in fuentes.values()]
    for zona in cycle(zonas):
        registro, calibracion = esperar_registro(fuentes, calibrador, zona, refrescos)
        if escenario.nombre != calibracion.fallas:
            escenario = Escenario(calibracion.fallas, escenario.proporcion)
        simulado = calibracion.fuente == "sintetica"
        datos = escenario.aplicar(registro["datos"]) if simulado else registro["datos"]
        entrega.enviar({**registro, "datos": datos})
        pausa = uniform(*(calibracion.intervalo(intervalo) if simulado else intervalo))
        esperar(pausa, lambda vigente=calibracion: calibrador.actual() != vigente)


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
