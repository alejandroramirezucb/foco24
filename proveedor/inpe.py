import csv
import re
from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime, timedelta

import httpx

from proveedor.paralelo import en_paralelo

BASE = "https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/10min/"
DIARIO = "https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/diario/America_Sul/"
SATELITE_REFERENCIA = "AQUA_M-T"
ARCHIVOS_24_HORAS = 144
DESFASE_BOLIVIA = timedelta(hours=4)
PATRON = re.compile(r'href="(focos_10min_\d{8}_\d{4}\.csv)"')
PATRON_DIARIO = re.compile(r'href="focos_diario_(\d{8})\.csv"')


@dataclass(frozen=True)
class Foco:
    latitud: float
    longitud: float
    satelite: str
    momento: datetime

    @property
    def dia(self) -> date:
        return (self.momento - DESFASE_BOLIVIA).date()


class Inpe:
    def __init__(self, cliente: httpx.Client):
        self._cliente = cliente
        self._archivos: dict[str, list[Foco]] = {}
        self._diarios: dict[date, list[Foco]] = {}

    def focos_24_horas(self) -> list[Foco]:
        indice = self._cliente.get(BASE)
        indice.raise_for_status()
        recientes = sorted(set(PATRON.findall(indice.text)))[-ARCHIVOS_24_HORAS:]
        faltan = [nombre for nombre in recientes if nombre not in self._archivos]
        nuevos = dict(zip(faltan, en_paralelo(self._descargar, [BASE + nombre for nombre in faltan]), strict=True))
        self._archivos = {nombre: self._archivos[nombre] if nombre in self._archivos else nuevos[nombre]
                          for nombre in recientes}
        return [foco for focos in self._archivos.values() for foco in focos]

    def focos_diarios(self, dias: list[date]) -> list[Foco]:
        indice = self._cliente.get(DIARIO)
        indice.raise_for_status()
        publicados = {datetime.strptime(dia, "%Y%m%d").date() for dia in PATRON_DIARIO.findall(indice.text)}
        faltan = [dia for dia in dias if dia in publicados and dia not in self._diarios]
        urls = [f"{DIARIO}focos_diario_{dia:%Y%m%d}.csv" for dia in faltan]
        nuevos = dict(zip(faltan, en_paralelo(self._descargar_referencia, urls), strict=True))
        self._diarios = {dia: self._diarios[dia] if dia in self._diarios else nuevos[dia]
                         for dia in dias if dia in publicados}
        return [foco for focos in self._diarios.values() for foco in focos]

    def _descargar(self, url: str, solo: str | None = None) -> list[Foco]:
        with self._cliente.stream("GET", url) as respuesta:
            respuesta.raise_for_status()
            return leer_csv(respuesta.iter_lines(), solo)

    def _descargar_referencia(self, url: str) -> list[Foco]:
        return self._descargar(url, SATELITE_REFERENCIA)


def leer_csv(lineas: Iterable[str], solo: str | None = None) -> list[Foco]:
    filas = csv.DictReader(lineas, skipinitialspace=True)
    return [Foco(float(fila["lat"]), float(fila["lon"]), satelite,
                 datetime.fromisoformat(fila.get("data") or fila["data_hora_gmt"]))
            for fila in filas if (satelite := fila["satelite"].strip()) == solo or solo is None]


def de_referencia(focos: list[Foco]) -> list[Foco]:
    return [foco for foco in focos if foco.satelite == SATELITE_REFERENCIA]
