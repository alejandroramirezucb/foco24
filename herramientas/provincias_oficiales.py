import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from matplotlib.path import Path as Poligono

from dominio.grilla import LADO, NORTE, OESTE
from dominio.rutas import ZONAS
from herramientas.limites import provincias

MUESTRAS_POR_LADO = 100
MINIMO_PORCENTAJE = 5.0


def puntos_de_celda(fila: int, columna: int) -> np.ndarray:
    pasos = (np.arange(MUESTRAS_POR_LADO) + 0.5) / MUESTRAS_POR_LADO * LADO
    longitudes, latitudes = np.meshgrid(OESTE + columna * LADO + pasos, NORTE - fila * LADO - pasos)
    return np.column_stack([longitudes.ravel(), latitudes.ravel()])


def provincias_de_celda(zona: dict, poligonos: dict[str, Poligono]) -> list[dict]:
    puntos = puntos_de_celda(zona["fila"], zona["columna"])
    porcentajes = {nombre: round(float(poligono.contains_points(puntos).mean()) * 100, 2)
                   for nombre, poligono in poligonos.items()}
    principal = max(porcentajes, key=porcentajes.get)
    elegidas = [(nombre, valor) for nombre, valor in porcentajes.items()
                if valor >= MINIMO_PORCENTAJE or nombre == principal]
    return [{"nombre": nombre, "porcentaje": valor} for nombre, valor in sorted(elegidas, key=lambda par: -par[1])]


def main(geojson: Path) -> None:
    poligonos = {nombre: Poligono(anillo) for nombre, anillo in provincias(geojson).items()}
    zonas = json.loads(ZONAS.read_text(encoding="utf-8"))
    for zona in zonas:
        zona["provincias"] = provincias_de_celda(zona, poligonos)
        zona["provincia"] = zona["provincias"][0]["nombre"]
    ZONAS.write_text(json.dumps(zonas, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print("principal:", Counter(zona["provincia"] for zona in zonas).most_common())
    print("cubiertas:", Counter(p["nombre"] for zona in zonas for p in zona["provincias"]).most_common())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
