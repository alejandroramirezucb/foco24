import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
MODELOS = RAIZ / "modelos"
PANEL = RAIZ / "panel" / "dist"
ZONAS = DATOS / "zonas.json"
ENTORNO = RAIZ / ".env"
BASE_DE_DATOS = os.environ.get("FOCO24_BASE_DE_DATOS", str(DATOS / "foco24.db"))


def variable_de_entorno(nombre: str) -> str | None:
    if valor := os.environ.get(nombre):
        return valor
    lineas = ENTORNO.read_text(encoding="utf-8").splitlines() if ENTORNO.exists() else []
    return next((linea.split("=", 1)[1].strip() for linea in lineas if linea.startswith(f"{nombre}=")), None)
