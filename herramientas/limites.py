import json
from pathlib import Path

PROVINCIAS = {
    "Andrés Ibáñez": "Andrés Ibáñez",
    "Angel Sandoval": "Ángel Sandoval",
    "Chiquitos": "Chiquitos",
    "Cordillera": "Cordillera",
    "Florida": "Florida",
    "Germán Busch": "Germán Busch",
    "Guarayos": "Guarayos",
    "Ichilo": "Ichilo",
    "Velasco": "José Miguel de Velasco",
    "Manuel María Caballero": "Manuel María Caballero",
    "Ñuflo De Chávez": "Ñuflo de Chávez",
    "Obispo Santistéban": "Obispo Santistevan",
    "Sara": "Sara",
    "Vallegrande": "Vallegrande",
    "Warnes": "Warnes",
}

Punto = tuple[float, float]


def provincias(geojson: Path) -> dict[str, list[Punto]]:
    datos = json.loads(geojson.read_text(encoding="utf-8"))
    return {PROVINCIAS[rasgo["properties"]["shapeName"]]: [tuple(punto) for punto in rasgo["geometry"]["coordinates"][0]]
            for rasgo in datos["features"] if rasgo["properties"]["shapeName"] in PROVINCIAS}
