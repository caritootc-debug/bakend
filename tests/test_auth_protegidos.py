"""Los endpoints protegidos deben rechazar peticiones sin token (401)."""

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.main import app

client = TestClient(app)
P = settings.API_V1_PREFIX

# (método, ruta) de cada router protegido del avance 30%.
ENDPOINTS_PROTEGIDOS = [
    ("GET", "/auth/me"),
    ("POST", "/auth/logout"),
    # E-06
    ("GET", "/roles"),
    ("POST", "/roles"),
    ("GET", "/tipos-documento"),
    ("GET", "/personas"),
    ("POST", "/personas"),
    ("GET", "/personas/123"),
    ("GET", "/operarios"),
    ("GET", "/operarios/me"),
    ("POST", "/operarios"),
    # E-04
    ("GET", "/produccion"),
    ("POST", "/produccion"),
    ("PUT", "/produccion/1"),
    ("DELETE", "/produccion/1"),
    # E-01
    ("POST", "/tiempo/movimientos"),
    ("GET", "/tiempo/mis-registros"),
    ("GET", "/tiempo"),
    ("PUT", "/tiempo/1"),
    # E-07
    ("GET", "/horarios"),
    ("GET", "/horarios/mis-horarios"),
    ("POST", "/horarios"),
    ("GET", "/dias-libres"),
    ("POST", "/dias-libres/solicitudes"),
    ("GET", "/dias-libres/mis-solicitudes"),
    ("PATCH", "/dias-libres/1/estado"),
    # E-03
    ("GET", "/tareas"),
    ("GET", "/tareas/mis-tareas"),
    ("POST", "/tareas"),
    ("PATCH", "/tareas/1/estado"),
    ("DELETE", "/tareas/1"),
    # Catálogos
    ("GET", "/empresas-contratantes"),
    ("GET", "/referencias-pantalon"),
    ("GET", "/lotes-produccion"),
    ("GET", "/modulos"),
    ("GET", "/maquinas"),
    ("GET", "/operaciones"),
    ("POST", "/operaciones"),
]


@pytest.mark.parametrize("metodo,ruta", ENDPOINTS_PROTEGIDOS)
def test_endpoint_rechaza_sin_token(metodo, ruta):
    respuesta = client.request(metodo, P + ruta)

    assert respuesta.status_code == 401
    assert respuesta.headers.get("www-authenticate") == "Bearer"


def test_token_invalido_es_rechazado():
    respuesta = client.get(
        P + "/auth/me", headers={"Authorization": "Bearer esto-no-es-un-jwt"}
    )

    assert respuesta.status_code == 401


def test_login_con_cuerpo_invalido_es_422():
    respuesta = client.post(P + "/auth/login", json={})

    assert respuesta.status_code == 422


def test_health_sigue_publico():
    assert client.get("/health").status_code == 200
