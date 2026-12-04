from typing import Protocol

import httpx

from dominio.zonas import Zona
from proveedor.paralelo import en_paralelo
from proveedor.variables import Clima

PRONOSTICO = "https://api.open-meteo.com/v1/forecast"
HISTORICO = "https://archive-api.open-meteo.com/v1/archive"
DIARIAS = {
    "temperature_2m_max": "temperatura_max",
    "relative_humidity_2m_min": "humedad_min",
    "precipitation_sum": "precipitacion",
    "wind_speed_10m_max": "viento_max",
    "vapour_pressure_deficit_max": "deficit_vapor",
    "soil_moisture_0_to_7cm_mean": "humedad_suelo",
}
ZONA_HORARIA = "America/La_Paz"
DIAS_PREVIOS = 60
LOTE = 50


class Pronosticador(Protocol):
    def pronostico(self, zonas: list[Zona]) -> dict[str, Clima]: ...


class OpenMeteo:
    def __init__(self, cliente: httpx.Client):
        self._cliente = cliente

    def pronostico(self, zonas: list[Zona]) -> dict[str, Clima]:
        lotes = [zonas[inicio:inicio + LOTE] for inicio in range(0, len(zonas), LOTE)]
        return {zona: clima for climas in en_paralelo(self._lote, lotes) for zona, clima in climas.items()}

    def _lote(self, lote: list[Zona]) -> dict[str, Clima]:
        respuesta = self._cliente.get(PRONOSTICO, params=parametros(lote))
        respuesta.raise_for_status()
        puntos = respuesta.json()
        puntos = puntos if isinstance(puntos, list) else [puntos]
        return {zona.id: leer(punto) for zona, punto in zip(lote, puntos, strict=True)}


def coordenadas(zonas: list[Zona]) -> dict:
    return {
        "latitude": ",".join(str(zona.latitud) for zona in zonas),
        "longitude": ",".join(str(zona.longitud) for zona in zonas),
        "daily": ",".join(DIARIAS),
        "timezone": ZONA_HORARIA,
    }


def parametros(zonas: list[Zona]) -> dict:
    return {**coordenadas(zonas), "past_days": DIAS_PREVIOS, "forecast_days": 2}


def parametros_historicos(zona: Zona, inicio: str, fin: str) -> dict:
    return {**coordenadas([zona]), "start_date": inicio, "end_date": fin}


def leer(punto: dict) -> Clima:
    diario = punto["daily"]
    return Clima(fechas=diario["time"], series={nuestra: diario[suya] for suya, nuestra in DIARIAS.items()})
