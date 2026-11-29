from datetime import date, datetime

from pydantic import BaseModel, Field


class Registro(BaseModel):
    zona: str = Field(min_length=1)
    fecha: date
    enviado_en: datetime | None = None
    datos: dict[str, float | None]
