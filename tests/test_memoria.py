from datetime import UTC, date, datetime, timedelta

import httpx
import pytest

from proveedor.emisor import Emisor
from proveedor.memoria_clima import ClimaGuardado
from proveedor.variables import Clima

HOY = date(2026, 12, 4)


class Memoria:
    def __init__(self, recuerdo=None):
        self.guardado, self.recuerdo_inicial = None, recuerdo

    def recuerdo(self, nombre):
        return self.recuerdo_inicial

    def recordar(self, nombre, contenido):
        self.guardado = contenido


class OpenMeteo:
    def __init__(self, falla=False):
        self.llamadas, self.falla = 0, falla

    def pronostico(self, zonas):
        self.llamadas += 1
        if self.falla:
            raise httpx.ConnectError("429")
        return {"Z0606": Clima(["2026-12-04", "2026-12-05"], {"lluvia": [0.0, 1.0]})}


def guardado(horas, fechas=("2026-12-04", "2026-12-05")):
    momento = (datetime.now(UTC) - timedelta(hours=horas)).isoformat()
    return {"guardado_en": momento, "contenido": {"Z0606": {"fechas": list(fechas), "series": {"lluvia": [0.0, 2.0]}}}}


def crear(memoria, open_meteo):
    return ClimaGuardado(open_meteo, memoria, 10800, lambda: HOY)


def test_al_reiniciar_usa_el_clima_guardado_reciente_sin_gastar_cupo():
    open_meteo = OpenMeteo()
    climas = crear(Memoria(guardado(horas=1)), open_meteo).pronostico([])
    assert open_meteo.llamadas == 0
    assert climas["Z0606"].series["lluvia"] == [0.0, 2.0]


def test_con_el_guardado_viejo_consulta_y_guarda_la_respuesta():
    memoria, open_meteo = Memoria(guardado(horas=4)), OpenMeteo()
    climas = crear(memoria, open_meteo).pronostico([])
    assert open_meteo.llamadas == 1 and climas["Z0606"].series["lluvia"] == [0.0, 1.0]
    assert memoria.guardado == {"Z0606": {"fechas": ["2026-12-04", "2026-12-05"], "series": {"lluvia": [0.0, 1.0]}}}


def test_si_open_meteo_falla_usa_el_guardado_que_aun_cubre_manana():
    climas = crear(Memoria(guardado(horas=8)), OpenMeteo(falla=True)).pronostico([])
    assert climas["Z0606"].fechas[-1] == "2026-12-05"


def test_si_open_meteo_falla_y_el_guardado_no_cubre_manana_informa_el_fallo():
    viejo = guardado(horas=30, fechas=("2026-12-03", "2026-12-04"))
    with pytest.raises(httpx.ConnectError):
        crear(Memoria(viejo), OpenMeteo(falla=True)).pronostico([])
    with pytest.raises(httpx.ConnectError):
        crear(Memoria(None), OpenMeteo(falla=True)).pronostico([])



def servicio(responder):
    return Emisor("http://servicio", httpx.Client(transport=httpx.MockTransport(responder)))


def apagado(peticion):
    raise httpx.ConnectError("conexión rechazada")


def test_si_el_servicio_aun_no_arranca_espera_sin_gastar_cupo():
    open_meteo = OpenMeteo()
    with pytest.raises(httpx.ConnectError):
        crear(servicio(apagado), open_meteo).pronostico([])
    assert open_meteo.llamadas == 0
    crear(servicio(lambda peticion: httpx.Response(404, json={})), open_meteo).pronostico([])
    assert open_meteo.llamadas == 1
