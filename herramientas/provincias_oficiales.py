import json
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from matplotlib.path import Path as Poligono

from dominio.grilla import LADO, NORTE, OESTE
from dominio.rutas import ZONAS
from herramientas.limites import provincias

MUESTRAS_POR_LADO = 40


def puntos_de_celda(fila: int, columna: int) -> np.ndarray:
    pasos = (np.arange(MUESTRAS_POR_LADO) + 0.5) / MUESTRAS_POR_LADO * LADO
    longitudes, latitudes = np.meshgrid(OESTE + columna * LADO + pasos, NORTE - fila * LADO - pasos)
    return np.column_stack([longitudes.ravel(), latitudes.ravel()])


def provincia_mayoritaria(zona: dict, poligonos: dict[str, Poligono]) -> str:
    puntos = puntos_de_celda(zona["fila"], zona["columna"])
    superficies = {nombre: int(poligono.contains_points(puntos).sum()) for nombre, poligono in poligonos.items()}
    return max(superficies, key=superficies.get)


def main(geojson: Path) -> None:
    poligonos = {nombre: Poligono(anillo) for nombre, anillo in provincias(geojson).items()}
    zonas = json.loads(ZONAS.read_text(encoding="utf-8"))
    cambios = Counter()
    for zona in zonas:
        nueva = provincia_mayoritaria(zona, poligonos)
        if nueva != zona["provincia"]:
            cambios[(zona["provincia"], nueva)] += 1
        zona["provincia"] = nueva
    ZONAS.write_text(json.dumps(zonas, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for (antes, despues), cantidad in cambios.most_common():
        print(f"{cantidad:3d} {antes} -> {despues}")
    print(Counter(zona["provincia"] for zona in zonas).most_common())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
