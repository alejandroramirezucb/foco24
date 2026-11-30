import csv
import io


def enviar(cliente, datos, zona):
    return cliente.post("/api/registros", json={"zona": zona, "fecha": "2026-08-15", "datos": datos}).json()


def test_historial_filtra_por_zona_y_provincia(cliente, datos_validos, zonas):
    enviar(cliente, datos_validos, "Z0606")
    enviar(cliente, datos_validos, "Z0911")
    por_zona = cliente.get("/api/historial", params={"zona": "Z0911"}).json()
    assert [evento["zona"] for evento in por_zona] == ["Z0911"]
    provincia = zonas["Z0606"].provincia
    por_provincia = cliente.get("/api/historial", params={"provincia": provincia}).json()
    assert {evento["zona"] for evento in por_provincia} == {"Z0606"}


def test_una_provincia_incluye_todas_las_zonas_que_cubre(cliente, datos_validos, zonas):
    compartidas = [zona.id for zona in zonas.values() if "Warnes" in zona.provincias]
    for zona in compartidas:
        enviar(cliente, datos_validos, zona)
    enviar(cliente, datos_validos, "Z0606")
    warnes = cliente.get("/api/historial", params={"provincia": "Warnes"}).json()
    assert len(compartidas) == 4 and sorted(evento["zona"] for evento in warnes) == sorted(compartidas)
    assert cliente.get("/api/historial", params={"provincia": "Inexistente"}).json() == []


def test_historial_rechaza_niveles_inexistentes(cliente):
    assert cliente.get("/api/historial", params={"nivel": "extremo"}).status_code == 422


def test_exportacion_csv_trae_datos_y_prediccion(cliente, datos_validos):
    evento = enviar(cliente, datos_validos, "Z0606")
    respuesta = cliente.get("/api/historial.csv")
    assert respuesta.headers["content-type"].startswith("text/csv")
    filas = list(csv.DictReader(io.StringIO(respuesta.text)))
    assert len(filas) == 1
    assert filas[0]["zona"] == "Z0606"
    assert float(filas[0]["probabilidad"]) == evento["probabilidad"]
    assert float(filas[0]["temperatura_max"]) == datos_validos["temperatura_max"]
