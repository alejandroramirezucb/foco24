from datetime import date

import httpx

from dominio.esquema import revisar
from proveedor import fuente as modulo_fuente
from proveedor.firms import MODIS_EN_VIVO
from proveedor.firms import leer_csv as leer_firms
from proveedor.fuente import FuenteReal
from proveedor.inpe import leer_csv
from proveedor.mapa import Mapa
from proveedor.variables import Clima
from tests.test_firms import CSV_MODIS, CSV_VIIRS
from tests.test_proveedor import CSV_INPE

FECHAS = [f"2026-11-{dia:02d}" for dia in range(1, 29)]
SERIES = {nombre: [1.0] * len(FECHAS) for nombre in ("temperatura_max", "humedad_min", "viento_max", "deficit_vapor")}
SERIES |= {"precipitacion": [0.0] * len(FECHAS), "humedad_suelo": [0.2] * len(FECHAS)}


class OpenMeteoFalso:
    def pronostico(self, zonas):
        return {zona.id: Clima(FECHAS, SERIES) for zona in zonas if zona.id != "Z0105"}


class InpeFalso:
    def __init__(self):
        self.pedidos = []

    def focos_24_horas(self):
        return leer_csv(CSV_INPE.splitlines())

    def focos_diarios(self, dias):
        self.pedidos = dias
        return []


class FirmsFalso:
    def __init__(self, caido=False):
        self.caido = caido
        self.pedidos = {}

    def focos(self, desde, hasta, fuente="VIIRS_NOAA20_NRT"):
        self.pedidos[fuente] = (desde, hasta)
        if self.caido:
            raise httpx.ConnectError("sin red")
        return leer_firms(CSV_MODIS if fuente == MODIS_EN_VIVO else CSV_VIIRS)


def fuente_real(zonas, firms, inpe=None):
    informes, mapas = [], []
    lista = list(zonas.values())
    fuente = FuenteReal(OpenMeteoFalso(), inpe or InpeFalso(), firms, lista, informes.append, Mapa(lista, mapas.append))
    return fuente, informes, mapas


def test_no_crea_registros_hasta_consultar_todas_las_fuentes(zonas):
    fuente, _, _ = fuente_real(zonas, FirmsFalso())
    assert fuente.crear(zonas["Z0606"]) is None


def test_crea_el_registro_de_mañana_con_las_cuatro_fuentes(zonas):
    fuente, informes, mapas = fuente_real(zonas, FirmsFalso())
    fuente.actualizar()
    registro = fuente.crear(zonas["Z0606"])
    assert sorted(informe["nombre"] for informe in informes) == ["firms", "inpe", "modis", "open_meteo"]
    assert all(informe["estado"] == "actualizada" for informe in informes)
    assert registro["zona"] == "Z0606" and registro["fecha"] == "2026-11-28"
    assert revisar(registro["datos"]).faltantes == []
    assert registro["datos"]["viirs_hoy"] == 2 and registro["datos"]["terra_noche"] == 1
    assert mapas[0]["puntos"] == [[-16.3, -61.7]]
    assert fuente.crear(zonas["Z0105"]) is None


def test_pide_a_cada_fuente_los_dias_que_necesita(zonas, monkeypatch):
    monkeypatch.setattr(modulo_fuente, "hoy_en_bolivia", lambda: date(2026, 11, 28))
    inpe, firms = InpeFalso(), FirmsFalso()
    fuente, _, _ = fuente_real(zonas, firms, inpe)
    fuente.actualizar()
    assert len(inpe.pedidos) == 30 and inpe.pedidos[0] == date(2026, 10, 29) and inpe.pedidos[-1] == date(2026, 11, 27)
    assert firms.pedidos == {"VIIRS_NOAA20_NRT": (date(2026, 10, 28), date(2026, 11, 28)),
                                     MODIS_EN_VIVO: (date(2026, 11, 27), date(2026, 11, 28))}


def test_si_firms_no_responde_el_registro_sale_con_esas_variables_faltantes(zonas):
    fuente, informes, _ = fuente_real(zonas, FirmsFalso(caido=True))
    fuente.actualizar()
    estados = {informe["nombre"]: informe["estado"] for informe in informes}
    faltantes = revisar(fuente.crear(zonas["Z0606"])["datos"]).faltantes
    assert estados["firms"] == "sin_respuesta" and estados["inpe"] == "actualizada"
    assert {"viirs_hoy", "viirs_frp", "dias_sin_viirs", "terra_noche"} <= set(faltantes)
