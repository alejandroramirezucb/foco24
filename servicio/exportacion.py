import csv
import io

from dominio.esquema import NOMBRES

COLUMNAS = ("id", "recibido_en", "fecha", "zona", "provincia", "probabilidad", "nivel", "latencia_ms", "version", "origen")


def a_csv(eventos: list[dict]) -> str:
    salida = io.StringIO()
    escritor = csv.writer(salida, lineterminator="\n")
    escritor.writerow([*COLUMNAS, *NOMBRES, "alertas"])
    for evento in eventos:
        alertas = "; ".join(alerta["tipo"] for alerta in evento["alertas"])
        escritor.writerow([*(evento.get(c) for c in COLUMNAS), *(evento["datos"].get(n) for n in NOMBRES), alertas])
    return salida.getvalue()
