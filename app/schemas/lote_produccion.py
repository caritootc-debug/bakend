"""Esquemas de lote_produccion. Lotes de producción."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field, model_validator


class LoteProduccionCreate(BaseModel):
    """Datos para registrar el lote."""

    fecha_recepcion: date
    fecha_entrega: date | None = None
    cantidad_prendas: int = Field(ge=0)
    estado_lote: str | None = Field(default=None, max_length=20)
    observaciones: str | None = None
    id_referencia: int
    id_empresa: int
    id_supervisor: str | None = Field(default=None, max_length=20)

    @model_validator(mode="after")
    def validar_fechas(self) -> "LoteProduccionCreate":
        if self.fecha_recepcion is not None and self.fecha_entrega is not None and self.fecha_entrega < self.fecha_recepcion:
            raise ValueError("La fecha de entrega no puede ser anterior a la de recepción.")
        return self


class LoteProduccionUpdate(BaseModel):
    """Actualización parcial: solo se modifican los campos enviados."""

    fecha_recepcion: date | None = None
    fecha_entrega: date | None = None
    cantidad_prendas: int | None = Field(default=None, ge=0)
    estado_lote: str | None = Field(default=None, max_length=20)
    observaciones: str | None = None
    id_referencia: int | None = None
    id_empresa: int | None = None
    id_supervisor: str | None = Field(default=None, max_length=20)


class LoteProduccionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    fecha_recepcion: date | None
    fecha_entrega: date | None
    cantidad_prendas: int | None
    estado_lote: str | None
    observaciones: str | None
    id_referencia: int | None
    id_empresa: int | None
    id_supervisor: str | None
