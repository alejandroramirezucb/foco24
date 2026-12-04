from datetime import date

from dominio.grilla import Conteo
from proveedor.variables import Clima, Viirs, construir

ZONA_PROPIA, ZONA_VECINA = (-16.3, -61.7), (-15.8, -61.7)
FECHAS = [f"2026-11-{dia:02d}" for dia in range(1, 29)]


def lluvias_de_noviembre() -> list[float | None]:
    lluvias = [0.0] * len(FECHAS)
    lluvias[10], lluvias[20], lluvias[21] = 5.0, None, 1.0
    lluvias[22:27] = [0.3, 0.3, 0.3, 0.4, 0.3]
    return lluvias


def test_cada_variable_sale_del_dia_que_le_corresponde(zonas):
    series = {nombre: [float(dia) for dia in range(1, 29)] for nombre in
              ("temperatura_max", "humedad_min", "viento_max", "deficit_vapor", "humedad_suelo")}
    series["precipitacion"] = lluvias_de_noviembre()
    dias = [Conteo([ZONA_PROPIA] * 3)] + [Conteo([])] * 4 + [Conteo([ZONA_PROPIA] * 2),
                                                             Conteo([ZONA_PROPIA, ZONA_VECINA])]
    viirs = Viirs([Conteo([ZONA_PROPIA]), Conteo([])], Conteo([ZONA_PROPIA], [4.26]))
    datos = construir(zonas["Z0606"], Clima(FECHAS, series), dias, viirs, None, date(2026, 11, 28))
    assert datos["temperatura_max"] == 28.0
    assert datos["dias_sin_lluvia"] == 5 and datos["lluvia_7d"] == 2.6
    assert datos["focos_hoy"] == 1 and datos["focos_ayer"] == 2 and datos["focos_7d"] == 6
    assert datos["focos_vecinos"] == 1 and datos["vecinos_7d"] == 1 and datos["dias_sin_foco"] == 0
    assert datos["viirs_hoy"] == 0 and datos["viirs_frp"] == 4.3 and datos["dias_sin_viirs"] == 1
    assert datos["terra_noche"] is None
