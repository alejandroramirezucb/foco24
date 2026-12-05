from dataclasses import asdict
from datetime import UTC, datetime
from time import perf_counter

from dominio.esquema import Revision, revisar
from dominio.riesgo import Umbrales
from dominio.zonas import Zona
from modelo.predictor import Predictor
from servicio.almacen import Almacen
from servicio.contrato import Registro
from servicio.difusor import Difusor
from servicio.vigia import Vigia


class ZonaDesconocida(ValueError):
    pass


class Procesador:
    def __init__(self, predictor: Predictor, vigia: Vigia, almacen: Almacen,
                 difusor: Difusor, zonas: dict[str, Zona], version: str, umbrales: Umbrales):
        self._predictor = predictor
        self._vigia = vigia
        self._almacen = almacen
        self._difusor = difusor
        self._zonas = zonas
        self._version = version
        self._umbrales = umbrales

    def procesar(self, registro: Registro) -> dict:
        inicio = perf_counter()
        zona = self._zonas.get(registro.zona)
        if zona is None:
            raise ZonaDesconocida(f"La zona {registro.zona} no existe")
        revision = revisar(registro.datos)
        probabilidad, razones = self._predictor.predecir(revision.limpio)
        alertas = self._alertas(revision) + self._vigia.observar(revision.limpio)
        evento = self._evento(registro, zona, probabilidad, razones, alertas)
        evento["latencia_ms"] = round((perf_counter() - inicio) * 1000, 2)
        evento["id"] = self._almacen.guardar(evento)
        self._difusor.publicar(evento)
        return evento

    def _evento(self, registro: Registro, zona: Zona, probabilidad, razones, alertas) -> dict:
        return {
            "recibido_en": datetime.now(UTC).isoformat(),
            "enviado_en": registro.enviado_en.isoformat() if registro.enviado_en else None,
            "zona": zona.id,
            "fila": zona.fila,
            "columna": zona.columna,
            "latitud": zona.latitud,
            "longitud": zona.longitud,
            "provincia": zona.provincia,
            "fecha": registro.fecha.isoformat(),
            "datos": registro.datos,
            "probabilidad": round(probabilidad, 4),
            "nivel": self._umbrales.nivel(probabilidad),
            "razones": [asdict(razon) for razon in razones],
            "alertas": alertas,
            "version": self._version,
            "origen": registro.origen,
        }

    @staticmethod
    def _alertas(revision: Revision) -> list[dict]:
        alertas = []
        if revision.faltantes:
            alertas.append({"tipo": "faltante", "variables": revision.faltantes,
                            "mensaje": "Datos faltantes completados con la mediana del entrenamiento"})
        if revision.fuera_de_rango:
            alertas.append({"tipo": "fuera_de_rango", "variables": revision.fuera_de_rango,
                            "mensaje": "Valores imposibles descartados y completados"})
        return alertas
