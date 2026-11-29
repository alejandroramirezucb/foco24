from dataclasses import dataclass, field
from math import isfinite


@dataclass(frozen=True)
class Variable:
    nombre: str
    etiqueta: str
    unidad: str
    minimo: float
    maximo: float

    def admite(self, valor: float) -> bool:
        return self.minimo <= valor <= self.maximo

    def acotar(self, valor: float) -> float:
        return round(min(max(valor, self.minimo), self.maximo), 3)


VARIABLES = (
    Variable("temperatura_max", "Temperatura máxima", "°C", -5, 50),
    Variable("humedad_min", "Humedad mínima", "%", 0, 100),
    Variable("precipitacion", "Lluvia del día", "mm", 0, 300),
    Variable("viento_max", "Viento máximo", "km/h", 0, 150),
    Variable("deficit_vapor", "Sequedad del aire", "kPa", 0, 10),
    Variable("humedad_suelo", "Humedad del suelo", "m³/m³", 0, 0.7),
    Variable("dias_sin_lluvia", "Días sin lluvia", "días", 0, 365),
    Variable("lluvia_7d", "Lluvia de 7 días", "mm", 0, 1000),
    Variable("focos_hoy", "Focos hoy en la zona", "focos", 0, 1000),
    Variable("focos_vecinos", "Focos hoy en zonas vecinas", "focos", 0, 5000),
    Variable("focos_ayer", "Focos ayer en la zona", "focos", 0, 1000),
    Variable("focos_7d", "Focos de 7 días en la zona", "focos", 0, 7000),
    Variable("vecinos_7d", "Focos de 7 días en zonas vecinas", "focos", 0, 35000),
    Variable("dias_sin_foco", "Días sin foco en la zona", "días", 0, 30),
    Variable("viirs_hoy", "Focos VIIRS hoy en la zona", "focos", 0, 20000),
    Variable("viirs_frp", "Intensidad VIIRS hoy en la zona", "MW", 0, 500000),
    Variable("dias_sin_viirs", "Días sin foco VIIRS en la zona", "días", 0, 30),
    Variable("terra_noche", "Focos de Terra anoche en la zona", "focos", 0, 1000),
    Variable("mes", "Mes", "", 1, 12),
    Variable("latitud", "Latitud de la zona", "°", -21, -13),
    Variable("longitud", "Longitud de la zona", "°", -65, -57),
)

NOMBRES = tuple(variable.nombre for variable in VARIABLES)
POR_NOMBRE = {variable.nombre: variable for variable in VARIABLES}


@dataclass
class Revision:
    limpio: dict
    faltantes: list = field(default_factory=list)
    fuera_de_rango: list = field(default_factory=list)


def revisar(datos: dict) -> Revision:
    revision = Revision(limpio={})
    for variable in VARIABLES:
        valor = datos.get(variable.nombre)
        if valor is None or not isfinite(valor):
            revision.faltantes.append(variable.nombre)
            revision.limpio[variable.nombre] = None
        elif not variable.admite(valor):
            revision.fuera_de_rango.append(variable.nombre)
            revision.limpio[variable.nombre] = None
        else:
            revision.limpio[variable.nombre] = float(valor)
    return revision
