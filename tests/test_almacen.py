from dataclasses import replace
from datetime import UTC, datetime, timedelta

from servicio.almacen import Almacen, Filtro


def evento(zona, provincia, nivel, hora):
    return {"recibido_en": f"2026-08-15T10:00:{hora:02d}", "zona": zona, "provincia": provincia, "nivel": nivel}


def test_guarda_con_identificadores_crecientes(destino):
    almacen = Almacen(destino)
    primero = almacen.guardar(evento("Z0606", "Andrés Ibáñez", "bajo", 1))
    segundo = almacen.guardar(evento("Z0911", "Chiquitos", "alto", 2))
    assert segundo > primero
    assert almacen.total() == 2


def test_recientes_filtra_y_ordena_del_mas_nuevo(destino):
    almacen = Almacen(destino)
    almacen.guardar(evento("Z0606", "Andrés Ibáñez", "bajo", 1))
    almacen.guardar(evento("Z0911", "Chiquitos", "alto", 2))
    almacen.guardar(evento("Z0912", "Chiquitos", "alto", 3))
    assert [e["zona"] for e in almacen.recientes(10)] == ["Z0912", "Z0911", "Z0606"]
    assert [e["zona"] for e in almacen.recientes(10, Filtro(zonas=("Z0606", "Z0911"), zona="Z0911"))] == ["Z0911"]
    assert len(almacen.recientes(10, Filtro(nivel="alto"))) == 2
    assert len(almacen.recientes(1)) == 1


def test_ultimos_por_zona_trae_el_registro_mas_reciente(destino):
    almacen = Almacen(destino)
    almacen.guardar(evento("Z0606", "Andrés Ibáñez", "bajo", 1))
    almacen.guardar(evento("Z0606", "Andrés Ibáñez", "alto", 2))
    almacen.guardar(evento("Z0911", "Chiquitos", "medio", 3))
    ultimos = {e["zona"]: e["nivel"] for e in almacen.ultimos_por_zona()}
    assert ultimos == {"Z0606": "alto", "Z0911": "medio"}


def test_conserva_los_registros_al_reabrir(destino):
    Almacen(destino).guardar(evento("Z0606", "Andrés Ibáñez", "bajo", 1))
    assert Almacen(destino).total() == 1


def test_conserva_solo_los_registros_mas_recientes(destino):
    almacen = Almacen(destino, maximo=3, poda_cada=1)
    for hora in range(6):
        almacen.guardar(evento(f"Z0{hora}00", "Chiquitos", "bajo", hora))
    assert [e["zona"] for e in almacen.recientes(10)] == ["Z0500", "Z0400", "Z0300"]


def test_un_primer_intento_de_conexion_fallido_se_reintenta(tmp_path):
    almacen = Almacen(tmp_path / "base.db")
    almacen._conexion = None
    intentos = []
    conectar = almacen._dialecto.conectar

    def fallar_una_vez():
        intentos.append(1)
        if len(intentos) == 1:
            raise almacen._dialecto.reconectables[0]("sin base")
        return conectar()

    almacen._dialecto = replace(almacen._dialecto, conectar=fallar_una_vez)
    assert almacen.recientes(5) == [] and len(intentos) == 2


def test_el_servicio_recuerda_el_clima_aunque_se_reinicie(destino, cliente):
    assert cliente.get("/api/memoria/open_meteo").status_code == 404
    assert cliente.put("/api/memoria/open_meteo", json={"climas": {"Z0606": 1}}).status_code == 200
    cliente.put("/api/memoria/open_meteo", json={"climas": {"Z0606": 2}})
    recuerdo = Almacen(destino).recuerdo("open_meteo")
    assert recuerdo["contenido"] == {"climas": {"Z0606": 2}}
    assert datetime.fromisoformat(recuerdo["guardado_en"]) > datetime.now(UTC) - timedelta(minutes=1)
    assert cliente.get("/api/memoria/open_meteo").json()["contenido"] == {"climas": {"Z0606": 2}}


def test_el_servicio_solo_recuerda_fuentes_conocidas(cliente):
    assert cliente.put("/api/memoria/otra", json={}).status_code == 404
