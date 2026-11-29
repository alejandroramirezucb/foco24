from dataclasses import dataclass

ESCENARIOS = ("normal", "faltantes", "atipicos", "deriva")
CLIMAS = {"lluvioso": -1, "normal": 0, "seco": 1, "extremo": 2}
FUEGOS = ("natural", "sin_fuego", "con_fuego")
RITMOS = {"lento": (8.0, 12.0), "normal": None, "rapido": (1.0, 2.0)}


@dataclass(frozen=True)
class Calibracion:
    mes: int | None = None
    clima: str = "normal"
    fuego: str = "natural"
    fallas: str = "normal"
    ritmo: str = "normal"

    def intervalo(self, normal: tuple[float, float]) -> tuple[float, float]:
        return RITMOS[self.ritmo] or normal
