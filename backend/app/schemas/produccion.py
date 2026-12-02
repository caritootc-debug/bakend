"""Esquemas de produccion. RF-04.1 Registrar y administrar producción; RF-04.2 producción propia."""

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator

from app.schemas.common import Dinero

EstadoProduccionLiteral = Literal["En proceso", "Finalizada", "Pagada"]


def _validar(fecha_inicio, fecha_fin, realizada, rechazada) -> None:
    if fecha_inicio is not None and fecha_fin is not None and fecha_fin < fecha_inicio:
        raise ValueError("La fecha de fin no puede ser anterior a la de inicio.")
    if realizada is not None and rechazada is not None and rechazada > realizada:
        raise ValueError("La cantidad rechazada no puede ser mayor que la cantidad realizada.")


class ProduccionCreate(BaseModel):
    """
    Datos para registrar producción (administración). Si no se envía `pago_calculado`,
    el sistema lo calcula: (realizadas - rechazadas) x precio de la operación.
    """

    fecha_inicio: date
    fecha_fin: date | None = None
    cantidad_realizada: int = Field(ge=0)
    cantidad_rechazada: int = Field(default=0, ge=0)
    estado: EstadoProduccionLiteral = "En proceso"
    pago_calculado: Dinero | None = None
    id_lote: int
    id_operario: int
    id_operacion: int

    @model_validator(mode="after")
    def validar_datos(self) -> "ProduccionCreate":
        _validar(self.fecha_inicio, self.fecha_fin, self.cantidad_realizada, self.cantidad_rechazada)
        return self


class ProduccionPropiaCreate(BaseModel):
    """RF-04.2: el operario registra SU producción. Operario, estado y pago los fija el sistema."""

    fecha_inicio: date | None = None
    fecha_fin: date | None = None
    cantidad_realizada: int = Field(ge=0)
    cantidad_rechazada: int = Field(default=0, ge=0)
    id_lote: int
    id_operacion: int

    @model_validator(mode="after")
    def validar_datos(self) -> "ProduccionPropiaCreate":
        _validar(self.fecha_inicio, self.fecha_fin, self.cantidad_realizada, self.cantidad_rechazada)
        return self


class ProduccionUpdate(BaseModel):
    """Actualización parcial: solo se modifican los campos enviados."""

    fecha_inicio: date | None = None
    fecha_fin: date | None = None
    cantidad_realizada: int | None = Field(default=None, ge=0)
    cantidad_rechazada: int | None = Field(default=None, ge=0)
    estado: EstadoProduccionLiteral | None = None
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
    id_pago: int | None = None


class ResumenProduccionResponse(BaseModel):
    """Totales de producción por operario y periodo (base del cálculo de pagos, RF-04.3)."""

    id_operario: int
    desde: date | None
    hasta: date | None
    registros: int
    prendas_realizadas: int
    prendas_rechazadas: int
    prendas_pagables: int
    rendimiento: float
    total_calculado: Dinero
