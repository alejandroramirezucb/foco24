import json
import math
import sys
from collections import Counter, defaultdict
from itertools import pairwise
from pathlib import Path

from dominio.grilla import NORTE, OESTE
from dominio.rutas import RAIZ
from herramientas.limites import Punto, provincias

LATITUD_MEDIA = -17.0
ESCALA = 100
TOLERANCIA = 0.008
DESTINO = RAIZ / "panel" / "src" / "lib" / "santa_cruz.json"

Arista = tuple[Punto, Punto]


def aristas(anillos: list[list[Punto]]) -> tuple[list[Arista], list[Arista]]:
    cuentas = Counter(frozenset(par) for anillo in anillos for par in pairwise(anillo))
    exteriores = [tuple(arista) for arista, veces in cuentas.items() if veces == 1]
    interiores = [tuple(arista) for arista, veces in cuentas.items() if veces == 2]
    return exteriores, interiores


def encadenar(lista: list[Arista]) -> list[list[Punto]]:
    vecinos = defaultdict(list)
    for a, b in lista:
        vecinos[a].append(b)
        vecinos[b].append(a)
    usadas, cadenas = set(), []
    for a, b in lista:
        if frozenset((a, b)) in usadas:
            continue
        usadas.add(frozenset((a, b)))
        cadena = [a, b]
        for extremo in (0, -1):
            while len(vecinos[cadena[extremo]]) == 2:
                siguiente = next((p for p in vecinos[cadena[extremo]] if frozenset((cadena[extremo], p)) not in usadas), None)
                if siguiente is None:
                    break
                usadas.add(frozenset((cadena[extremo], siguiente)))
                cadena.insert(0, siguiente) if extremo == 0 else cadena.append(siguiente)
        cadenas.append(cadena)
    return cadenas


def simplificar(puntos: list[Punto], tolerancia: float) -> list[Punto]:
    if len(puntos) < 3:
        return puntos
    (x1, y1), (x2, y2) = puntos[0], puntos[-1]
    largo = math.hypot(x2 - x1, y2 - y1) or 1e-12
    distancias = [abs((y2 - y1) * x - (x2 - x1) * y + x2 * y1 - y2 * x1) / largo for x, y in puntos[1:-1]]
    mayor = max(range(len(distancias)), key=distancias.__getitem__) + 1
    if distancias[mayor - 1] <= tolerancia:
        return [puntos[0], puntos[-1]]
    return simplificar(puntos[:mayor + 1], tolerancia)[:-1] + simplificar(puntos[mayor:], tolerancia)


def proyectar(longitud: float, latitud: float) -> Punto:
    return (round((longitud - OESTE) * math.cos(math.radians(LATITUD_MEDIA)) * ESCALA, 1),
            round((NORTE - latitud) * ESCALA, 1))


def trazo(cadena: list[Punto], cerrada: bool) -> str:
    mitad = len(cadena) // 2
    puntos = simplificar(cadena[:mitad + 1], TOLERANCIA)[:-1] + simplificar(cadena[mitad:], TOLERANCIA)
    planos = [proyectar(*punto) for punto in puntos]
    return "M" + "L".join(f"{x:g},{y:g}" for x, y in planos) + ("Z" if cerrada else "")


def construir(geojson: Path) -> dict:
    exteriores, interiores = aristas(list(provincias(geojson).values()))
    contorno = [cadena for cadena in encadenar(exteriores) if len(cadena) > 10]
    planos = [proyectar(*punto) for cadena in contorno for punto in cadena]
    xs, ys = [x for x, _ in planos], [y for _, y in planos]
    return {
        "fuente": "geoBoundaries, BOL ADM2 2015 (GeoBolivia), dominio público",
        "proyeccion": {"oeste": OESTE, "norte": NORTE, "escala_x": round(math.cos(math.radians(LATITUD_MEDIA)) * ESCALA, 4),
                       "escala_y": ESCALA},
        "caja": [min(xs), min(ys), round(max(xs) - min(xs), 1), round(max(ys) - min(ys), 1)],
        "contorno": "".join(trazo(cadena[:-1] if cadena[0] == cadena[-1] else cadena, True) for cadena in contorno),
        "provincias": "".join(trazo(cadena, False) for cadena in encadenar(interiores)),
    }


if __name__ == "__main__":
    limites = construir(Path(sys.argv[1]))
    DESTINO.write_text(json.dumps(limites, ensure_ascii=False), encoding="utf-8")
    print(DESTINO, len(limites["contorno"]), len(limites["provincias"]), limites["caja"])
