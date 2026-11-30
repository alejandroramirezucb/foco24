import threading
import time
from collections.abc import Callable

PAUSA_S = 1.0


def refrescar(actualizar: Callable[[], None]) -> threading.Thread:
    def repetir() -> None:
        while True:
            actualizar()
            time.sleep(PAUSA_S)

    hilo = threading.Thread(target=repetir, name="refresco-de-fuentes", daemon=True)
    hilo.start()
    return hilo
