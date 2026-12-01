"""Esquemas de asistencia (E-01)."""

from datetime import date, time

from pydantic import BaseModel, ConfigDict

from app.domain.enums.movimiento_jornada import MovimientoJornada


class MovimientoRequest(BaseModel):
    """RF-01.1: el empleado indica qué movimiento registra. Fecha y hora las pone el sistema."""

    movimiento: MovimientoJornada


class TiempoUpdate(BaseModel):
    """RF-01.3: corrección de un registro por parte de la administración."""

    hora_entrada: time | None = None
    inicio_descanso: time | None = None
    fin_descanso: time | None = None
    hora_salida: time | None = None
    estado: str | None = None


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
