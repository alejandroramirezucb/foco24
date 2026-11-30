from random import Random

from dominio.calibracion import Calibracion
from dominio.esquema import NOMBRES, revisar
from dominio.rutas import MODELOS
from proveedor.calendario import manana_en_bolivia
from proveedor.calibrador import Calibrador
from proveedor.sintetica import FuenteSintetica


def test_no_envia_nada_antes_de_leer_la_muestra(zonas):
    assert FuenteSintetica(MODELOS, lambda informe: None, Calibrador(None, Calibracion())).crear(zonas["Z0606"]) is None


def test_genera_registros_validos_del_mes_y_de_la_zona(zonas):
    informes = []
    fuente = FuenteSintetica(MODELOS, informes.append, Calibrador(None, Calibracion()), Random(7))
    fuente.actualizar()
    zona = zonas["Z1003"]
    registros = [fuente.crear(zona) for _ in range(50)]
    assert informes[0]["nombre"] == "generador" and informes[0]["estado"] == "actualizada"
    for registro in registros:
        datos = registro["datos"]
        assert list(datos) == list(NOMBRES)
        assert revisar(datos).faltantes == [] and revisar(datos).fuera_de_rango == []
        assert datos["mes"] == manana_en_bolivia().month
        assert (datos["latitud"], datos["longitud"]) == (zona.latitud, zona.longitud)
    assert len({registro["datos"]["temperatura_max"] for registro in registros}) > 40


def test_la_calibracion_elige_mes_fuego_y_clima(zonas):
    calibracion = Calibracion(mes=8, fuego="con_fuego", clima="extremo")
    calibrada = FuenteSintetica(MODELOS, lambda informe: None, Calibrador(None, calibracion), Random(3))
    calibrada.actualizar()
    registros = [calibrada.crear(zonas["Z1003"])["datos"] for _ in range(40)]
    assert all(datos["mes"] == 8 and (datos["viirs_hoy"] > 0 or datos["focos_hoy"] > 0) for datos in registros)
    assert all(revisar(datos).fuera_de_rango == [] for datos in registros)
