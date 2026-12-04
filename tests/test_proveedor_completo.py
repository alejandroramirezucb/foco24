import json
import sys
import threading

import pytest

from proveedor import __main__ as principal
from proveedor.emisor import Emisor


def test_el_generador_envia_registros_al_servicio_hasta_que_lo_detienen(monkeypatch, cliente, capsys):
    pausas = []

    def pausa(minimo, maximo):
        pausas.append((minimo, maximo))
        if len(pausas) == 3:
            raise KeyboardInterrupt
        return 0.0

    monkeypatch.setattr(principal, "Emisor", lambda servicio: Emisor(servicio, cliente))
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
    assert principal.esperar_registro(FuenteLenta(2), "Z0606", hilo) == {"zona": "Z0606"}
    vivo.set()
    hilo.join()
    with pytest.raises(SystemExit):
        principal.esperar_registro(FuenteLenta(1), "Z0606", hilo)
