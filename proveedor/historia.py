from datetime import date, timedelta

from dominio.grilla import Conteo
from proveedor.firms import FocoFirms
from proveedor.inpe import Foco
from proveedor.variables import DIAS_DE_HISTORIA, Viirs


def ultimo_dia(focos: set[Foco], hoy: date) -> date:
    return max((foco.dia for foco in focos), default=hoy)


def conteos_por_dia(focos: set[Foco] | list[FocoFirms], ultimo: date) -> list[Conteo]:
    por_dia: dict[date, list[tuple[float, float]]] = {}
    for foco in focos:
        por_dia.setdefault(foco.dia, []).append((foco.latitud, foco.longitud))
    dias = [ultimo - timedelta(days=atras) for atras in range(DIAS_DE_HISTORIA - 1, -1, -1)]
    return [Conteo(por_dia.get(dia, [])) for dia in dias]


def viirs_por_dia(focos: list[FocoFirms], ultimo: date) -> Viirs:
    del_ultimo = [foco for foco in focos if foco.dia == ultimo]
    intensidad = Conteo([(foco.latitud, foco.longitud) for foco in del_ultimo], [foco.frp for foco in del_ultimo])
    return Viirs(conteos_por_dia(focos, ultimo), intensidad)


def terra_de_noche(focos: list[FocoFirms], ultimo: date) -> Conteo:
    return Conteo([(foco.latitud, foco.longitud) for foco in focos
                   if foco.dia == ultimo and foco.satelite == "Terra" and foco.noche])
