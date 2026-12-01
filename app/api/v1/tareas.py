"""Rutas de tareas (E-03): RF-03.1, RF-03.2 y RF-03.3."""

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_current_operario,
    get_current_staff,
    get_current_user,
    operario_de_persona,
    persona_tiene_rol,
)
from app.domain.enums.estado_tarea import EstadoTarea
from app.domain.enums.rol_nombre import RolNombre
from app.infrastructure.database.session import get_db
from app.models.operario import Operario
from app.models.personas import Personas
from app.schemas.tareas import (
    TareaCreate,
    TareaEstadoUpdate,
    TareaResponse,
    TareaUpdate,
)
from app.services import tareas_service

router = APIRouter(prefix="/tareas", tags=["Tareas"])


@router.get("/mis-tareas", response_model=list[TareaResponse])
def mis_tareas(
    estado: EstadoTarea | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    operario: Operario = Depends(get_current_operario),
):
    """RF-03.2: tareas del operario autenticado (opcionalmente por estado)."""

    return tareas_service.listar_tareas(
        db,
        skip,
        limit,
        id_operario=operario.id,
        estado=estado.value if estado else None,
    )


@router.get("", response_model=list[TareaResponse])
def listar_tareas(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    id_operario: int | None = None,
    estado: EstadoTarea | None = None,
    id_lote: int | None = None,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """RF-03.1: consulta de tareas por la administración."""

    return tareas_service.listar_tareas(
        db,
        skip,
        limit,
        id_operario=id_operario,
        estado=estado.value if estado else None,
        id_lote=id_lote,
    )


@router.post("", response_model=TareaResponse, status_code=status.HTTP_201_CREATED)
def crear_tarea(
    data: TareaCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """RF-03.1: registra una tarea asociada a un operario, una operación y un lote."""

    return tareas_service.crear_tarea(db, data)


@router.get("/{tarea_id}", response_model=TareaResponse)
def obtener_tarea(
    tarea_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    return tareas_service.obtener_tarea(db, tarea_id)


@router.put("/{tarea_id}", response_model=TareaResponse)
def actualizar_tarea(
    tarea_id: int,
    data: TareaUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """RF-03.1: edita los campos enviados de una tarea."""

    return tareas_service.actualizar_tarea(db, tarea_id, data)


@router.delete("/{tarea_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_tarea(
    tarea_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """RF-03.1: elimina una tarea."""

    tareas_service.eliminar_tarea(db, tarea_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.patch("/{tarea_id}/estado", response_model=TareaResponse)
def cambiar_estado_tarea(
    tarea_id: int,
    data: TareaEstadoUpdate,
    db: Session = Depends(get_db),
    persona: Personas = Depends(get_current_user),
):
    """
    RF-03.3: cambia el estado de una tarea.

    Administrador/Supervisor pueden cambiar cualquier tarea; el empleado, solo las suyas.
    """

    if persona_tiene_rol(db, persona, RolNombre.ADMINISTRADOR, RolNombre.SUPERVISOR):
        operario = None
    else:
        operario = operario_de_persona(db, persona)

        if operario is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Tu usuario no está asociado a un operario.",
            )

    return tareas_service.cambiar_estado(db, tarea_id, data.estado, operario)
