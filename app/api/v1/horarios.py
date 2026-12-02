"""Rutas de horarios (RF-07.1). Administrar turnos: Administrador o Supervisor."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_operario, get_current_staff
from app.infrastructure.database.session import get_db
from app.models.operario import Operario
from app.models.personas import Personas
from app.schemas.horarios import HorarioCreate, HorarioResponse, HorarioUpdate
from app.services import horarios_service

router = APIRouter(prefix="/horarios", tags=["Horarios"])


@router.get("/mis-horarios", response_model=list[HorarioResponse])
def mis_horarios(
    db: Session = Depends(get_db),
    operario: Operario = Depends(get_current_operario),
):
    """RN-07: el empleado consulta sus propios horarios."""

    return horarios_service.listar_horarios_de_operario(db, operario.id)


@router.get("/operario/{id_operario}", response_model=list[HorarioResponse])
def horarios_de_operario(
    id_operario: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """RF-07.1: semana completa de un operario, ordenada de lunes a domingo."""

    return horarios_service.listar_horarios_de_operario(db, id_operario)


@router.get("", response_model=list[HorarioResponse])
def listar_horarios(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    id_operario: int | None = None,
    dia: str | None = None,
    es_libre: bool | None = None,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    return horarios_service.listar_horarios(db, skip, limit, id_operario, dia, es_libre)


@router.post("", response_model=HorarioResponse, status_code=status.HTTP_201_CREATED)
def crear_horario(
    data: HorarioCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Asigna un turno a un operario."""

    return horarios_service.crear_horario(db, data)


@router.get("/{horario_id}", response_model=HorarioResponse)
def obtener_horario(
    horario_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    return horarios_service.obtener_horario(db, horario_id)


@router.put("/{horario_id}", response_model=HorarioResponse)
def actualizar_horario(
    horario_id: int,
    data: HorarioUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    return horarios_service.actualizar_horario(db, horario_id, data)


@router.delete("/{horario_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_horario(
    horario_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    horarios_service.eliminar_horario(db, horario_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
