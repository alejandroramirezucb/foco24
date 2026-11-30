import json
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path

from dominio.grilla import NORTE, OESTE
from dominio.rutas import RAIZ

PROVINCIAS = {"Andrés Ibáñez", "Angel Sandoval", "Chiquitos", "Cordillera", "Florida", "Germán Busch", "Guarayos",
              "Ichilo", "Velasco", "Manuel María Caballero", "Ñuflo De Chávez", "Obispo Santistéban", "Sara",
              "Vallegrande", "Warnes"}
LATITUD_MEDIA = -17.0
ESCALA = 100
TOLERANCIA = 0.008
DESTINO = RAIZ / "panel" / "src" / "lib" / "santa_cruz.json"

Punto = tuple[float, float]


def aristas_exteriores(provincias: list[dict]) -> list[tuple[Punto, Punto]]:
    cuentas = Counter()
    for provincia in provincias:
        for anillo in provincia["geometry"]["coordinates"]:
            puntos = [tuple(punto) for punto in anillo]
            cuentas.update(frozenset(par) for par in zip(puntos, puntos[1:]))
    return [tuple(arista) for arista, veces in cuentas.items() if veces == 1]


def encadenar(aristas: list[tuple[Punto, Punto]]) -> list[list[Punto]]:
    vecinos = defaultdict(list)
    for a, b in aristas:
        vecinos[a].append(b)
        vecinos[b].append(a)
    anillos, usados = [], set()
    for inicio in vecinos:
        if inicio in usados:
            continue
        anillo, actual = [inicio], inicio
        usados.add(inicio)
        while siguiente := next((punto for punto in vecinos[actual] if punto not in usados), None):
            anillo.append(siguiente)
            usados.add(siguiente)
            actual = siguiente
        anillos.append(anillo)
    return anillos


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


def trazo(anillo: list[Punto]) -> str:
    mitad = len(anillo) // 2
    puntos = simplificar(anillo[:mitad + 1], TOLERANCIA)[:-1] + simplificar(anillo[mitad:] + anillo[:1], TOLERANCIA)
    planos = [proyectar(*punto) for punto in puntos[:-1]]
    return "M" + "L".join(f"{x:g},{y:g}" for x, y in planos) + "Z"


def construir(geojson: Path) -> dict:
    datos = json.loads(geojson.read_text(encoding="utf-8"))
    provincias = [rasgo for rasgo in datos["features"] if rasgo["properties"]["shapeName"] in PROVINCIAS]
    anillos = sorted(encadenar(aristas_exteriores(provincias)), key=len, reverse=True)
    planos = [proyectar(*punto) for anillo in anillos for punto in anillo]
    xs, ys = [x for x, _ in planos], [y for _, y in planos]
    return {
        "fuente": "geoBoundaries, BOL ADM2 2015 (GeoBolivia), dominio público",
        "proyeccion": {"oeste": OESTE, "norte": NORTE, "escala_x": round(math.cos(math.radians(LATITUD_MEDIA)) * ESCALA, 4),
                       "escala_y": ESCALA},
        "caja": [min(xs), min(ys), round(max(xs) - min(xs), 1), round(max(ys) - min(ys), 1)],
        "contorno": "".join(trazo(anillo) for anillo in anillos if len(anillo) > 10),
    }


if __name__ == "__main__":
    contorno = construir(Path(sys.argv[1]))
    DESTINO.write_text(json.dumps(contorno, ensure_ascii=False), encoding="utf-8")
    print(DESTINO, len(contorno["contorno"]), contorno["caja"])
