import pytest

from dominio.esquema import NOMBRES, revisar
from dominio.riesgo import Umbrales


def test_revisar_acepta_un_registro_completo(datos_validos):
    revision = revisar(datos_validos)
    assert revision.faltantes == []
    assert revision.fuera_de_rango == []
    assert list(revision.limpio) == list(NOMBRES)


def test_revisar_marca_faltantes_y_valores_imposibles(datos_validos):
    revision = revisar({**datos_validos, "humedad_min": None, "temperatura_max": 151.0})
    assert revision.faltantes == ["humedad_min"]
    assert revision.fuera_de_rango == ["temperatura_max"]
    assert revision.limpio["temperatura_max"] is None


def test_revisar_trata_variables_ausentes_como_faltantes(datos_validos):
    datos = {clave: valor for clave, valor in datos_validos.items() if clave != "longitud"}
    assert revisar(datos).faltantes == ["longitud"]


@pytest.mark.parametrize("probabilidad, esperado", [(0.0, "bajo"), (0.29, "bajo"), (0.3, "medio"),
                                                    (0.59, "medio"), (0.6, "alto"), (1.0, "alto")])
def test_nivel_respeta_los_umbrales(probabilidad, esperado):
    assert Umbrales(medio=0.3, alto=0.6).nivel(probabilidad) == esperado
