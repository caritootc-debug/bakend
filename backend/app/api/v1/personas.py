"""Rutas de personas (RF-06.1). Solo el Administrador gestiona personas."""

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_admin
from app.infrastructure.database.session import get_db
from app.models.personas import Personas
from app.schemas.personas import PersonaCreate, PersonaResponse, PersonaUpdate
from app.services import personas_service

router = APIRouter(prefix="/personas", tags=["Personas"])


@router.get("", response_model=list[PersonaResponse])
def listar_personas(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    id_rol: int | None = None,
    estado: str | None = None,
    id_tipo_documento: str | None = None,
    q: str | None = Query(None, max_length=100, description="Busca en documento, nombre, usuario y correo."),
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    """Lista las personas (filtros opcionales por rol, estado, tipo de documento y texto)."""

    return personas_service.listar_personas(db, skip, limit, id_rol, estado, id_tipo_documento, q)


@router.post("", response_model=PersonaResponse, status_code=status.HTTP_201_CREATED)
def crear_persona(
    data: PersonaCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    """Registra una persona con su rol y credenciales."""

    return personas_service.crear_persona(db, data)


@router.get("/{persona_id}", response_model=PersonaResponse)
def obtener_persona(
    persona_id: str,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    """Consulta una persona por su documento."""

    return personas_service.obtener_persona(db, persona_id)


@router.put("/{persona_id}", response_model=PersonaResponse)
def actualizar_persona(
    persona_id: str,
    data: PersonaUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_admin),
):
    """Actualiza los campos enviados de una persona."""

    return personas_service.actualizar_persona(db, persona_id, data)


@router.delete("/{persona_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_persona(
    persona_id: str,
    db: Session = Depends(get_db),
    admin: Personas = Depends(get_current_admin),
):
    """Elimina una persona (no puede eliminarse a sí misma)."""

    personas_service.eliminar_persona(db, persona_id, actor_id=admin.id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
