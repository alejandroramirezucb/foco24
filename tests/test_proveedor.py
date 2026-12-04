from datetime import date

from dominio.esquema import NOMBRES, revisar
from dominio.grilla import Conteo, celda, centro
from proveedor.firms import leer_csv as leer_viirs
from proveedor.historia import conteos_por_dia, ultimo_dia, viirs_por_dia
from proveedor.inpe import de_referencia, leer_csv
from proveedor.open_meteo import leer, parametros, parametros_historicos
from proveedor.variables import (
    DIAS_DE_HISTORIA,
    Clima,
    construir,
    dias_sin_foco,
    dias_sin_lluvia,
)
from tests.test_firms import CSV_VIIRS

CSV_INPE = "lat,lon,satelite,data\n -16.30, -61.70,AQUA_M-T,2026-11-27 17:40:00\n -16.30, -61.70,GOES-19,2026-11-27 17:40:00\n"
CSV_DIARIO = ("id,lat,lon,data_hora_gmt,satelite\nx, -16.30, -61.70,2026-11-25 18:00:00,AQUA_M-T\n"
              "y, -15.80, -61.70,2026-11-27 03:00:00,AQUA_M-T\n")


def test_celda_y_centro_son_inversos():
    fila, columna = celda(-16.3, -61.7)
    assert (fila, columna) == (6, 6)
    assert centro(fila, columna) == (-16.25, -61.75)


def test_conteo_separa_zona_y_vecinas():
    conteo = Conteo([(-16.3, -61.7), (-16.3, -61.2), (-15.8, -61.7)])
    assert conteo.en(6, 6) == 1
    assert conteo.vecinos(6, 6) == 2


def test_dias_sin_lluvia_cuenta_hasta_la_ultima_lluvia():
    assert dias_sin_lluvia([5.0, 0.0, 0.4, 0.0]) == 3
    assert dias_sin_lluvia([0.0, 2.0]) == 0


def test_inpe_usa_solo_el_satelite_de_referencia():
    assert [(f.latitud, f.longitud) for f in de_referencia(leer_csv(CSV_INPE.splitlines()))] == [(-16.3, -61.7)]


def test_dias_sin_foco_cuenta_hasta_el_ultimo_foco_con_tope():
    assert dias_sin_foco([0, 3, 0, 0]) == 2
    assert dias_sin_foco([1]) == 0
    assert dias_sin_foco([0] * 40) == 30


def test_historia_agrupa_por_dia_de_bolivia_y_termina_en_el_ultimo_dia():
    focos = set(de_referencia(leer_csv(CSV_INPE.splitlines()))) | set(leer_csv(CSV_DIARIO.splitlines()))
    dias = conteos_por_dia(focos, ultimo_dia(focos, date(2026, 11, 28)))
    assert len(dias) == DIAS_DE_HISTORIA
    assert dias[-1].en(6, 6) == 1
    assert dias[-2].vecinos(6, 6) == 1
    assert dias[-3].en(6, 6) == 1


def test_open_meteo_traduce_a_las_variables_del_esquema():
    punto = {
        "daily": {"time": ["2026-11-27", "2026-11-28"], "temperature_2m_max": [30, 31],
                  "relative_humidity_2m_min": [50, 40], "precipitation_sum": [0.0, 0.0],
                  "wind_speed_10m_max": [10, 12], "vapour_pressure_deficit_max": [2.0, 2.5],
                  "soil_moisture_0_to_7cm_mean": [0.2, 0.1]},
    }
    clima = leer(punto)
    assert clima.valor("humedad_suelo", date(2026, 11, 28)) == 0.1
    assert clima.valor("deficit_vapor", date(2026, 11, 27)) == 2.0


def test_pronostico_e_historico_piden_las_mismas_variables(zonas):
    zona = zonas["Z0606"]
    pronostico = parametros([zona])
    historico = parametros_historicos(zona, "2025-01-01", "2025-12-31")
    assert pronostico["daily"] == historico["daily"] and pronostico["timezone"] == historico["timezone"]


def test_construir_produce_un_registro_valido(zonas):
    fechas = [f"2026-11-{dia:02d}" for dia in range(1, 29)]
    series = {nombre: [1.0] * len(fechas) for nombre in
              ("temperatura_max", "humedad_min", "viento_max", "deficit_vapor")}
    series |= {"precipitacion": [0.0] * len(fechas), "humedad_suelo": [0.2] * len(fechas)}
    dias = [Conteo([(-16.3, -61.7)])] + [Conteo([])] * 5 + [Conteo([(-16.3, -61.7), (-15.8, -61.7)])]
    viirs = viirs_por_dia(leer_viirs(CSV_VIIRS), date(2026, 11, 27))
    terra = Conteo([(-16.3, -61.7), (-16.2, -61.6)])
    datos = construir(zonas["Z0606"], Clima(fechas, series), dias, viirs, terra, date(2026, 11, 28))
    assert list(datos) == list(NOMBRES)
    assert datos["dias_sin_lluvia"] == 27 and datos["focos_hoy"] == 1 and datos["mes"] == 11
    assert datos["focos_ayer"] == 0 and datos["focos_7d"] == 2 and datos["vecinos_7d"] == 1
    assert datos["dias_sin_foco"] == 0 and datos["latitud"] == zonas["Z0606"].latitud
    assert datos["viirs_hoy"] == 2 and datos["viirs_frp"] == 4.0 and datos["dias_sin_viirs"] == 0
    assert datos["terra_noche"] == 2
    assert revisar(datos).faltantes == []



def test_inpe_lee_por_lineas_y_descarta_otros_satelites_al_leer():
    focos = leer_csv(CSV_INPE.splitlines(), solo="AQUA_M-T")
    assert [(foco.latitud, foco.satelite) for foco in focos] == [(-16.3, "AQUA_M-T")]
