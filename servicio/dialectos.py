import sqlite3
from collections.abc import Callable
from dataclasses import dataclass

ESQUEMA_SQL = (
    "CREATE TABLE IF NOT EXISTS eventos (id {clave}, recibido_en TEXT NOT NULL, zona TEXT NOT NULL, cuerpo TEXT NOT NULL)",
    "CREATE INDEX IF NOT EXISTS eventos_por_zona ON eventos (zona, id)",
    "CREATE INDEX IF NOT EXISTS eventos_por_nivel ON eventos (({nivel}), id)",
    "CREATE TABLE IF NOT EXISTS memoria (nombre TEXT PRIMARY KEY, guardado_en TEXT NOT NULL, contenido TEXT NOT NULL)",
)

PREFIJOS_POSTGRES = ("postgres://", "postgresql://")


@dataclass(frozen=True)
class Dialecto:
    conectar: Callable
    clave: str
    marcador: str
    extraccion: str
    reconectables: tuple[type[Exception], ...]

    def esquema(self) -> list[str]:
        return [sentencia.format(clave=self.clave, nivel=self.campo("nivel")) for sentencia in ESQUEMA_SQL]

    def campo(self, nombre: str) -> str:
        return self.extraccion.format(nombre)

    def traducir(self, consulta: str) -> str:
        return consulta.replace("?", self.marcador)


def _abrir_sqlite(ruta: str) -> sqlite3.Connection:
    conexion = sqlite3.connect(ruta, timeout=10, check_same_thread=False)
    conexion.execute("PRAGMA journal_mode=WAL")
    conexion.execute("PRAGMA synchronous=NORMAL")
    return conexion


def sqlite(ruta: str) -> Dialecto:
    return Dialecto(lambda: _abrir_sqlite(ruta), "INTEGER PRIMARY KEY AUTOINCREMENT",
                    "?", "json_extract(cuerpo, '$.{}')", (sqlite3.OperationalError,))


def postgres(url: str) -> Dialecto:
    import psycopg
    return Dialecto(lambda: psycopg.connect(url), "BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY",
                    "%s", "(cuerpo::jsonb ->> '{}')", (psycopg.OperationalError, psycopg.InterfaceError))


def elegir_dialecto(destino: str) -> Dialecto:
    return postgres(destino) if destino.startswith(PREFIJOS_POSTGRES) else sqlite(destino)
