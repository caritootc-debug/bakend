"""Rutas de operario. RF-06.3 Operarios y su asociación con la persona (documento)."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_admin, get_current_operario, get_current_staff
from app.infrastructure.database.session import get_db
from app.models.operario import Operario
from app.models.personas import Personas
from app.schemas.operario import OperarioCreate, OperarioResponse, OperarioUpdate
from app.services import operario_service as operario_srv
from app.services.operario_service import operario_service

router = APIRouter(prefix="/operarios", tags=["Operarios (RF-06.3)"])


@router.get("", response_model=list[OperarioResponse])
def listar_operario(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    estado: str | None = None,
    documento: str | None = None,
    q: str | None = Query(None, max_length=100, description="Busca en nombres, apellidos y documento."),
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Lista operarios (paginado; filtros por estado, documento y texto)."""

    return operario_service.listar(db, skip, limit, q=q, estado=estado, documento=documento)


@router.post("", response_model=OperarioResponse, status_code=status.HTTP_201_CREATED)
def crear_operario(
    data: OperarioCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    """Registra el operario."""

    return operario_srv.crear_operario(db, data)


@router.get("/me", response_model=OperarioResponse)
def mi_operario(
    operario: Operario = Depends(get_current_operario),
):
    """RF-06.3: registro de operario asociado a la persona autenticada."""

    return operario


@router.get("/{operario_id}", response_model=OperarioResponse)
def obtener_operario(
    operario_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Consulta el operario por su identificador."""

    return operario_service.obtener(db, operario_id)


@router.put("/{operario_id}", response_model=OperarioResponse)
def actualizar_operario(
    operario_id: int,
    data: OperarioUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    """Actualiza los campos enviados del operario."""

    return operario_srv.actualizar_operario(db, operario_id, data)


@router.delete("/{operario_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_operario(
    operario_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    """Elimina el operario (409 si tiene registros relacionados)."""

    operario_service.eliminar(db, operario_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
