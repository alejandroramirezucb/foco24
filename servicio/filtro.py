from dataclasses import dataclass

from servicio.dialectos import Dialecto


@dataclass(frozen=True)
class Filtro:
    zonas: tuple[str, ...] | None = None
    nivel: str | None = None
    zona: str | None = None

    def condicion(self, dialecto: Dialecto) -> tuple[str, list]:
        clausulas, valores = [], []
        if self.zonas is not None:
            clausulas.append(f"zona IN ({', '.join('?' * len(self.zonas))})" if self.zonas else "1 = 0")
            valores.extend(self.zonas)
        if self.nivel:
            clausulas.append(f"{dialecto.campo('nivel')} = ?")
            valores.append(self.nivel)
        if self.zona:
            clausulas.append("zona = ?")
            valores.append(self.zona)
        return (f"WHERE {' AND '.join(clausulas)}" if clausulas else ""), valores
