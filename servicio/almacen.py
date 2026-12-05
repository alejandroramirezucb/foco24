import json
import threading
from contextlib import suppress
from pathlib import Path

from servicio.dialectos import elegir_dialecto
from servicio.filtro import Filtro

MAXIMO_EVENTOS = 50_000
PODA_CADA = 500


class Almacen:
    def __init__(self, destino: Path | str, maximo: int = MAXIMO_EVENTOS, poda_cada: int = PODA_CADA):
        self._dialecto = elegir_dialecto(str(destino))
        self._maximo, self._poda_cada = maximo, poda_cada
        self._candado = threading.RLock()
        self._conexion = None
        self._ultimos: dict[str, dict] | None = None
        for sentencia in self._dialecto.esquema():
            self._ejecutar(sentencia)

    def guardar(self, evento: dict) -> int:
        cuerpo = json.dumps(evento, ensure_ascii=False)
        with self._candado:
            return self._insertar(evento, cuerpo)

    def _insertar(self, evento: dict, cuerpo: str) -> int:
        filas = self._ejecutar("INSERT INTO eventos (recibido_en, zona, cuerpo) VALUES (?, ?, ?) RETURNING id",
                               (evento["recibido_en"], evento["zona"], cuerpo))
        identificador = filas[0][0]
        if identificador % self._poda_cada == 0:
            self._ejecutar("DELETE FROM eventos WHERE id <= ?", (identificador - self._maximo,))
        if self._ultimos is not None:
            self._ultimos[evento["zona"]] = {**evento, "id": identificador}
        return identificador

    def recientes(self, limite: int, filtro: Filtro | None = None) -> list[dict]:
        condicion, valores = (filtro or Filtro()).condicion(self._dialecto)
        return self._leer(f"SELECT id, cuerpo FROM eventos {condicion} ORDER BY id DESC LIMIT ?",
                          [*valores, limite])

    def ultimos_por_zona(self) -> list[dict]:
        with self._candado:
            if self._ultimos is None:
                consulta = "SELECT id, cuerpo FROM eventos WHERE id IN (SELECT MAX(id) FROM eventos GROUP BY zona)"
                self._ultimos = {evento["zona"]: evento for evento in self._leer(consulta)}
            return list(self._ultimos.values())

    def recordar(self, nombre: str, guardado_en: str, contenido: dict) -> None:
        self._ejecutar("INSERT INTO memoria (nombre, guardado_en, contenido) VALUES (?, ?, ?) ON CONFLICT (nombre) "
                       "DO UPDATE SET guardado_en = excluded.guardado_en, contenido = excluded.contenido",
                       (nombre, guardado_en, json.dumps(contenido, ensure_ascii=False)))

    def recuerdo(self, nombre: str) -> dict | None:
        filas = self._ejecutar("SELECT guardado_en, contenido FROM memoria WHERE nombre = ?", (nombre,))
        return {"guardado_en": filas[0][0], "contenido": json.loads(filas[0][1])} if filas else None

    def total(self) -> int:
        return self._ejecutar("SELECT COUNT(*) FROM eventos")[0][0]

    def _leer(self, consulta: str, valores: list | tuple = ()) -> list[dict]:
        return [{**json.loads(cuerpo), "id": id_} for id_, cuerpo in self._ejecutar(consulta, valores)]

    def _ejecutar(self, consulta: str, valores: list | tuple = ()) -> list[tuple]:
        with self._candado:
            try:
                return self._consultar(consulta, valores)
            except self._dialecto.reconectables:
                self._cerrar()
                return self._consultar(consulta, valores)

    def _consultar(self, consulta: str, valores: list | tuple) -> list[tuple]:
        if self._conexion is None:
            self._conexion = self._dialecto.conectar()
        try:
            cursor = self._conexion.execute(self._dialecto.traducir(consulta), valores)
            filas = cursor.fetchall() if cursor.description else []
        except self._dialecto.reconectables:
            raise
        except Exception:
            self._conexion.rollback()
            raise
        self._conexion.commit()
        return filas

    def _cerrar(self) -> None:
        if self._conexion is not None:
            with suppress(*self._dialecto.reconectables):
                self._conexion.close()
        self._conexion = None
