"""Pruebas de seguridad: Argon2id, JWT HS256 con jti y vencimiento."""

import jwt
import pytest

from app.core.config import settings
from app.core.security import (
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)


def test_hash_y_verificacion_de_contrasena():
    hashed = hash_password("MiClaveSegura2026")

    assert hashed != "MiClaveSegura2026"
    assert hashed.startswith("$argon2id$")
    assert verify_password("MiClaveSegura2026", hashed)
    assert not verify_password("OtraClave2026xx", hashed)


def test_contrasena_corta_es_rechazada():
    with pytest.raises(ValueError):
        hash_password("corta")


def test_hash_invalido_no_valida():
    assert verify_password("MiClaveSegura2026", "no-es-un-hash") is False


def test_token_incluye_claims_y_vencimiento_de_120_minutos():
    token, jti, expires_at = create_access_token("1234567")
    payload = decode_access_token(token)

    assert payload["sub"] == "1234567"
    assert payload["jti"] == jti
    assert payload["exp"] - payload["iat"] == settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
    assert settings.ACCESS_TOKEN_EXPIRE_MINUTES == 120
    assert settings.SESSION_INACTIVITY_MINUTES == 30
    assert settings.JWT_ALGORITHM == "HS256"


def test_cada_token_tiene_jti_unico():
    _, jti_1, _ = create_access_token("1")
    _, jti_2, _ = create_access_token("1")

    assert jti_1 != jti_2


def test_token_con_firma_distinta_es_rechazado():
    falso = jwt.encode(
        {"sub": "1", "jti": "x", "iat": 1, "exp": 4102444800},
        "otra-clave-distinta-de-32-caracteres-o-mas-xx",
        algorithm="HS256",
    )

    with pytest.raises(jwt.InvalidTokenError):
        decode_access_token(falso)
