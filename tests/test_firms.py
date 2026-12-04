from datetime import date

import httpx
import pytest

from dominio.esquema import revisar
from dominio.grilla import Conteo
from proveedor.firms import Firms, leer_csv
from proveedor.historia import terra_de_noche, viirs_por_dia
from proveedor.variables import Clima, construir

CSV_VIIRS = ("latitude,longitude,acq_date,acq_time,satellite,confidence,frp,daynight\n"
             "-16.3,-61.7,2026-11-27,1730,N20,n,1.5,D\n-16.3,-61.7,2026-11-28,0230,N20,h,2.5,N\n"
             "-16.3,-61.7,2026-11-27,1730,N20,l,9.0,D\n-16.3,-61.7,2026-11-25,1800,N20,n,3.0,D\n")
CSV_MODIS = ("latitude,longitude,acq_date,acq_time,satellite,confidence,frp,daynight\n"
             "-16.3,-61.7,2026-11-28,0230,Terra,80,5.0,N\n-16.3,-61.7,2026-11-28,0230,Terra,20,5.0,N\n"
             "-16.3,-61.7,2026-11-27,1430,Terra,90,5.0,D\n-16.3,-61.7,2026-11-28,0600,Aqua,90,5.0,N\n")


def test_conteo_suma_pesos_por_celda():
    conteo = Conteo([(-16.3, -61.7), (-16.3, -61.6), (-15.8, -61.7)], [1.5, 2.5, 4.0])
    assert conteo.en(6, 6) == 4.0
    assert conteo.vecinos(6, 6) == 4.0


def test_viirs_descarta_baja_confianza_y_usa_el_dia_de_bolivia():
    focos = leer_csv(CSV_VIIRS)
    assert len(focos) == 3
    assert [foco.dia for foco in focos] == [date(2026, 11, 27), date(2026, 11, 27), date(2026, 11, 25)]


def test_viirs_por_dia_suma_la_intensidad_del_ultimo_dia():
    viirs = viirs_por_dia(leer_csv(CSV_VIIRS), date(2026, 11, 27))
    assert viirs.dias[-1].en(6, 6) == 2
    assert viirs.dias[-3].en(6, 6) == 1
    assert viirs.intensidad.en(6, 6) == 4.0


def test_modis_usa_confianza_numerica_y_cuenta_solo_terra_de_noche():
    focos = leer_csv(CSV_MODIS)
    assert len(focos) == 3
    assert terra_de_noche(focos, date(2026, 11, 27)).en(6, 6) == 1


def test_sin_focos_las_variables_satelitales_quedan_faltantes(zonas):
    fechas = [f"2026-11-{dia:02d}" for dia in range(1, 29)]
    series = {nombre: [1.0] * len(fechas) for nombre in
              ("temperatura_max", "humedad_min", "precipitacion", "viento_max", "deficit_vapor", "humedad_suelo")}
    datos = construir(zonas["Z0606"], Clima(fechas, series), [], None, None, date(2026, 11, 28))
    assert revisar(datos).faltantes == ["focos_hoy", "focos_vecinos", "focos_ayer", "focos_7d", "vecinos_7d",
                                        "dias_sin_foco", "viirs_hoy", "viirs_frp", "dias_sin_viirs", "terra_noche"]


def firms_con(responder, clave="clave-falsa"):
    return Firms(httpx.Client(transport=httpx.MockTransport(responder)), clave)


def test_firms_pide_el_periodo_en_tramos_de_cinco_dias():
    pedidos = []
    firms = firms_con(lambda pedido: pedidos.append(str(pedido.url)) or httpx.Response(200, text=CSV_VIIRS))
    focos = firms.focos(date(2026, 10, 28), date(2026, 11, 28))
    inicios = sorted(url.rsplit("/", 1)[1] for url in pedidos)
    assert inicios == ["2026-10-28", "2026-11-02", "2026-11-07", "2026-11-12", "2026-11-17", "2026-11-22", "2026-11-27"]
    assert len(focos) == 3 * len(inicios)


def test_firms_avisa_sin_clave_o_si_no_devuelve_focos():
    with pytest.raises(ValueError, match="FIRMS_MAP_KEY"):
        firms_con(lambda pedido: httpx.Response(200, text=CSV_VIIRS), clave=None).focos(date(2026, 11, 1), date(2026, 11, 2))
    with pytest.raises(ValueError, match="no devolvió"):
        firms_con(lambda pedido: httpx.Response(200, text="Invalid MAP_KEY.")).focos(date(2026, 11, 1), date(2026, 11, 2))
