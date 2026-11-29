import asyncio
from collections.abc import AsyncIterator

CAPACIDAD = 100


class Difusor:
    def __init__(self):
        self._colas: set[asyncio.Queue] = set()

    def publicar(self, evento: dict) -> None:
        for cola in list(self._colas):
            if cola.full():
                cola.get_nowait()
            cola.put_nowait(evento)

    async def escuchar(self, espera: float) -> AsyncIterator[dict | None]:
        cola: asyncio.Queue = asyncio.Queue(maxsize=CAPACIDAD)
        self._colas.add(cola)
        try:
            while True:
                try:
                    yield await asyncio.wait_for(cola.get(), timeout=espera)
                except TimeoutError:
                    yield None
        finally:
            self._colas.discard(cola)
