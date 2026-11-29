from random import Random

from dominio.esquema import VARIABLES

VARIABLE_DERIVA = "temperatura_max"
PASO_DERIVA = 0.5
TOPE_DERIVA = 12.0


class Escenario:
    def __init__(self, nombre: str = "normal", proporcion: float = 0.2, azar: Random | None = None):
        self.nombre = nombre
        self.proporcion = proporcion
        self._azar = azar or Random()
        self._deriva = 0.0

    def aplicar(self, datos: dict) -> dict:
        if self.nombre == "deriva":
            return self._derivar(datos)
        if self.nombre == "normal" or self._azar.random() >= self.proporcion:
            return datos
        variable = self._azar.choice(VARIABLES)
        valor = None if self.nombre == "faltantes" else variable.maximo + (variable.maximo - variable.minimo)
        return {**datos, variable.nombre: valor}

    def _derivar(self, datos: dict) -> dict:
        self._deriva = min(self._deriva + PASO_DERIVA, TOPE_DERIVA)
        if datos.get(VARIABLE_DERIVA) is None:
            return datos
        return {**datos, VARIABLE_DERIVA: round(datos[VARIABLE_DERIVA] + self._deriva, 1)}
