import sqlite3
from collections.abc import Callable
from dataclasses import dataclass

ESQUEMA_SQL = (
    "CREATE TABLE IF NOT EXISTS eventos (id {clave}, recibido_en TEXT NOT NULL, zona TEXT NOT NULL, cuerpo TEXT NOT NULL)",
    "CREATE INDEX IF NOT EXISTS eventos_por_zona ON eventos (zona, id)",
)

PREFIJOS_POSTGRES = ("postgres://", "postgresql://")


@dataclass(frozen=True)
class Dialecto:
    conectar: Callable
    clave: str
    marcador: str
    extraccion: str

    def esquema(self) -> list[str]:
        return [sentencia.format(clave=self.clave) for sentencia in ESQUEMA_SQL]

    def campo(self, nombre: str) -> str:
        return self.extraccion.format(nombre)

    def traducir(self, consulta: str) -> str:
        return consulta.replace("?", self.marcador)


def sqlite(ruta: str) -> Dialecto:
    return Dialecto(lambda: sqlite3.connect(ruta, timeout=10), "INTEGER PRIMARY KEY AUTOINCREMENT",
                    "?", "json_extract(cuerpo, '$.{}')")


def postgres(url: str) -> Dialecto:
    import psycopg
    return Dialecto(lambda: psycopg.connect(url), "BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY",
                    "%s", "(cuerpo::jsonb ->> '{}')")


def elegir_dialecto(destino: str) -> Dialecto:
    return postgres(destino) if destino.startswith(PREFIJOS_POSTGRES) else sqlite(destino)
