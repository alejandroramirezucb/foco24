import pandas as pd
import pytest

from dominio.esquema import NOMBRES
from dominio.grilla import Conteo
from modelo.predictor import RAZONES_VISIBLES, Predictor
from proveedor.firms import confiable, leer_csv
from tests.test_firms import CSV_MODIS


def probabilidad(modelo, datos):
    return float(modelo.pipeline.predict_proba(pd.DataFrame([datos], columns=list(NOMBRES)))[0, 1])


def test_cada_razon_es_lo_que_cambia_la_probabilidad_al_llevar_esa_variable_a_la_mediana(modelo, datos_validos):
    base, razones = Predictor(modelo).predecir(datos_validos)
    medianas = modelo.referencia[list(NOMBRES)].median()
    assert base == pytest.approx(probabilidad(modelo, datos_validos))
    assert len(razones) == RAZONES_VISIBLES
    for razon in razones:
        sin_ella = probabilidad(modelo, {**datos_validos, razon.variable: medianas[razon.variable]})
        assert razon.aporte == pytest.approx(round((base - sin_ella) * 100, 2), abs=0.01)
        assert razon.valor == datos_validos[razon.variable]
    assert [abs(razon.aporte) for razon in razones] == sorted((abs(razon.aporte) for razon in razones), reverse=True)


def test_una_variable_faltante_se_predice_como_desconocida(modelo, datos_validos):
    base, _ = Predictor(modelo).predecir({**datos_validos, "humedad_min": None})
    assert base == pytest.approx(probabilidad(modelo, {**datos_validos, "humedad_min": float("nan")}))


@pytest.mark.parametrize("latitud, longitud, cuenta", [
    (-13.0, -61.0, 1), (-21.0, -61.0, 0), (-17.0, -65.0, 1), (-17.0, -57.0, 0),
    (-12.9, -61.0, 0), (-17.0, -65.1, 0),
])
def test_solo_cuentan_los_focos_dentro_del_recuadro_de_santa_cruz(latitud, longitud, cuenta):
    conteo = Conteo([(latitud, longitud)])
    assert sum(conteo.en(fila, columna) for fila in range(-2, 18) for columna in range(-2, 18)) == cuenta


def test_modis_marca_la_noche_y_acepta_desde_confianza_30():
    assert [foco.noche for foco in leer_csv(CSV_MODIS)] == [True, False, True]
    assert confiable("30") and not confiable("29")
    assert confiable("h") and not confiable("l")


def test_el_historial_pide_al_menos_un_registro(cliente, datos_validos):
    cliente.post("/api/registros", json={"zona": "Z0606", "fecha": "2026-08-15", "datos": datos_validos})
    assert len(cliente.get("/api/historial", params={"limite": 0}).json()) == 1
