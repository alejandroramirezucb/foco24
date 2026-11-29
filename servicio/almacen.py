import json
from contextlib import closing
from dataclasses import dataclass
from pathlib import Path

from servicio.dialectos import Dialecto, elegir_dialecto

MAXIMO_EVENTOS = 200_000
PODA_CADA = 500


@dataclass(frozen=True)
class Filtro:
    provincia: str | None = None
    nivel: str | None = None
    zona: str | None = None

    def condicion(self, dialecto: Dialecto) -> tuple[str, list]:
        activos = [(campo, valor) for campo, valor in vars(self).items() if valor]
        clausulas = " AND ".join(f"{dialecto.campo(campo)} = ?" for campo, _ in activos)
        return (f"WHERE {clausulas}" if clausulas else ""), [valor for _, valor in activos]


class Almacen:
    def __init__(self, destino: Path | str, maximo: int = MAXIMO_EVENTOS, poda_cada: int = PODA_CADA):
        self._dialecto = elegir_dialecto(str(destino))
        self._maximo, self._poda_cada = maximo, poda_cada
        for sentencia in self._dialecto.esquema():
            self._ejecutar(sentencia)

    def guardar(self, evento: dict) -> int:
        cuerpo = json.dumps(evento, ensure_ascii=False)
        filas = self._ejecutar("INSERT INTO eventos (recibido_en, zona, cuerpo) VALUES (?, ?, ?) RETURNING id",
                               (evento["recibido_en"], evento["zona"], cuerpo))
        identificador = filas[0][0]
        if identificador % self._poda_cada == 0:
            self._ejecutar("DELETE FROM eventos WHERE id <= ?", (identificador - self._maximo,))
        return identificador

    def recientes(self, limite: int, filtro: Filtro | None = None) -> list[dict]:
        condicion, valores = (filtro or Filtro()).condicion(self._dialecto)
        return self._leer(f"SELECT id, cuerpo FROM eventos {condicion} ORDER BY id DESC LIMIT ?",
                          [*valores, limite])

    def ultimos_por_zona(self) -> list[dict]:
        return self._leer("SELECT id, cuerpo FROM eventos WHERE id IN (SELECT MAX(id) FROM eventos GROUP BY zona)")

    def total(self) -> int:
        return self._ejecutar("SELECT COUNT(*) FROM eventos")[0][0]

    def _leer(self, consulta: str, valores: list | tuple = ()) -> list[dict]:
        return [{**json.loads(cuerpo), "id": id_} for id_, cuerpo in self._ejecutar(consulta, valores)]

    def _ejecutar(self, consulta: str, valores: list | tuple = ()) -> list[tuple]:
        with closing(self._dialecto.conectar()) as conexion, conexion:
            cursor = conexion.execute(self._dialecto.traducir(consulta), valores)
            return cursor.fetchall() if cursor.description else []
