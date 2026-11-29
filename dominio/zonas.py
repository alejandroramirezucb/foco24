import json
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Zona:
    id: str
    fila: int
    columna: int
    latitud: float
    longitud: float
    provincia: str


def cargar_zonas(ruta: Path) -> dict[str, Zona]:
    filas = json.loads(ruta.read_text(encoding="utf-8"))
    zonas = (
        Zona(f["id"], f["fila"], f["columna"], f["latitud"], f["longitud"], f["provincia"])
        for f in filas
    )
    return {zona.id: zona for zona in zonas}
