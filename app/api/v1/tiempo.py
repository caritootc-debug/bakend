"""Rutas de asistencia (E-01): RF-01.1, RF-01.2 y RF-01.3."""

from datetime import date

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_admin, get_current_operario, get_current_staff
from app.infrastructure.database.session import get_db
from app.models.operario import Operario
from app.models.personas import Personas
from app.schemas.tiempo import (
    JornadaHoyResponse,
    MovimientoRequest,
    ResumenAsistenciaResponse,
    TiempoCreate,
    TiempoResponse,
    TiempoUpdate,
)
from app.services import tiempo_service

router = APIRouter(prefix="/tiempo", tags=["Asistencia (tiempo)"])


@router.post(
    "/movimientos",
    response_model=TiempoResponse,
    status_code=status.HTTP_201_CREATED,
)
def registrar_movimiento(
    data: MovimientoRequest,
    db: Session = Depends(get_db),
    operario: Operario = Depends(get_current_operario),
):
    """RF-01.1: registra entrada, inicio/fin de descanso o salida del operario autenticado."""

    return tiempo_service.registrar_movimiento(db, operario, data.movimiento)


@router.get("/hoy", response_model=JornadaHoyResponse)
def jornada_de_hoy(
    db: Session = Depends(get_db),
    operario: Operario = Depends(get_current_operario),
):
    """RF-01.1: jornada de hoy del operario y los movimientos que puede registrar ahora."""

    return tiempo_service.jornada_de_hoy(db, operario)


@router.get("/mis-registros", response_model=list[TiempoResponse])
def mis_registros(
    desde: date | None = None,
    hasta: date | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    operario: Operario = Depends(get_current_operario),
):
    """RF-01.2: historial propio, siempre filtrado por el id_operario del usuario autenticado."""

    return tiempo_service.listar_registros(
        db,
        id_operario=operario.id,
        desde=desde,
        hasta=hasta,
        skip=skip,
        limit=limit,
    )


@router.get("/resumen", response_model=ResumenAsistenciaResponse)
def resumen_asistencia(
    id_operario: int,
    desde: date | None = None,
    hasta: date | None = None,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """RF-01.3: jornadas y horas efectivas de un operario en un periodo."""

    return tiempo_service.resumen_asistencia(db, id_operario, desde, hasta)


@router.get("/mi-resumen", response_model=ResumenAsistenciaResponse)
def mi_resumen(
    desde: date | None = None,
    hasta: date | None = None,
    db: Session = Depends(get_db),
    operario: Operario = Depends(get_current_operario),
):
    """RF-01.2: jornadas y horas efectivas propias en un periodo."""

    return tiempo_service.resumen_asistencia(db, operario.id, desde, hasta)


@router.get("", response_model=list[TiempoResponse])
def listar_registros(
    id_operario: int | None = None,
    desde: date | None = None,
    hasta: date | None = None,
    estado: str | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """RF-01.3: consulta general de asistencia (Administrador o Supervisor)."""

    return tiempo_service.listar_registros(db, id_operario, desde, hasta, skip, limit, estado)


@router.post("", response_model=TiempoResponse, status_code=status.HTTP_201_CREATED)
def crear_registro_manual(
    data: TiempoCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """RF-01.3: registra a mano una jornada (p. ej. si el operario olvidó marcar)."""

    return tiempo_service.crear_registro_manual(db, data)


@router.get("/{registro_id}", response_model=TiempoResponse)
def obtener_registro(
    registro_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    return tiempo_service.obtener_registro(db, registro_id)


@router.put("/{registro_id}", response_model=TiempoResponse)
def actualizar_registro(
    registro_id: int,
    data: TiempoUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """RF-01.3: corrige un registro de asistencia."""

    return tiempo_service.actualizar_registro(db, registro_id, data)


@router.delete("/{registro_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_registro(
    registro_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    tiempo_service.eliminar_registro(db, registro_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
