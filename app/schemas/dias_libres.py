"""Esquemas de solicitudes de permisos, vacaciones y días libres (RF-07.2)."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field

from app.domain.enums.solicitud import EstadoSolicitud, TipoSolicitud


class SolicitudCreate(BaseModel):
    """El empleado solicita un permiso, vacaciones o un día libre. Nace en estado Pendiente."""

    tipo: TipoSolicitud
    fecha: date
    motivo: str | None = Field(default=None, max_length=1000)


class SolicitudEstadoUpdate(BaseModel):
    """Decisión del administrador (RN-05)."""

    estado: EstadoSolicitud


class SolicitudResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    id_operario: int | None
    tipo: str | None
    fecha: date | None
    motivo: str | None
    estado: str | None
