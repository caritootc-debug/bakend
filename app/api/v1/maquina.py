"""Rutas de maquina. Máquinas de la planta."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_staff, get_current_user
from app.infrastructure.database.session import get_db
from app.models.personas import Personas
from app.schemas.maquina import MaquinaCreate, MaquinaResponse, MaquinaUpdate
from app.services.maquina_service import maquina_service

router = APIRouter(prefix="/maquinas", tags=["Máquinas"])


@router.get("", response_model=list[MaquinaResponse])
def listar_maquina(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    id_modulo: int | None = None,
    estado: str | None = None,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_user),
):
    """Lista registros (paginado y con filtros opcionales)."""

    return maquina_service.listar(db, skip, limit, id_modulo=id_modulo, estado=estado)


@router.post("", response_model=MaquinaResponse, status_code=status.HTTP_201_CREATED)
def crear_maquina(
    data: MaquinaCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Registra la máquina."""

    return maquina_service.crear(db, data)


@router.get("/{maquina_id}", response_model=MaquinaResponse)
def obtener_maquina(
    maquina_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_user),
):
    """Consulta la máquina por su identificador."""

    return maquina_service.obtener(db, maquina_id)


@router.put("/{maquina_id}", response_model=MaquinaResponse)
def actualizar_maquina(
    maquina_id: int,
    data: MaquinaUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Actualiza los campos enviados de la máquina."""

    return maquina_service.actualizar(db, maquina_id, data)


@router.delete("/{maquina_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_maquina(
    maquina_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Elimina la máquina (409 si tiene registros relacionados)."""

    maquina_service.eliminar(db, maquina_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
