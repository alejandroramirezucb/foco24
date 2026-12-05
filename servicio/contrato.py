from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel, Field

from dominio.calibracion import FUENTES_DE_DATOS


class Registro(BaseModel):
    zona: str = Field(min_length=1)
    fecha: date
    enviado_en: datetime | None = None
    datos: dict[str, float | None]
    origen: Literal[FUENTES_DE_DATOS] = "real"
