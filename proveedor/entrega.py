import json
from collections import deque

from proveedor.emisor import Emisor, SinConexion

MAXIMO_PENDIENTES = 500


class Entrega:
    def __init__(self, emisor: Emisor):
        self._emisor = emisor
        self._pendientes: deque[dict] = deque(maxlen=MAXIMO_PENDIENTES)

    @property
    def pendientes(self) -> int:
        return len(self._pendientes)

    def enviar(self, registro: dict) -> None:
        self._pendientes.append(registro)
        while self._pendientes:
            try:
                evento = self._emisor.registro(self._pendientes[0])
            except SinConexion:
                print(json.dumps({"estado": "en_espera", "pendientes": self.pendientes}), flush=True)
                return
            self._pendientes.popleft()
            if evento:
                resumen = {clave: evento[clave] for clave in ("id", "zona", "probabilidad")}
                print(json.dumps(resumen), flush=True)
