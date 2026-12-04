import pytest

from servicio.contrato import Registro
from servicio.procesador import ZonaDesconocida


def registro(datos, zona="Z0607"):
    return {"zona": zona, "fecha": "2026-08-15", "datos": datos}


def test_procesar_devuelve_probabilidad_razones_y_latencia(procesador, datos_validos):
    evento = procesador.procesar(Registro(**registro(datos_validos)))
    assert 0 <= evento["probabilidad"] <= 1
    assert evento["nivel"] in {"bajo", "medio", "alto"}
    assert len(evento["razones"]) == 4
    assert evento["latencia_ms"] >= 0
    assert evento["id"] == 1


def test_procesar_rechaza_zonas_inexistentes(procesador, datos_validos):
    with pytest.raises(ZonaDesconocida):
        procesador.procesar(Registro(**registro(datos_validos, zona="Z9999")))


def test_procesar_predice_aunque_falten_datos(procesador, datos_validos):
    evento = procesador.procesar(Registro(**registro({**datos_validos, "humedad_min": None})))
    assert [alerta["tipo"] for alerta in evento["alertas"]] == ["faltante"]


def test_api_registra_y_devuelve_historial(cliente, datos_validos):
    respuesta = cliente.post("/api/registros", json=registro(datos_validos))
    assert respuesta.status_code == 201
    historial = cliente.get("/api/historial").json()
    assert [evento["id"] for evento in historial] == [respuesta.json()["id"]]


def test_api_devuelve_la_ultima_prediccion_de_cada_zona(cliente, datos_validos):
    for zona in ("Z0607", "Z0607", "Z0506"):
        cliente.post("/api/registros", json=registro(datos_validos, zona=zona))
    ultimas = {evento["zona"]: evento["id"] for evento in cliente.get("/api/zonas/ultimas").json()}
    assert ultimas == {"Z0607": 2, "Z0506": 3}


def test_api_valida_el_esquema_de_entrada(cliente, datos_validos):
    assert cliente.post("/api/registros", json={"zona": "Z0607"}).status_code == 422
    assert cliente.post("/api/registros", json=registro(datos_validos, zona="Z9999")).status_code == 422


def test_api_expone_la_configuracion_del_panel(cliente, modelo):
    configuracion = cliente.get("/api/configuracion").json()
    assert len(configuracion["zonas"]) == 129
    assert configuracion["modelo"]["version"] == modelo.version
    assert configuracion["modelo"]["datos"] == "reales"


def test_sequia_sostenida_dispara_alerta_de_deriva(procesador, datos_validos):
    extremo = {**datos_validos, "temperatura_max": 44.0, "humedad_min": 5.0, "dias_sin_lluvia": 90.0}
    eventos = [procesador.procesar(Registro(**registro(extremo))) for _ in range(20)]
    assert any(alerta["tipo"] == "deriva" for alerta in eventos[-1]["alertas"])


def test_nivel_y_configuracion_usan_los_umbrales_de_la_ficha(cliente, modelo, datos_validos):
    evento = cliente.post("/api/registros", json=registro(datos_validos)).json()
    assert cliente.get("/api/configuracion").json()["umbrales"] == modelo.ficha["umbrales"]
    assert evento["nivel"] == modelo.umbrales.nivel(evento["probabilidad"])


def test_la_pagina_se_revalida_en_cada_visita_para_no_servir_un_panel_viejo(cliente):
    respuesta = cliente.get("/")
    assert respuesta.status_code == 200
    assert respuesta.headers["cache-control"] == "no-cache"
