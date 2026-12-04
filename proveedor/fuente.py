import threading
from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta

from dominio.grilla import Conteo
from dominio.zonas import Zona
from proveedor.calendario import hoy_en_bolivia, miles
from proveedor.consulta import Consulta
from proveedor.firms import MODIS_EN_VIVO, Firms, FocoFirms
from proveedor.historia import (
    conteos_por_dia,
    terra_de_noche,
    ultimo_dia,
    viirs_por_dia,
)
from proveedor.inpe import Foco, Inpe, de_referencia
from proveedor.mapa import Mapa
from proveedor.open_meteo import Pronosticador
from proveedor.paralelo import en_paralelo
from proveedor.variables import DIAS_DE_HISTORIA, Clima, Viirs, construir

REFRESCO_CLIMA_S = 10800
REFRESCO_FOCOS_S = 600
REFRESCO_FIRMS_S = 1800


class FuenteReal:
    def __init__(self, open_meteo: Pronosticador, inpe: Inpe, firms: Firms, zonas: list[Zona],
                 informar: Callable[[dict], None], mapa: Mapa):
        self._open_meteo, self._inpe, self._firms = open_meteo, inpe, firms
        self._zonas, self._informar, self._mapa = zonas, informar, mapa
        self._candado = threading.Lock()
        self._climas: dict[str, Clima] = {}
        self._aqua: set[Foco] = set()
        self._focos_viirs: list[FocoFirms] | None = None
        self._focos_modis: list[FocoFirms] | None = None
        self._ultimo: date | None = None
        self._dias: list[Conteo] = []
        self._viirs: Viirs | None = None
        self._terra: Conteo | None = None
        self._consultas = [Consulta("open_meteo", REFRESCO_CLIMA_S, self._leer_clima),
                           Consulta("inpe", REFRESCO_FOCOS_S, self._leer_focos),
                           Consulta("firms", REFRESCO_FIRMS_S, self._leer_viirs),
                           Consulta("modis", REFRESCO_FIRMS_S, self._leer_modis)]

    def actualizar(self) -> None:
        for informe in en_paralelo(Consulta.pendiente, self._consultas):
            if informe:
                self._informar(informe)
        self._mapa.publicar()

    def crear(self, zona: Zona) -> dict | None:
        with self._candado:
            clima = self._climas.get(zona.id)
            if clima is None or any(consulta.informe is None for consulta in self._consultas):
                return None
            objetivo = (self._ultimo or hoy_en_bolivia()) + timedelta(days=1)
            datos = construir(zona, clima, self._dias, self._viirs, self._terra, objetivo)
        return {"zona": zona.id, "fecha": objetivo.isoformat(), "enviado_en": datetime.now(UTC).isoformat(), "datos": datos}

    def _leer_clima(self) -> str:
        climas = self._open_meteo.pronostico(self._zonas)
        with self._candado:
            self._climas = climas
        return f"Pronóstico de {len(climas)} zonas"

    def _leer_focos(self) -> str:
        focos = self._inpe.focos_24_horas()
        referencia = de_referencia(focos)
        previos = self._inpe.focos_diarios([hoy_en_bolivia() - timedelta(days=dias)
                                            for dias in range(DIAS_DE_HISTORIA - 1, 0, -1)])
        self._mapa.cargar(focos)
        with self._candado:
            self._aqua = set(referencia) | set(previos)
            self._historia()
        return (f"{miles(len(focos))} focos en 24 h, {miles(len(referencia))} del satélite de referencia, "
                f"{len(self._dias)} días de historia")

    def _leer_viirs(self) -> str:
        hoy = hoy_en_bolivia()
        focos = self._firms.focos(hoy - timedelta(days=DIAS_DE_HISTORIA), hoy)
        with self._candado:
            self._focos_viirs = focos
            self._historia()
        return f"{miles(len(focos))} focos VIIRS de NOAA-20 en {DIAS_DE_HISTORIA} días"

    def _leer_modis(self) -> str:
        hoy = hoy_en_bolivia()
        focos = self._firms.focos(hoy - timedelta(days=1), hoy, MODIS_EN_VIVO)
        with self._candado:
            self._focos_modis = focos
            self._historia()
        return f"{miles(len(focos))} focos MODIS de Terra y Aqua en 2 días"

    def _historia(self) -> None:
        self._ultimo = ultimo_dia(self._aqua, hoy_en_bolivia())
        self._dias = conteos_por_dia(self._aqua, self._ultimo) if self._aqua else []
        self._viirs = None if self._focos_viirs is None else viirs_por_dia(self._focos_viirs, self._ultimo)
        self._terra = None if self._focos_modis is None else terra_de_noche(self._focos_modis, self._ultimo)

