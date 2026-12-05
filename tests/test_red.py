from datetime import date

import httpx
import pytest

from dominio import rutas
from proveedor import emisor as modulo_emisor
from proveedor.emisor import Emisor, SinConexion
from proveedor.inpe import BASE, DIARIO, Inpe
from tests.test_proveedor import CSV_DIARIO, CSV_INPE


class ServidorFalso:
    def __init__(self, rutas_texto: dict[str, str]):
        self.rutas = rutas_texto
        self.pedidos: list[str] = []

    def __call__(self, pedido: httpx.Request) -> httpx.Response:
        url = str(pedido.url)
        self.pedidos.append(url)
        return httpx.Response(200, text=self.rutas[url]) if url in self.rutas else httpx.Response(404)


def inpe_con(servidor: ServidorFalso) -> Inpe:
    return Inpe(httpx.Client(transport=httpx.MockTransport(servidor)))


def test_inpe_lee_los_archivos_recientes_y_no_descarga_dos_veces_el_mismo():
    archivos = ["focos_10min_20261127_1740.csv", "focos_10min_20261127_1750.csv"]
    indice = "".join(f'<a href="{nombre}">' for nombre in archivos)
    servidor = ServidorFalso({BASE: indice} | {BASE + nombre: CSV_INPE for nombre in archivos})
    inpe = inpe_con(servidor)
    assert len(inpe.focos_24_horas()) == 4
    assert len(inpe.focos_24_horas()) == 4
    assert servidor.pedidos.count(BASE + archivos[0]) == 1


def test_inpe_diario_pide_solo_los_dias_publicados_y_filtra_el_satelite():
    servidor = ServidorFalso({DIARIO: '<a href="focos_diario_20261125.csv">',
                              f"{DIARIO}focos_diario_20261125.csv": CSV_DIARIO})
    focos = inpe_con(servidor).focos_diarios([date(2026, 11, 24), date(2026, 11, 25)])
    assert len(focos) == 2
    assert all(foco.satelite == "AQUA_M-T" for foco in focos)
    assert not any("20261124" in url for url in servidor.pedidos)


def test_inpe_avisa_si_el_indice_no_responde():
    with pytest.raises(httpx.HTTPStatusError):
        inpe_con(ServidorFalso({})).focos_24_horas()


class ServidorQueCorta(ServidorFalso):
    def __init__(self, rutas_texto: dict[str, str], cortes: dict[str, int]):
        super().__init__(rutas_texto)
        self.cortes = cortes

    def __call__(self, pedido: httpx.Request) -> httpx.Response:
        url = str(pedido.url)
        if self.cortes.get(url, 0):
            self.cortes[url] -= 1
            self.pedidos.append(url)
            raise httpx.RemoteProtocolError("Server disconnected without sending a response.")
        return super().__call__(pedido)


def test_inpe_guarda_lo_que_bajo_aunque_un_archivo_falle_y_luego_pide_solo_el_que_falto():
    archivos = [f"focos_10min_20261127_17{minuto}0.csv" for minuto in range(6)]
    indice = "".join(f'<a href="{nombre}">' for nombre in archivos)
    servidor = ServidorQueCorta({BASE: indice} | {BASE + nombre: CSV_INPE for nombre in archivos},
                                {BASE + archivos[3]: 1})
    inpe = inpe_con(servidor)
    with pytest.raises(httpx.RemoteProtocolError):
        inpe.focos_24_horas()
    assert len(inpe.focos_24_horas()) == 12
    assert servidor.pedidos.count(BASE + archivos[0]) == 1
    assert servidor.pedidos.count(BASE + archivos[3]) == 2


def test_inpe_diario_guarda_los_dias_que_bajo_aunque_otro_falle():
    dias = [date(2026, 11, 24), date(2026, 11, 25)]
    urls = [f"{DIARIO}focos_diario_{dia:%Y%m%d}.csv" for dia in dias]
    indice = "".join(f'<a href="focos_diario_{dia:%Y%m%d}.csv">' for dia in dias)
    servidor = ServidorQueCorta({DIARIO: indice} | {url: CSV_DIARIO for url in urls}, {urls[1]: 1})
    inpe = inpe_con(servidor)
    with pytest.raises(httpx.RemoteProtocolError):
        inpe.focos_diarios(dias)
    assert len(inpe.focos_diarios(dias)) == 4
    assert servidor.pedidos.count(urls[0]) == 1


def emisor_con(responder) -> Emisor:
    return Emisor("http://servicio/", httpx.Client(transport=httpx.MockTransport(responder)))


def test_emisor_devuelve_la_respuesta_del_servicio():
    emisor = emisor_con(lambda pedido: httpx.Response(201, json={"id": 1, "url": str(pedido.url)}))
    assert emisor.registro({"zona": "Z0105"}) == {"id": 1, "url": "http://servicio/api/registros"}


def test_emisor_no_reintenta_un_registro_rechazado(capsys):
    pedidos = []
    emisor = emisor_con(lambda pedido: pedidos.append(pedido) or httpx.Response(422, text="inválido"))
    assert emisor.registro({"zona": "Z0105"}) is None
    assert len(pedidos) == 1
    assert "rechazado" in capsys.readouterr().out


def test_emisor_reintenta_sin_conexion_y_al_final_avisa(monkeypatch):
    monkeypatch.setattr(modulo_emisor.time, "sleep", lambda _: None)
    pedidos = []

    def caido(pedido):
        pedidos.append(pedido)
        raise httpx.ConnectError("rechazada", request=pedido)

    emisor = emisor_con(caido)
    with pytest.raises(SinConexion):
        emisor.registro({"zona": "Z0105"})
    assert len(pedidos) == modulo_emisor.INTENTOS
    emisor.fuente({"nombre": "inpe"})
    assert emisor.calibracion() is None


def test_variable_de_entorno_prefiere_el_entorno_y_si_no_lee_el_archivo(monkeypatch, tmp_path):
    archivo = tmp_path / ".env"
    archivo.write_text("CLAVE=desde_archivo\nOTRA=x\n", encoding="utf-8")
    monkeypatch.setattr(rutas, "ENTORNO", archivo)
    monkeypatch.delenv("CLAVE", raising=False)
    assert rutas.variable_de_entorno("CLAVE") == "desde_archivo"
    monkeypatch.setenv("CLAVE", "desde_entorno")
    assert rutas.variable_de_entorno("CLAVE") == "desde_entorno"
    assert rutas.variable_de_entorno("NO_EXISTE") is None
    monkeypatch.setattr(rutas, "ENTORNO", tmp_path / "falta.env")
    assert rutas.variable_de_entorno("OTRA") is None
