"""
Seguridad de NOVARO'S.

- Contraseñas: Argon2id mediante pwdlib. La contraseña original nunca se almacena.
- Tokens: JWT firmados con HS256 (PyJWT) que incluyen un `jti` único por sesión.
"""

from datetime import datetime, timedelta, timezone
from uuid import uuid4

import jwt
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

from app.core.config import settings

MIN_PASSWORD_LENGTH = 12

# Argon2id: algoritmo recomendado para proteger contraseñas.
password_hasher = PasswordHash.recommended()

_dummy_hash: str | None = None


def hash_password(password: str) -> str:
    """
    Recibe una contraseña y devuelve su hash seguro.

    La contraseña original nunca se almacena en la base de datos.
    """

    if len(password) < MIN_PASSWORD_LENGTH:
        raise ValueError(
            f"La contraseña debe tener al menos {MIN_PASSWORD_LENGTH} caracteres."
        )

    return password_hasher.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Comprueba si una contraseña coincide con el hash almacenado."""

    try:
        return password_hasher.verify(plain_password, hashed_password)
    except UnknownHashError:
        # Hash con formato desconocido o corrupto: se trata como credencial inválida.
        return False


def verify_dummy_password(plain_password: str) -> None:
    """
    Gasta el mismo tiempo que una verificación real.

    Se usa cuando el usuario no existe, para que el tiempo de respuesta no
    revele si un nombre de usuario está registrado.
    """

    global _dummy_hash
    if _dummy_hash is None:
        _dummy_hash = password_hasher.hash("contrasena-de-relleno-no-valida")
    password_hasher.verify(plain_password, _dummy_hash)


def create_access_token(subject: str) -> tuple[str, str, datetime]:
    """
    Crea un JWT para el usuario `subject` (id de la persona).

    Retorna (token, jti, expires_at). `expires_at` es la fecha de vencimiento
    absoluto (UTC, con zona horaria).
    """

    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    jti = str(uuid4())

    payload = {
        "sub": subject,
        "jti": jti,
        "iat": now,
        "exp": expires_at,
    }

    token = jwt.encode(
        payload,
        settings.JWT_SECRET_KEY,
        algorithm=settings.JWT_ALGORITHM,
    )

    return token, jti, expires_at


def decode_access_token(token: str) -> dict:
    """
    Verifica la firma y el vencimiento del JWT y devuelve su contenido.

    Lanza `jwt.InvalidTokenError` (o una subclase, como ExpiredSignatureError)
    si el token no es válido.
    """

    return jwt.decode(
        token,
        settings.JWT_SECRET_KEY,
        algorithms=[settings.JWT_ALGORITHM],
        options={"require": ["sub", "jti", "iat", "exp"]},
    )
