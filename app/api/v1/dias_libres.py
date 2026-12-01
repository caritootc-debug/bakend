"""Rutas de solicitudes de permisos, vacaciones y días libres (RF-07.2)."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_admin, get_current_operario, get_current_staff
from app.infrastructure.database.session import get_db
from app.models.operario import Operario
from app.models.personas import Personas
from app.schemas.dias_libres import (
    SolicitudCreate,
    SolicitudEstadoUpdate,
    SolicitudResponse,
)
from app.services import dias_libres_service

router = APIRouter(prefix="/dias-libres", tags=["Días libres y permisos"])


@router.post(
    "/solicitudes",
    response_model=SolicitudResponse,
    status_code=status.HTTP_201_CREATED,
)
def crear_solicitud(
    data: SolicitudCreate,
    db: Session = Depends(get_db),
    operario: Operario = Depends(get_current_operario),
):
    """El empleado registra una solicitud (queda Pendiente)."""

    return dias_libres_service.crear_solicitud(db, operario, data)


@router.get("/mis-solicitudes", response_model=list[SolicitudResponse])
def mis_solicitudes(
    db: Session = Depends(get_db),
    operario: Operario = Depends(get_current_operario),
):
    """El empleado consulta sus propias solicitudes."""

    return dias_libres_service.listar_solicitudes_de_operario(db, operario.id)


@router.get("", response_model=list[SolicitudResponse])
def listar_solicitudes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    id_operario: int | None = None,
    estado: str | None = None,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Administrador o Supervisor revisan las solicitudes (filtros por operario y estado)."""

    return dias_libres_service.listar_solicitudes(db, skip, limit, id_operario, estado)


@router.get("/{solicitud_id}", response_model=SolicitudResponse)
def obtener_solicitud(
    solicitud_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    return dias_libres_service.obtener_solicitud(db, solicitud_id)


@router.patch("/{solicitud_id}/estado", response_model=SolicitudResponse)
def resolver_solicitud(
    solicitud_id: int,
    data: SolicitudEstadoUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    """RN-05: solamente el administrador aprueba o rechaza solicitudes."""

    return dias_libres_service.resolver_solicitud(db, solicitud_id, data.estado)


@router.delete("/{solicitud_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_solicitud(
    solicitud_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    dias_libres_service.eliminar_solicitud(db, solicitud_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
