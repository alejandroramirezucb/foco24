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
    provincias: tuple[str, ...] = ()
    porcentajes: tuple[float, ...] = ()


def cargar_zonas(ruta: Path) -> dict[str, Zona]:
    filas = json.loads(ruta.read_text(encoding="utf-8"))
    zonas = (
        Zona(f["id"], f["fila"], f["columna"], f["latitud"], f["longitud"], f["provincia"],
             tuple(p["nombre"] for p in f.get("provincias", [{"nombre": f["provincia"]}])),
             tuple(p.get("porcentaje", 100.0) for p in f.get("provincias", [{}])))
        for f in filas
    )
    return {zona.id: zona for zona in zonas}
