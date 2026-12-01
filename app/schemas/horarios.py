"""Esquemas de horarios (RF-07.1)."""

from datetime import time
from typing import Literal

from pydantic import BaseModel, ConfigDict, model_validator

DiaSemana = Literal[
    "Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"
]


class HorarioCreate(BaseModel):
    """Turno de un operario para un día de la semana. Si `es_libre`, no lleva horas."""

    id_operario: int
    dia: DiaSemana
    es_libre: bool = False
    hora_inicio: time | None = None
    hora_fin: time | None = None

    @model_validator(mode="after")
    def validar_horas(self) -> "HorarioCreate":
        if not self.es_libre:
            if self.hora_inicio is None or self.hora_fin is None:
                raise ValueError("Un turno debe tener hora de inicio y de finalización.")
            if self.hora_fin <= self.hora_inicio:
                raise ValueError("La hora de finalización debe ser posterior a la de inicio.")
        return self


class HorarioUpdate(BaseModel):
    dia: DiaSemana | None = None
    es_libre: bool | None = None
    hora_inicio: time | None = None
    hora_fin: time | None = None


class HorarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    id_operario: int | None
    dia: str | None
    es_libre: bool | None
    hora_inicio: time | None
    hora_fin: time | None
