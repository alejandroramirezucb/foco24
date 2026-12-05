import json
import time
from contextlib import suppress

import httpx

INTENTOS = 3
ESPERA_BASE = 1.0
GUARDADO_S = 30.0
NADA_GUARDADO = 404


class SinConexion(Exception):
    pass


class Emisor:
    def __init__(self, servicio: str, cliente: httpx.Client | None = None):
        self._api = f"{servicio.rstrip('/')}/api"
        self._cliente = cliente or httpx.Client(timeout=3.0)

    def registro(self, registro: dict) -> dict | None:
        return self._enviar("/registros", registro)

    def fuente(self, estado: dict) -> None:
        with suppress(SinConexion):
            self._enviar("/fuentes", estado)

    def focos(self, cuerpo: dict) -> None:
        with suppress(SinConexion):
            self._enviar("/focos", cuerpo)

    def calibracion(self) -> dict | None:
        return self._una_vez("GET", "/generador")

    def calibrar(self, calibracion: dict) -> dict | None:
        return self._una_vez("PUT", "/generador", calibracion)

    def recuerdo(self, nombre: str) -> dict | None:
        respuesta = self._cliente.get(f"{self._api}/memoria/{nombre}", timeout=GUARDADO_S)
        if respuesta.status_code == NADA_GUARDADO:
            return None
        respuesta.raise_for_status()
        return respuesta.json()

    def recordar(self, nombre: str, contenido: dict) -> None:
        self._una_vez("PUT", f"/memoria/{nombre}", contenido, GUARDADO_S)

    def _una_vez(self, metodo: str, ruta: str, cuerpo: dict | None = None, espera_s: float | None = None) -> dict | None:
        try:
            opciones = {} if espera_s is None else {"timeout": espera_s}
            respuesta = self._cliente.request(metodo, self._api + ruta, json=cuerpo, **opciones)
            respuesta.raise_for_status()
            return respuesta.json()
        except httpx.HTTPError:
            return None

    def _enviar(self, ruta: str, cuerpo: dict) -> dict | None:
        for intento in range(1, INTENTOS + 1):
            try:
                respuesta = self._cliente.post(self._api + ruta, json=cuerpo)
                respuesta.raise_for_status()
                return respuesta.json()
            except httpx.HTTPStatusError as error:
                self._informar("rechazado", error.response.text)
                return None
            except httpx.HTTPError as error:
                self._informar("sin_conexion", f"intento {intento}: {error}")
                time.sleep(ESPERA_BASE * intento)
        raise SinConexion(self._api)

    @staticmethod
    def _informar(estado: str, detalle: str) -> None:
        print(json.dumps({"estado": estado, "detalle": detalle}, ensure_ascii=False), flush=True)
