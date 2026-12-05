import json
import sys
import threading

import pytest

from dominio.calibracion import Calibracion
from proveedor import __main__ as principal
from proveedor.calibrador import Calibrador
from proveedor.emisor import Emisor


def test_el_generador_envia_registros_al_servicio_hasta_que_lo_detienen(monkeypatch, cliente, capsys):
    pausas = []

    def pausa(minimo, maximo):
        pausas.append((minimo, maximo))
        if len(pausas) == 3:
            raise KeyboardInterrupt
        return 0.0

    monkeypatch.setattr(principal, "Emisor", lambda servicio: Emisor(servicio, cliente))
    monkeypatch.setattr(principal, "FuenteReal", lambda *argumentos: FuenteFija(None))
    monkeypatch.setattr(principal, "uniform", pausa)
    monkeypatch.setattr(sys, "argv", ["proveedor", "--fuente", "sintetica", "--servicio", "http://testserver",
                                      "--intervalo-min", "1", "--intervalo-max", "2", "--escenario", "faltantes",
                                      "--proporcion", "1"])
    principal.main()
    historial = cliente.get("/api/historial").json()
    fuentes = {fuente["nombre"] for fuente in cliente.get("/api/fuentes").json()}
    lineas = [json.loads(linea) for linea in capsys.readouterr().out.splitlines()]
    assert len(historial) == 3 and len({evento["zona"] for evento in historial}) == 3
    assert pausas[0] == (1.0, 2.0)
    assert "generador" in fuentes
    assert cliente.get("/api/generador").json()["fallas"] == "faltantes"
    assert all(any(alerta["tipo"] == "faltante" for alerta in evento["alertas"]) for evento in historial)
    assert lineas[-1] == {"estado": "detenido"}


class FuenteLenta:
    def __init__(self, vacias):
        self.vacias = vacias

    def crear(self, zona):
        self.vacias -= 1
        return None if self.vacias >= 0 else {"zona": zona}


def test_el_proveedor_espera_datos_y_se_detiene_si_el_refresco_murio(monkeypatch):
    monkeypatch.setattr(principal.time, "sleep", lambda _: None)
    vivo = threading.Event()
    hilo = threading.Thread(target=vivo.wait)
    hilo.start()
    registro, calibracion = principal.esperar_registro({"real": FuenteLenta(2)}, Calibrador(None, Calibracion()), "Z0606", [hilo])
    assert registro == {"zona": "Z0606", "origen": "real"} and calibracion.fuente == "real"
    vivo.set()
    hilo.join()
    with pytest.raises(SystemExit):
        principal.esperar_registro({"real": FuenteLenta(1)}, Calibrador(None, Calibracion()), "Z0606", [hilo])


class FuenteFija:
    def __init__(self, datos):
        self.datos = datos

    def actualizar(self):
        pass

    def crear(self, zona):
        if self.datos is None:
            return None
        return {"zona": zona.id, "fecha": "2026-12-05", "enviado_en": None, "datos": dict(self.datos)}


def test_el_panel_cambia_de_datos_reales_a_simulados_sin_reiniciar(monkeypatch, cliente, datos_validos):
    def pausa(minimo, maximo):
        cliente.put("/api/generador", json={**cliente.get("/api/generador").json(), "fuente": "sintetica"})
        if len(cliente.get("/api/historial").json()) == 2:
            raise KeyboardInterrupt
        return 0.0

    fuentes = {"real": FuenteFija(datos_validos), "sintetica": FuenteFija(datos_validos)}
    monkeypatch.setattr(principal, "Emisor", lambda servicio: Emisor(servicio, cliente))
    monkeypatch.setattr(principal, "crear_fuentes", lambda *argumentos: fuentes)
    monkeypatch.setattr(principal, "uniform", pausa)
    monkeypatch.setattr("proveedor.calibrador.LECTURA_S", -1)
    monkeypatch.setattr(sys, "argv", ["proveedor", "--servicio", "http://testserver", "--escenario", "faltantes",
                                      "--proporcion", "1"])
    principal.main()
    real, simulado = reversed(cliente.get("/api/historial").json())
    assert (real["origen"], simulado["origen"]) == ("real", "sintetica")
    assert real["alertas"] == [] and simulado["alertas"][0]["tipo"] == "faltante"
