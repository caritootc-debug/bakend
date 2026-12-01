"""Esquemas de tareas (E-03): RF-03.1, RF-03.2 y RF-03.3."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.domain.enums.estado_tarea import EstadoTarea


class TareaCreate(BaseModel):
    """RF-03.1: datos para registrar una tarea. Si no se envía `fecha_asignacion`, es hoy."""

    model_config = ConfigDict(use_enum_values=True)

    id_operario: int
    titulo: str = Field(min_length=1, max_length=100)
    descripcion: str | None = None
    estado: EstadoTarea = EstadoTarea.PENDIENTE
    fecha_asignacion: date | None = None
    fecha_limite: date | None = None
    id_operacion: int | None = None
    id_lote: int | None = None
    cantidad_planificada: int | None = Field(default=None, ge=0)
    fecha_inicio: date | None = None
    fecha_finalizacion: date | None = None
    id_produccion: int | None = None

    @model_validator(mode="after")
    def validar_fechas(self) -> "TareaCreate":
        if (
            self.fecha_asignacion is not None
            and self.fecha_limite is not None
            and self.fecha_limite < self.fecha_asignacion
        ):
            raise ValueError("La fecha límite no puede ser anterior a la fecha de asignación.")
        return self


class TareaUpdate(BaseModel):
    """RF-03.1: edición parcial. Solo se modifican los campos enviados."""

    model_config = ConfigDict(use_enum_values=True)

    id_operario: int | None = None
    titulo: str | None = Field(default=None, min_length=1, max_length=100)
    descripcion: str | None = None
    estado: EstadoTarea | None = None
    fecha_asignacion: date | None = None
    fecha_limite: date | None = None
    id_operacion: int | None = None
    id_lote: int | None = None
    cantidad_planificada: int | None = Field(default=None, ge=0)
    fecha_inicio: date | None = None
    fecha_finalizacion: date | None = None
    id_produccion: int | None = None


class TareaEstadoUpdate(BaseModel):
    """RF-03.3: nuevo estado de la tarea (Pendiente, En Proceso, En Espera, Finalizada)."""

    model_config = ConfigDict(use_enum_values=True)

    estado: EstadoTarea


class TareaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    id_operario: int | None
    titulo: str | None
    descripcion: str | None
    estado: str | None
    fecha_asignacion: date | None
    fecha_limite: date | None
    id_operacion: int | None
    id_lote: int | None
    cantidad_planificada: int | None
    fecha_inicio: date | None
    fecha_finalizacion: date | None
    id_produccion: int | None
