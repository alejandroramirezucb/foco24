from proveedor.emisor import SinConexion
from proveedor.entrega import Entrega


class EmisorIntermitente:
    def __init__(self):
        self.disponible = False
        self.recibidos = []

    def registro(self, registro):
        if not self.disponible:
            raise SinConexion("servicio caído")
        self.recibidos.append(registro["zona"])
        return {"id": len(self.recibidos), "zona": registro["zona"], "probabilidad": 0.1}


def test_guarda_los_registros_mientras_el_servicio_esta_caido_y_los_reenvia_en_orden():
    emisor = EmisorIntermitente()
    entrega = Entrega(emisor)
    entrega.enviar({"zona": "Z0105"})
    entrega.enviar({"zona": "Z0106"})
    assert entrega.pendientes == 2 and emisor.recibidos == []
    emisor.disponible = True
    entrega.enviar({"zona": "Z0108"})
    assert entrega.pendientes == 0 and emisor.recibidos == ["Z0105", "Z0106", "Z0108"]
