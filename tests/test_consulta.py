import time
from datetime import datetime

import httpx

from proveedor.consulta import Consulta


def test_cada_fallo_seguido_duplica_la_espera_hasta_el_periodo_y_un_acierto_la_reinicia():
    respuestas = iter([None, None, None, "812 focos", None])

    def leer():
        respuesta = next(respuestas)
        if respuesta is None:
            raise httpx.ConnectError("sin red")
        return respuesta

    consulta = Consulta("inpe", 600, leer)
    esperas = []
    for _ in range(5):
        consulta.ultima = float("-inf")
        consulta.pendiente()
        esperas.append(round(consulta.ultima + 600 - time.monotonic()))
    assert esperas == [60, 120, 240, 600, 60]


def test_el_fallo_muestra_el_motivo_que_da_el_servidor():
    pedido = httpx.Request("GET", "https://api.open-meteo.com/v1/forecast")
    respuesta = httpx.Response(429, json={"reason": "Daily API request limit exceeded"}, request=pedido)

    def leer():
        respuesta.raise_for_status()

    informe = Consulta("open_meteo", 10800, leer).pendiente()
    assert informe["resumen"] == "429: Daily API request limit exceeded"


def test_el_informe_dice_cuando_sera_la_proxima_consulta_incluida_la_espera_tras_fallos():
    respuestas = iter([None, None, "812 focos"])

    def leer():
        if (respuesta := next(respuestas)) is None:
            raise httpx.ConnectError("sin red")
        return respuesta

    consulta = Consulta("inpe", 600, leer)
    esperas = []
    for _ in range(3):
        consulta.ultima = float("-inf")
        informe = consulta.pendiente()
        proxima = datetime.fromisoformat(informe["proxima_en"]) - datetime.fromisoformat(informe["intento_en"])
        esperas.append(round(proxima.total_seconds()))
    assert esperas == [60, 120, 600]
