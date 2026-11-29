import io
import json
import zipfile
from collections import Counter, defaultdict

import httpx
import pandas as pd

from dominio.grilla import celda, centro, dentro
from dominio.rutas import ZONAS

URL = "https://dataserver-coids.inpe.br/queimadas/queimadas/focos/csv/anual/AMS_sat_ref/focos_ams_ref_{}.zip"
ANIOS = range(2003, 2026)
MINIMO_ABSOLUTO = 150
MINIMO_CON_MAYORIA = 20


def leer_anio(anio: int) -> pd.DataFrame:
    respuesta = httpx.get(URL.format(anio), timeout=120)
    respuesta.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(respuesta.content)) as archivo, archivo.open(archivo.namelist()[0]) as csv:
        focos = pd.read_csv(csv, usecols=["lat", "lon", "pais", "estado", "municipio"])
    return focos[[dentro(lat, lon) for lat, lon in zip(focos["lat"], focos["lon"], strict=True)]]


def acumular(focos: pd.DataFrame, celdas: dict) -> None:
    for lat, lon, pais, estado, provincia in focos.itertuples(index=False):
        registro = celdas[celda(lat, lon)]
        registro["total"] += 1
        if str(pais).startswith("Bol") and estado == "Santa Cruz":
            registro["santa_cruz"] += 1
            registro["provincias"][provincia] += 1


def es_zona(registro: dict) -> bool:
    mayoria = registro["santa_cruz"] / registro["total"] >= 0.5
    return registro["santa_cruz"] >= MINIMO_ABSOLUTO or (registro["santa_cruz"] >= MINIMO_CON_MAYORIA and mayoria)


def zona(fila: int, columna: int, registro: dict) -> dict:
    latitud, longitud = centro(fila, columna)
    return {
        "id": f"Z{fila:02d}{columna:02d}",
        "fila": fila,
        "columna": columna,
        "latitud": latitud,
        "longitud": longitud,
        "provincia": registro["provincias"].most_common(1)[0][0],
        "focos_2003_2025": registro["santa_cruz"],
        "porcentaje_santa_cruz": round(100 * registro["santa_cruz"] / registro["total"]),
    }


def main() -> None:
    celdas = defaultdict(lambda: {"total": 0, "santa_cruz": 0, "provincias": Counter()})
    for anio in ANIOS:
        acumular(leer_anio(anio), celdas)
        print(f"{anio} procesado", flush=True)
    zonas = [zona(f, c, registro) for (f, c), registro in sorted(celdas.items()) if es_zona(registro)]
    ZONAS.write_text(json.dumps(zonas, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(zonas)} zonas guardadas en {ZONAS}")


if __name__ == "__main__":
    main()
