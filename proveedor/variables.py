from dataclasses import dataclass
from datetime import date, timedelta

from dominio.grilla import Conteo
from dominio.zonas import Zona

UMBRAL_LLUVIA_MM = 1.0
DIAS_DE_LLUVIA = 7
DIAS_DE_FOCOS = 7
TOPE_SIN_FOCO = 30
DIAS_DE_HISTORIA = TOPE_SIN_FOCO + 1


@dataclass(frozen=True)
class Viirs:
    dias: list[Conteo]
    intensidad: Conteo


@dataclass(frozen=True)
class Clima:
    fechas: list[str]
    series: dict[str, list[float | None]]

    def valor(self, variable: str, dia: date) -> float | None:
        return self.series[variable][self.fechas.index(dia.isoformat())]

    def hasta(self, variable: str, dia: date) -> list[float | None]:
        return self.series[variable][: self.fechas.index(dia.isoformat()) + 1]


def dias_sin_lluvia(lluvias: list[float | None]) -> int:
    dias = 0
    for lluvia in reversed(lluvias):
        if lluvia is None or lluvia >= UMBRAL_LLUVIA_MM:
            break
        dias += 1
    return dias


def dias_sin_foco(focos: list[int]) -> int:
    dias = 0
    for cantidad in reversed(focos[-TOPE_SIN_FOCO:]):
        if cantidad > 0:
            break
        dias += 1
    return dias


HISTORIAL = ("focos_hoy", "focos_vecinos", "focos_ayer", "focos_7d", "vecinos_7d", "dias_sin_foco")


def historial_de_focos(zona: Zona, dias: list[Conteo]) -> dict:
    if not dias:
        return dict.fromkeys(HISTORIAL)
    propios = [conteo.en(zona.fila, zona.columna) for conteo in dias]
    vecinos = [conteo.vecinos(zona.fila, zona.columna) for conteo in dias]
    return {
        "focos_hoy": float(propios[-1]),
        "focos_vecinos": float(vecinos[-1]),
        "focos_ayer": float(propios[-2] if len(propios) > 1 else 0),
        "focos_7d": float(sum(propios[-DIAS_DE_FOCOS:])),
        "vecinos_7d": float(sum(vecinos[-DIAS_DE_FOCOS:])),
        "dias_sin_foco": float(dias_sin_foco(propios)),
    }


def satelite_viirs(zona: Zona, viirs: Viirs | None) -> dict:
    if viirs is None:
        return {"viirs_hoy": None, "viirs_frp": None, "dias_sin_viirs": None}
    focos = [conteo.en(zona.fila, zona.columna) for conteo in viirs.dias]
    return {
        "viirs_hoy": float(focos[-1]),
        "viirs_frp": round(float(viirs.intensidad.en(zona.fila, zona.columna)), 1),
        "dias_sin_viirs": float(dias_sin_foco(focos)),
    }


def construir(zona: Zona, clima: Clima, dias: list[Conteo], viirs: Viirs | None, terra: Conteo | None,
              manana: date) -> dict:
    lluvias = clima.hasta("precipitacion", manana - timedelta(days=1))
    pronostico = {
        variable: clima.valor(variable, manana)
        for variable in ("temperatura_max", "humedad_min", "precipitacion",
                         "viento_max", "deficit_vapor", "humedad_suelo")
    }
    return {
        **pronostico,
        "dias_sin_lluvia": float(dias_sin_lluvia(lluvias)),
        "lluvia_7d": round(sum(lluvia or 0.0 for lluvia in lluvias[-DIAS_DE_LLUVIA:]), 1),
        **historial_de_focos(zona, dias),
        **satelite_viirs(zona, viirs),
        "terra_noche": None if terra is None else float(terra.en(zona.fila, zona.columna)),
        "mes": float(manana.month),
        "latitud": zona.latitud,
        "longitud": zona.longitud,
    }
