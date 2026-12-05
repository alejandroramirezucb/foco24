import time
from dataclasses import asdict

from dominio.calibracion import Calibracion
from proveedor.emisor import Emisor

LECTURA_S = 1


class Calibrador:
    def __init__(self, emisor: Emisor | None, inicial: Calibracion):
        self._emisor = emisor
        self._calibracion = inicial
        self._publicada = False
        self._leida = float("-inf")

    def actual(self) -> Calibracion:
        if self._emisor is None or time.monotonic() - self._leida < LECTURA_S:
            return self._calibracion
        self._leida = time.monotonic()
        if not self._publicada:
            self._publicada = self._emisor.calibrar(asdict(self._calibracion)) is not None
        elif datos := self._emisor.calibracion():
            self._calibracion = Calibracion(**datos)
        return self._calibracion
