"""Rutas de produccion. RF-04.1 Registrar y administrar producción."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_staff
from app.infrastructure.database.session import get_db
from app.models.personas import Personas
from app.schemas.produccion import ProduccionCreate, ProduccionResponse, ProduccionUpdate
from app.services.produccion_service import produccion_service

router = APIRouter(prefix="/produccion", tags=["Producción (RF-04.1)"])


@router.get("", response_model=list[ProduccionResponse])
def listar_produccion(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    id_operario: int | None = None,
    id_lote: int | None = None,
    id_operacion: int | None = None,
    estado: str | None = None,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Lista registros (paginado y con filtros opcionales)."""

    return produccion_service.listar(db, skip, limit, id_operario=id_operario, id_lote=id_lote, id_operacion=id_operacion, estado=estado)


@router.post("", response_model=ProduccionResponse, status_code=status.HTTP_201_CREATED)
def crear_produccion(
    data: ProduccionCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Registra un registro de producción."""

    return produccion_service.crear(db, data)


@router.get("/{produccion_id}", response_model=ProduccionResponse)
def obtener_produccion(
    produccion_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Consulta un registro de producción por su identificador."""

    return produccion_service.obtener(db, produccion_id)


@router.put("/{produccion_id}", response_model=ProduccionResponse)
def actualizar_produccion(
    produccion_id: int,
    data: ProduccionUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Actualiza los campos enviados de un registro de producción."""

    return produccion_service.actualizar(db, produccion_id, data)


@router.delete("/{produccion_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_produccion(
    produccion_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Elimina un registro de producción (409 si tiene registros relacionados)."""

    produccion_service.eliminar(db, produccion_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
