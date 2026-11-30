import csv
import io
from dataclasses import dataclass
from datetime import date, datetime, timedelta

import httpx

from dominio.grilla import ESTE, NORTE, OESTE, SUR
from proveedor.paralelo import en_paralelo

URL = "https://firms.modaps.eosdis.nasa.gov/api/area/csv/{}/{}/{},{},{},{}/{}/{}"
EN_VIVO = "VIIRS_NOAA20_NRT"
HISTORICO = "VIIRS_NOAA20_SP"
MODIS_EN_VIVO = "MODIS_NRT"
MODIS_HISTORICO = "MODIS_SP"
DIAS_POR_CONSULTA = 5
CONFIANZAS = {"n", "h"}
CONFIANZA_MINIMA_MODIS = 30
DESFASE_BOLIVIA = timedelta(hours=4)


@dataclass(frozen=True)
class FocoFirms:
    latitud: float
    longitud: float
    frp: float
    dia: date
    satelite: str
    noche: bool


class Firms:
    def __init__(self, cliente: httpx.Client, clave: str | None):
        self._cliente = cliente
        self._clave = clave

    def focos(self, desde: date, hasta: date, fuente: str = EN_VIVO) -> list[FocoFirms]:
        return [foco for texto in self.archivos(desde, hasta, fuente) for foco in leer_csv(texto)]

    def archivos(self, desde: date, hasta: date, fuente: str = EN_VIVO) -> list[str]:
        if not self._clave:
            raise ValueError("Falta la variable de entorno FIRMS_MAP_KEY")
        inicios = [desde + timedelta(days=dias) for dias in range(0, (hasta - desde).days + 1, DIAS_POR_CONSULTA)]
        return en_paralelo(lambda inicio: self.descargar(fuente, inicio), inicios)

    def descargar(self, fuente: str, inicio: date) -> str:
        url = URL.format(self._clave, fuente, OESTE, SUR, ESTE, NORTE, DIAS_POR_CONSULTA, inicio.isoformat())
        respuesta = self._cliente.get(url)
        respuesta.raise_for_status()
        if not respuesta.text.startswith("latitude"):
            raise ValueError("FIRMS no devolvió focos")
        return respuesta.text


def leer_csv(texto: str) -> list[FocoFirms]:
    return [FocoFirms(float(fila["latitude"]), float(fila["longitude"]), float(fila["frp"]), dia_en_bolivia(fila),
                      fila["satellite"], fila["daynight"] == "N")
            for fila in csv.DictReader(io.StringIO(texto)) if confiable(fila["confidence"])]


def confiable(confianza: str) -> bool:
    if confianza.isalpha():
        return confianza in CONFIANZAS
    return float(confianza) >= CONFIANZA_MINIMA_MODIS


def dia_en_bolivia(fila: dict) -> date:
    hora = int(fila["acq_time"])
    momento = datetime.fromisoformat(fila["acq_date"]) + timedelta(hours=hora // 100, minutes=hora % 100)
    return (momento - DESFASE_BOLIVIA).date()
