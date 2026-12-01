"""Esquemas de produccion. RF-04.1 Registrar y administrar producción."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.common import Dinero


class ProduccionCreate(BaseModel):
    """Datos para registrar el registro de producción."""

    fecha_inicio: date
    fecha_fin: date | None = None
    cantidad_realizada: int = Field(ge=0)
    cantidad_rechazada: int = Field(default=0, ge=0)
    estado: str | None = Field(default=None, max_length=30)
    pago_calculado: Dinero | None = None
    id_lote: int
    id_operario: int
    id_operacion: int

    @model_validator(mode="after")
    def validar_fechas(self) -> "ProduccionCreate":
        if self.fecha_inicio is not None and self.fecha_fin is not None and self.fecha_fin < self.fecha_inicio:
            raise ValueError("La fecha de fin no puede ser anterior a la de inicio.")
        return self


class ProduccionUpdate(BaseModel):
    """Actualización parcial: solo se modifican los campos enviados."""

    fecha_inicio: date | None = None
    fecha_fin: date | None = None
    cantidad_realizada: int | None = Field(default=None, ge=0)
    cantidad_rechazada: int | None = Field(default=None, ge=0)
    estado: str | None = Field(default=None, max_length=30)
    pago_calculado: Dinero | None = None
    id_lote: int | None = None
    id_operario: int | None = None
    id_operacion: int | None = None


class ProduccionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fecha_inicio: date | None
    fecha_fin: date | None
    cantidad_realizada: int | None
    cantidad_rechazada: int | None
    estado: str | None
    pago_calculado: Dinero | None
    id_lote: int | None
    id_operario: int | None
    id_operacion: int | None
