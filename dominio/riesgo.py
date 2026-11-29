from dataclasses import dataclass


@dataclass(frozen=True)
class Umbrales:
    medio: float
    alto: float

    def nivel(self, probabilidad: float) -> str:
        if probabilidad >= self.alto:
            return "alto"
        if probabilidad >= self.medio:
            return "medio"
        return "bajo"
