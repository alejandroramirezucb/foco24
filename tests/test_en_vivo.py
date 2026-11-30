import re
from datetime import UTC, datetime, timedelta
from itertools import pairwise

import httpx
import pytest

from dominio.rutas import ZONAS, variable_de_entorno
from dominio.zonas import cargar_zonas
from proveedor.calendario import BOLIVIA
from proveedor.firms import MODIS_EN_VIVO, Firms
from proveedor.historia import conteos_por_dia, ultimo_dia
from proveedor.inpe import BASE, PATRON, Inpe
from proveedor.open_meteo import OpenMeteo
from proveedor.variables import DIAS_DE_HISTORIA

pytestmark = pytest.mark.en_vivo
FECHA = re.compile(r"_(\d{8}_\d{4})\.csv")


def test_inpe_publica_un_archivo_cada_10_minutos():
    archivos = sorted(set(PATRON.findall(httpx.get(BASE, timeout=30).text)))[-6:]
    momentos = [datetime.strptime(FECHA.search(a).group(1), "%Y%m%d_%H%M") for a in archivos]
    assert {b - a for a, b in pairwise(momentos)} == {timedelta(minutes=10)}
    assert datetime.now(UTC).replace(tzinfo=None) - momentos[-1] < timedelta(hours=1)


def test_open_meteo_entrega_las_seis_variables_del_pronostico():
    zona = next(iter(cargar_zonas(ZONAS).values()))
    clima = OpenMeteo(httpx.Client(timeout=30)).pronostico([zona])[zona.id]
    assert len(clima.fechas) == 62
    assert all(serie[-1] is not None for serie in clima.series.values())


def test_inpe_guarda_el_ultimo_mes_de_focos_diarios():
    hoy = datetime.now(BOLIVIA).date()
    dias = [hoy - timedelta(days=atras) for atras in range(DIAS_DE_HISTORIA - 1, 0, -1)]
    focos = Inpe(httpx.Client(timeout=60)).focos_diarios(dias)
    conteos = conteos_por_dia(set(focos), ultimo_dia(set(focos), hoy))
    assert len(conteos) == DIAS_DE_HISTORIA
    assert {foco.dia for foco in focos} >= set(dias)


def test_firms_entrega_focos_viirs_del_ultimo_mes():
    clave = variable_de_entorno("FIRMS_MAP_KEY")
    if not clave:
        pytest.skip("Falta FIRMS_MAP_KEY")
    hoy = datetime.now(BOLIVIA).date()
    focos = Firms(httpx.Client(timeout=120), clave).focos(hoy - timedelta(days=DIAS_DE_HISTORIA), hoy)
    assert len({foco.dia for foco in focos}) >= DIAS_DE_HISTORIA - 2


def test_firms_entrega_focos_modis_de_terra_y_aqua():
    clave = variable_de_entorno("FIRMS_MAP_KEY")
    if not clave:
        pytest.skip("Falta FIRMS_MAP_KEY")
    hoy = datetime.now(BOLIVIA).date()
    focos = Firms(httpx.Client(timeout=120), clave).focos(hoy - timedelta(days=1), hoy, MODIS_EN_VIVO)
    assert {foco.satelite for foco in focos} <= {"Terra", "Aqua"} and any(foco.noche for foco in focos)
