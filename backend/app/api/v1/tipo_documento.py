"""Rutas de tipo_documento. Catálogo de tipos de documento (RF-06.1)."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_admin, get_current_user
from app.infrastructure.database.session import get_db
from app.models.personas import Personas
from app.schemas.tipo_documento import TipoDocumentoCreate, TipoDocumentoResponse, TipoDocumentoUpdate
from app.services import tipo_documento_service as tipo_srv
from app.services.tipo_documento_service import tipo_documento_service

router = APIRouter(prefix="/tipos-documento", tags=["Tipos de documento"])


@router.get("", response_model=list[TipoDocumentoResponse])
def listar_tipo_documento(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    q: str | None = Query(None, max_length=100, description="Texto a buscar en código o nombre."),
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_user),
):
    """Lista tipos de documento (paginado, con búsqueda por texto)."""

    return tipo_documento_service.listar(db, skip, limit, q=q)


@router.post("", response_model=TipoDocumentoResponse, status_code=status.HTTP_201_CREATED)
def crear_tipo_documento(
    data: TipoDocumentoCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    """Registra el tipo de documento."""

    return tipo_srv.crear_tipo_documento(db, data)


@router.get("/{tipo_documento_id}", response_model=TipoDocumentoResponse)
def obtener_tipo_documento(
    tipo_documento_id: str,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_user),
):
    """Consulta el tipo de documento por su identificador."""

    return tipo_documento_service.obtener(db, tipo_documento_id)


@router.put("/{tipo_documento_id}", response_model=TipoDocumentoResponse)
def actualizar_tipo_documento(
    tipo_documento_id: str,
    data: TipoDocumentoUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    """Actualiza los campos enviados del tipo de documento."""

    return tipo_documento_service.actualizar(db, tipo_documento_id, data)


@router.delete("/{tipo_documento_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_tipo_documento(
    tipo_documento_id: str,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    """Elimina el tipo de documento (409 si tiene registros relacionados)."""

    tipo_documento_service.eliminar(db, tipo_documento_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
