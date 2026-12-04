import asyncio
import threading

from servicio import app as modulo_app
from servicio.difusor import CAPACIDAD, Difusor


async def leer_flujo(difusor: Difusor, cantidad: int) -> list[str]:
    flujo = modulo_app._flujo(difusor)
    lineas = [await anext(flujo)]
    escuchando = asyncio.ensure_future(anext(flujo))
    await asyncio.sleep(0.01)
    threading.Thread(target=difusor.publicar, args=({"id": 7, "zona": "Z0606", "nivel": "alto"},)).start()
    lineas.append(await escuchando)
    while len(lineas) < cantidad:
        lineas.append(await anext(flujo))
    await flujo.aclose()
    return lineas


def test_el_flujo_entrega_eventos_publicados_desde_otro_hilo_y_late_en_silencio(monkeypatch):
    monkeypatch.setattr(modulo_app, "LATIDO_SEGUNDOS", 0.05)
    difusor = Difusor()
    lineas = asyncio.run(leer_flujo(difusor, 3))
    assert lineas[0] == "retry: 2000\n\n"
    assert lineas[1] == 'id: 7\ndata: {"id": 7, "zona": "Z0606", "nivel": "alto"}\n\n'
    assert lineas[2] == ": latido\n\n"
    assert difusor._colas == {}


async def llenar(difusor: Difusor, extra: int) -> list[int]:
    escucha = difusor.escuchar(1.0)
    primero = asyncio.ensure_future(anext(escucha))
    await asyncio.sleep(0)
    for numero in range(CAPACIDAD + extra):
        difusor.publicar({"id": numero})
    await asyncio.sleep(0.01)
    recibidos = [(await primero)["id"]]
    while len(recibidos) < CAPACIDAD:
        recibidos.append((await anext(escucha))["id"])
    await escucha.aclose()
    return recibidos


def test_un_cliente_lento_pierde_los_eventos_mas_viejos_y_no_frena_al_servicio():
    recibidos = asyncio.run(llenar(Difusor(), 5))
    assert recibidos[-1] == CAPACIDAD + 4
    assert len(recibidos) == CAPACIDAD
