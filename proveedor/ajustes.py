import pandas as pd

from dominio.calibracion import CLIMAS, Calibracion
from dominio.esquema import POR_NOMBRE

SUMAS = {"temperatura_max": 2.5, "dias_sin_lluvia": 7.0, "precipitacion": -4.0, "lluvia_7d": -15.0}
FACTORES = {"humedad_min": -0.15, "humedad_suelo": -0.15, "deficit_vapor": 0.3, "viento_max": 0.1}


def elegir_filas(referencia: pd.DataFrame, calibracion: Calibracion, mes: int) -> pd.DataFrame:
    del_mes = referencia[referencia["mes"] == (calibracion.mes or mes)]
    filas = del_mes if len(del_mes) else referencia
    if calibracion.fuego == "natural":
        return filas
    con_fuego = (filas["viirs_hoy"] > 0) | (filas["focos_hoy"] > 0)
    elegidas = filas[con_fuego] if calibracion.fuego == "con_fuego" else filas[~con_fuego]
    return elegidas if len(elegidas) else filas


def ajustar_clima(datos: dict, clima: str) -> dict:
    nivel = CLIMAS[clima]
    sumados = {nombre: datos[nombre] + paso * nivel for nombre, paso in SUMAS.items()}
    escalados = {nombre: datos[nombre] * (1 + factor * nivel) for nombre, factor in FACTORES.items()}
    return {**datos, **{nombre: POR_NOMBRE[nombre].acotar(valor) for nombre, valor in (sumados | escalados).items()}}
