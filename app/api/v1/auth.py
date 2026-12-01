"""
Rutas de autenticación de NOVARO'S.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.dependencies import (
    get_auth_context,
    get_current_user,
    nombre_rol_de,
)
from app.infrastructure.database.session import get_db
from app.models.operario import Operario
from app.models.personas import Personas
from app.models.user_session import UserSession
from app.schemas.auth import LoginRequest, TokenResponse, UsuarioActualResponse
from app.services.auth_service import (
    AuthenticationError,
    MENSAJE_CREDENCIALES,
    authenticate_user,
    panel_para_rol,
    revoke_session,
)

router = APIRouter(prefix="/auth", tags=["Autenticación"])


@router.post("/login", response_model=TokenResponse)
def login(
    data: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """Autentica a la persona y devuelve su token."""

    try:
        access_token, expires_in = authenticate_user(
            db=db,
            nombre_usuario=data.nombre_usuario,
            password=data.password,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )

        return TokenResponse(
            access_token=access_token,
            expires_in=expires_in,
        )

    except AuthenticationError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=MENSAJE_CREDENCIALES,
            headers={"WWW-Authenticate": "Bearer"},
        )


@router.get("/me", response_model=UsuarioActualResponse)
def get_my_profile(
    persona: Personas = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Devuelve el perfil de la persona autenticada y el panel que le corresponde."""

    nombre_rol = nombre_rol_de(db, persona)
    operario_id = db.scalar(
        select(Operario.id).where(Operario.documento == persona.id)
    )

    return UsuarioActualResponse(
        id=persona.id,
        nombres=persona.nombres,
        apellidos=persona.apellidos,
        nombre_usuario=persona.nombre_usuario,
        correo=persona.correo,
        estado=persona.estado,
        id_rol=persona.id_rol,
        rol=nombre_rol,
        panel=panel_para_rol(nombre_rol),
        operario_id=operario_id,
    )


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(
    context: tuple[UserSession, Personas] = Depends(get_auth_context),
    db: Session = Depends(get_db),
):
    """Revoca únicamente la sesión del token actual."""

    session_record, _ = context

    revoke_session(session_record)
    db.commit()

    return Response(status_code=status.HTTP_204_NO_CONTENT)
