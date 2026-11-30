import asyncio
from collections.abc import AsyncIterator
from contextlib import suppress

CAPACIDAD = 100


class Difusor:
    def __init__(self):
        self._colas: dict[asyncio.Queue, asyncio.AbstractEventLoop] = {}

    def publicar(self, evento: dict) -> None:
        for cola, bucle in list(self._colas.items()):
            with suppress(RuntimeError):
                bucle.call_soon_threadsafe(self._entregar, cola, evento)

    async def escuchar(self, espera: float) -> AsyncIterator[dict | None]:
        cola: asyncio.Queue = asyncio.Queue(maxsize=CAPACIDAD)
        self._colas[cola] = asyncio.get_running_loop()
        try:
            while True:
                try:
                    yield await asyncio.wait_for(cola.get(), timeout=espera)
                except TimeoutError:
                    yield None
        finally:
            self._colas.pop(cola, None)

    @staticmethod
    def _entregar(cola: asyncio.Queue, evento: dict) -> None:
        if cola.full():
            cola.get_nowait()
        cola.put_nowait(evento)
