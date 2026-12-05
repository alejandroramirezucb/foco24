from dominio.calibracion import Calibracion
from proveedor.ajustes import ajustar_clima
from proveedor.calibrador import Calibrador


class EmisorFalso:
    def __init__(self):
        self.publicadas = []
        self.guardada = {"mes": 9, "clima": "seco", "fuego": "natural", "fallas": "deriva", "ritmo": "rapido"}

    def calibrar(self, calibracion):
        self.publicadas.append(calibracion)
        return calibracion

    def calibracion(self):
        return self.guardada


def test_el_clima_seco_calienta_y_seca_dentro_del_rango(datos_validos):
    seco = ajustar_clima(datos_validos, "extremo")
    lluvioso = ajustar_clima(datos_validos, "lluvioso")
    assert seco["temperatura_max"] == datos_validos["temperatura_max"] + 5
    assert seco["humedad_min"] < datos_validos["humedad_min"] < lluvioso["humedad_min"]
    assert seco["precipitacion"] == 0 and lluvioso["precipitacion"] == 4


def test_el_calibrador_publica_la_inicial_y_despues_lee_la_del_panel(monkeypatch):
    emisor = EmisorFalso()
    calibrador = Calibrador(emisor, Calibracion(fallas="faltantes"))
    assert calibrador.actual().fallas == "faltantes" and emisor.publicadas[0]["fallas"] == "faltantes"
    monkeypatch.setattr("proveedor.calibrador.LECTURA_S", -1)
    actual = calibrador.actual()
    assert (actual.mes, actual.fallas) == (9, "deriva") and actual.intervalo((4, 10)) == (1.0, 2.0)


def test_sin_servicio_la_calibracion_queda_fija():
    assert Calibrador(None, Calibracion()).actual().intervalo((4, 10)) == (4, 10)


def test_el_servicio_guarda_y_valida_la_calibracion(cliente):
    assert cliente.get("/api/generador").json()["clima"] == "normal"
    assert cliente.put("/api/generador", json={"clima": "seco", "mes": 9}).json()["mes"] == 9
    assert cliente.get("/api/generador").json()["clima"] == "seco"
    assert cliente.put("/api/generador", json={"clima": "tormenta"}).status_code == 422


def test_el_panel_elige_entre_datos_reales_y_simulados(cliente):
    assert cliente.get("/api/generador").json()["fuente"] == "real"
    assert cliente.put("/api/generador", json={"fuente": "sintetica"}).json()["fuente"] == "sintetica"
    assert cliente.put("/api/generador", json={"fuente": "otra"}).status_code == 422
