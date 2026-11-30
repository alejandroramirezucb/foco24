from datetime import datetime

from proveedor.inpe import Foco
from proveedor.mapa import Mapa, puntos_en_zonas
from proveedor.paralelo import en_paralelo

MOMENTO = datetime(2026, 11, 27, 17, 40)


def foco(latitud, longitud):
    return Foco(latitud, longitud, "GOES-19", MOMENTO)


def test_el_mapa_solo_lleva_focos_de_las_zonas_y_sin_repetir(zonas):
    focos = [foco(-16.301, -61.702), foco(-16.304, -61.699), foco(-16.6, -61.2), foco(-10.0, -70.0)]
    assert puntos_en_zonas(focos, [zonas["Z0606"]]) == [[-16.3, -61.7]]


def test_el_mapa_repite_la_publicacion_cada_minuto(zonas):
    enviados = []
    mapa = Mapa([zonas["Z0606"]], enviados.append)
    mapa.publicar()
    mapa.cargar([foco(-16.3, -61.7)])
    mapa.publicar()
    mapa.publicar()
    assert len(enviados) == 1 and enviados[0]["puntos"] == [[-16.3, -61.7]]


def test_en_paralelo_conserva_el_orden():
    assert en_paralelo(lambda numero: numero * 2, range(20)) == [numero * 2 for numero in range(20)]


def test_api_guarda_los_ultimos_focos(cliente):
    assert cliente.get("/api/focos").json()["puntos"] == []
    cuerpo = {"fuente": "inpe", "actualizado_en": "2026-11-27T16:00:00+00:00", "puntos": [[-16.3, -61.7]]}
    assert cliente.post("/api/focos", json=cuerpo).status_code == 201
    assert cliente.get("/api/focos").json()["puntos"] == [[-16.3, -61.7]]


def test_las_respuestas_grandes_viajan_comprimidas(cliente):
    respuesta = cliente.get("/api/configuracion", headers={"Accept-Encoding": "gzip"})
    assert respuesta.headers["content-encoding"] == "gzip"
