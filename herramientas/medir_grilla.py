import json
import sys
from datetime import date
from math import cos, floor, radians
from pathlib import Path

from dominio.grilla import NORTE, OESTE, SUR, celda, dentro
from proveedor.firms import leer_csv

RAIZ = Path(__file__).resolve().parents[1]
INICIO, FIN = date(2021, 1, 1), date(2025, 12, 31)
LADOS = [0.25, 0.5, 1.0]
KM_POR_GRADO = 111.32
COSENO_LATITUD = cos(radians((NORTE + SUR) / 2))


def celda_de_lado(latitud: float, longitud: float, lado: float) -> tuple[int, int]:
    return floor((NORTE - latitud) / lado), floor((longitud - OESTE) / lado)


def focos_en_zonas(zonas: set) -> list:
    textos = [archivo.read_text(encoding="utf-8") for archivo in sorted((RAIZ / "datos" / "crudos" / "firms").glob("*.csv"))]
    return [foco for texto in textos for foco in leer_csv(texto)
            if INICIO <= foco.dia <= FIN and dentro(foco.latitud, foco.longitud)
            and celda(foco.latitud, foco.longitud) in zonas]


def celdas_de_lado(zonas: set, lado: float) -> set:
    paso = 0.5 / lado
    if paso >= 1:
        n = int(paso)
        return {(f * n + i, c * n + j) for f, c in zonas for i in range(n) for j in range(n)}
    n = int(1 / paso)
    return {(f // n, c // n) for f, c in zonas}


def medir(zonas: set, focos: list, lado: float, dias: int) -> dict:
    celdas = celdas_de_lado(zonas, lado)
    con_foco = {(foco.dia, celda_de_lado(foco.latitud, foco.longitud, lado)) for foco in focos}
    lado_km = lado * KM_POR_GRADO
    return {"celdas": len(celdas), "lado_km": lado_km, "superficie_km2": lado_km * lado_km * COSENO_LATITUD,
            "tasa_positivos_pct": 100 * len(con_foco) / (len(celdas) * dias),
            "zona_dias_con_foco_por_dia": len(con_foco) / dias}


def main() -> None:
    zonas_json = json.loads((RAIZ / "datos" / "zonas.json").read_text(encoding="utf-8"))
    zonas = {(z["fila"], z["columna"]) for z in zonas_json}
    entrenamiento = {(z["fila"], z["columna"]) for z in sorted(zonas_json, key=lambda z: z["id"])[::3]}
    dias = (FIN - INICIO).days + 1
    focos = focos_en_zonas(zonas)
    focos_ent = [f for f in focos if celda(f.latitud, f.longitud) in entrenamiento]
    salida = {str(lado): medir(zonas, focos, lado, dias) for lado in LADOS}
    salida["entrenamiento_0.5"] = medir(entrenamiento, focos_ent, 0.5, dias)
    texto = json.dumps(salida, indent=1)
    print(texto)
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(texto, encoding="utf-8")


if __name__ == "__main__":
    main()
