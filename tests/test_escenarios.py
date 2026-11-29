from random import Random

from dominio.esquema import revisar
from proveedor.escenarios import TOPE_DERIVA, Escenario


def test_normal_no_toca_los_datos(datos_validos):
    assert Escenario("normal").aplicar(datos_validos) == datos_validos


def test_faltantes_borra_una_variable(datos_validos):
    datos = Escenario("faltantes", proporcion=1.0, azar=Random(1)).aplicar(datos_validos)
    assert len(revisar(datos).faltantes) == 1


def test_atipicos_deja_una_variable_fuera_de_rango(datos_validos):
    for semilla in range(20):
        datos = Escenario("atipicos", proporcion=1.0, azar=Random(semilla)).aplicar(datos_validos)
        assert len(revisar(datos).fuera_de_rango) == 1


def test_proporcion_cero_nunca_altera(datos_validos):
    escenario = Escenario("atipicos", proporcion=0.0)
    assert all(escenario.aplicar(datos_validos) == datos_validos for _ in range(50))


def test_deriva_sube_la_temperatura_hasta_un_tope(datos_validos):
    escenario = Escenario("deriva")
    temperaturas = [escenario.aplicar(datos_validos)["temperatura_max"] for _ in range(40)]
    assert temperaturas[0] == datos_validos["temperatura_max"] + 0.5
    assert temperaturas[-1] == datos_validos["temperatura_max"] + TOPE_DERIVA
