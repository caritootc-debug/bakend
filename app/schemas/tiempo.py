"""Esquemas de asistencia (E-01)."""

from datetime import date, time
from typing import Literal

from pydantic import BaseModel, ConfigDict, computed_field

from app.domain.enums.movimiento_jornada import MovimientoJornada
from app.domain.rules.jornada import horas_trabajadas

EstadoJornadaLiteral = Literal["En jornada", "En descanso", "Finalizada"]


class MovimientoRequest(BaseModel):
    """RF-01.1: el empleado indica qué movimiento registra. Fecha y hora las pone el sistema."""

    movimiento: MovimientoJornada


class TiempoCreate(BaseModel):
    """RF-01.3: la administración registra a mano una jornada (p. ej. si el operario olvidó marcar)."""

    id_operario: int
    fecha: date
    hora_entrada: time
    inicio_descanso: time | None = None
    fin_descanso: time | None = None
    hora_salida: time | None = None


class TiempoUpdate(BaseModel):
    """RF-01.3: corrección de un registro por parte de la administración."""

    hora_entrada: time | None = None
    inicio_descanso: time | None = None
    fin_descanso: time | None = None
    hora_salida: time | None = None
    # `estado` se recalcula a partir de los movimientos; se acepta por compatibilidad y se ignora.
    estado: EstadoJornadaLiteral | None = None


class TiempoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    id_operario: int | None
    empleado: str | None
    fecha: date | None
    hora_entrada: time | None
    inicio_descanso: time | None
    fin_descanso: time | None
    hora_salida: time | None
    estado: str | None

    @computed_field  # type: ignore[prop-decorator]
    @property
    def horas_trabajadas(self) -> float | None:
        """Horas efectivas (salida - entrada - descanso); None mientras la jornada siga abierta."""

        return horas_trabajadas(
            {
                "hora_entrada": self.hora_entrada,
                "inicio_descanso": self.inicio_descanso,
                "fin_descanso": self.fin_descanso,
                "hora_salida": self.hora_salida,
            }
        )


class JornadaHoyResponse(BaseModel):
    """Estado de la jornada de hoy y qué movimientos puede registrar ahora el operario."""

    fecha: date
    registro: TiempoResponse | None
    movimientos_disponibles: list[str]


class ResumenAsistenciaResponse(BaseModel):
    id_operario: int
    desde: date | None
    hasta: date | None
    jornadas: int
    jornadas_completas: int
    horas_trabajadas: float
