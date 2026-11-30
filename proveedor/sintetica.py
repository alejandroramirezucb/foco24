from collections.abc import Callable
from datetime import UTC, datetime
from pathlib import Path
from random import Random

import pandas as pd

from dominio.esquema import POR_NOMBRE
from dominio.zonas import Zona
from modelo.repositorio import leer_referencia, version_actual
from proveedor.ajustes import ajustar_clima, elegir_filas
from proveedor.calendario import manana_en_bolivia, miles
from proveedor.calibrador import Calibrador
from proveedor.consulta import Consulta

PRONOSTICO = ("temperatura_max", "humedad_min", "precipitacion", "viento_max", "deficit_vapor", "humedad_suelo")
VARIACION = 0.05
REFRESCO_S = 3600


class FuenteSintetica:
    def __init__(self, modelos: Path, informar: Callable[[dict], None], calibrador: Calibrador,
                 azar: Random | None = None):
        self._modelos = modelos
        self._informar = informar
        self._calibrador = calibrador
        self._azar = azar or Random()
        self._referencia = pd.DataFrame()
        self._consulta = Consulta("generador", REFRESCO_S, self._leer)

    def actualizar(self) -> None:
        if informe := self._consulta.pendiente():
            self._informar(informe)

    def crear(self, zona: Zona) -> dict | None:
        if self._referencia.empty:
            return None
        manana = manana_en_bolivia()
        calibracion = self._calibrador.actual()
        filas = elegir_filas(self._referencia, calibracion, manana.month)
        fila = {nombre: float(valor) for nombre, valor in filas.iloc[self._azar.randrange(len(filas))].items()}
        variados = {**fila, **{nombre: self._variar(nombre, fila[nombre]) for nombre in PRONOSTICO}}
        datos = {**ajustar_clima(variados, calibracion.clima), "latitud": zona.latitud, "longitud": zona.longitud}
        return {
            "zona": zona.id,
            "fecha": manana.isoformat(),
            "enviado_en": datetime.now(UTC).isoformat(),
            "datos": datos,
        }

    def _variar(self, nombre: str, valor: float) -> float:
        return POR_NOMBRE[nombre].acotar(valor * self._azar.uniform(1 - VARIACION, 1 + VARIACION))

    def _leer(self) -> str:
        self._referencia = leer_referencia(self._modelos)
        return f"{miles(len(self._referencia))} filas de la muestra de entrenamiento de {version_actual(self._modelos)}"
