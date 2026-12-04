import os
from dataclasses import asdict

import pytest
from fastapi.testclient import TestClient

from dominio.rutas import MODELOS, ZONAS
from dominio.zonas import cargar_zonas
from modelo import repositorio
from modelo.predictor import Predictor
from servicio.almacen import Almacen
from servicio.app import crear_app
from servicio.difusor import Difusor
from servicio.procesador import Procesador
from servicio.vigia import Vigia


@pytest.fixture(scope="session")
def modelo():
    return repositorio.cargar(MODELOS)


@pytest.fixture(scope="session")
def zonas():
    return cargar_zonas(ZONAS)


@pytest.fixture
def datos_validos():
    return {
        "temperatura_max": 36.0, "humedad_min": 18.0, "precipitacion": 0.0,
        "viento_max": 25.0, "deficit_vapor": 4.2, "humedad_suelo": 0.12,
        "dias_sin_lluvia": 30.0, "lluvia_7d": 0.0, "focos_hoy": 4.0,
        "focos_vecinos": 40.0, "focos_ayer": 3.0, "focos_7d": 18.0, "vecinos_7d": 160.0,
        "dias_sin_foco": 0.0, "viirs_hoy": 25.0, "viirs_frp": 180.5, "dias_sin_viirs": 0.0,
        "terra_noche": 2.0,
        "mes": 8.0, "latitud": -16.25, "longitud": -61.75,
    }


@pytest.fixture
def destino(tmp_path):
    url = os.environ.get("FOCO24_PRUEBA_POSTGRES")
    if not url:
        return tmp_path / "prueba.db"
    import psycopg
    with psycopg.connect(url) as conexion:
        conexion.execute("DROP TABLE IF EXISTS eventos")
        conexion.execute("DROP TABLE IF EXISTS memoria")
    return url


@pytest.fixture
def procesador(modelo, zonas, destino):
    return Procesador(Predictor(modelo), Vigia(modelo.referencia), Almacen(destino),
                      Difusor(), zonas, modelo.version, modelo.umbrales)


@pytest.fixture
def cliente(modelo, zonas, destino):
    almacen = Almacen(destino)
    difusor = Difusor()
    procesador = Procesador(Predictor(modelo), Vigia(modelo.referencia), almacen, difusor, zonas, modelo.version, modelo.umbrales)
    app = crear_app(procesador, almacen, difusor, [asdict(z) for z in zonas.values()], modelo.ficha)
    return TestClient(app)
