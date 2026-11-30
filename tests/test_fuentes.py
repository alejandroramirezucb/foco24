import time
from datetime import datetime, timedelta

from proveedor.consulta import Consulta
from servicio.fuentes import VIGENCIA_S, EstadoFuente, Fuentes, intervalo_mediano


def estado(nombre="inpe", resultado="actualizada", respuesta_en="2026-11-27T16:00:00+00:00"):
    return {"nombre": nombre, "estado": resultado, "duracion_ms": 120.5, "cada_s": 600, "resumen": "812 focos",
            "intento_en": "2026-11-27T16:10:00+00:00", "respuesta_en": respuesta_en}


def test_api_guarda_el_ultimo_estado_de_cada_fuente(cliente):
    cliente.post("/api/fuentes", json=estado())
    cliente.post("/api/fuentes", json=estado("open_meteo", "sin_respuesta", None))
    fuentes = {fuente["nombre"]: fuente for fuente in cliente.get("/api/fuentes").json()}
    assert fuentes["inpe"]["respuesta_en"] is not None
    assert fuentes["open_meteo"]["respuesta_en"] is None


def test_olvida_las_fuentes_de_un_proveedor_que_dejo_de_informar():
    ahora = [0.0]
    fuentes = Fuentes(lambda: ahora[0])
    fuentes.registrar(EstadoFuente(**estado("generador")))
    ahora[0] = VIGENCIA_S - 1
    fuentes.registrar(EstadoFuente(**estado("inpe")))
    ahora[0] = VIGENCIA_S + 1
    assert [fuente["nombre"] for fuente in fuentes.listar()] == ["inpe"]


def test_intervalo_mediano_entre_respuestas():
    inicio = datetime(2026, 11, 27, 12)
    momentos = [inicio + timedelta(seconds=s) for s in (0, 600, 1200, 1900)]
    assert intervalo_mediano(momentos) == 600
    assert intervalo_mediano(momentos[:1]) is None


def test_consulta_informa_fallos_sin_detener_al_proveedor():
    def caer():
        raise ValueError("sin conexión")

    fallida = Consulta("inpe", 600, caer).pendiente()
    exitosa = Consulta("inpe", 600, lambda: "812 focos").pendiente()
    assert fallida["estado"] == "sin_respuesta" and fallida["respuesta_en"] is None
    assert exitosa["estado"] == "actualizada" and exitosa["respuesta_en"] == exitosa["intento_en"]


def test_consulta_repite_su_ultimo_informe_sin_volver_a_consultar():
    lecturas = []
    consulta = Consulta("inpe", 600, lambda: lecturas.append(1) or "812 focos")
    primero = consulta.pendiente()
    assert consulta.pendiente() is None
    consulta.informado -= 61
    assert consulta.pendiente() == primero and len(lecturas) == 1


def test_un_informe_repetido_no_cuenta_como_otra_respuesta(cliente):
    for _ in range(3):
        cliente.post("/api/fuentes", json=estado())
    cliente.post("/api/fuentes", json=estado(respuesta_en="2026-11-27T16:10:00+00:00"))
    assert cliente.get("/api/fuentes").json()[0]["intervalo_s"] == 600


def test_el_periodo_se_cuenta_desde_que_empieza_la_consulta():
    consulta = Consulta("inpe", 600, lambda: "812 focos")
    antes = time.monotonic()
    consulta.pendiente()
    assert consulta.ultima <= antes + 0.1


def test_un_proveedor_reiniciado_empieza_a_medir_de_nuevo():
    fuentes = Fuentes()
    fuentes.registrar(EstadoFuente(**estado(), sesion="a"))
    fuentes.registrar(EstadoFuente(**estado(respuesta_en="2026-11-27T16:10:00+00:00"), sesion="a"))
    reiniciado = fuentes.registrar(EstadoFuente(**estado(respuesta_en="2026-11-27T16:13:00+00:00"), sesion="b"))
    assert reiniciado["intervalo_s"] is None
