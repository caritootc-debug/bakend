"""Tipos y esquemas compartidos por varios módulos."""

from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, BeforeValidator, Field, PlainSerializer

# Importe monetario: se guarda como DECIMAL(10,2) y se entrega en JSON como número
# (E-04, RNF-01: los valores numéricos se manejan como números, no como texto).
Dinero = Annotated[
    Decimal,
    Field(ge=0, max_digits=10, decimal_places=2),
    PlainSerializer(lambda valor: float(valor), return_type=float, when_used="json"),
]


class MensajeResponse(BaseModel):
    """Respuesta simple con un mensaje."""

    detail: str


# Porcentaje 0-100 con dos decimales (p. ej. `pagos.rendimiento`), entregado como número.
Porcentaje = Annotated[
    Decimal,
    Field(ge=0, le=100, max_digits=5, decimal_places=2),
    PlainSerializer(lambda valor: float(valor), return_type=float, when_used="json"),
]


def _normalizar_activo_inactivo(valor):
    """Acepta 'activo'/'INACTIVO' (datos antiguos) y lo devuelve como 'Activo' o 'Inactivo'."""

    if isinstance(valor, str):
        texto = valor.strip().lower()
        if texto == "activo":
            return "Activo"
        if texto == "inactivo":
            return "Inactivo"

    raise ValueError("El estado debe ser 'Activo' o 'Inactivo'.")


# Estado de personas y operarios.
EstadoActivo = Annotated[str, BeforeValidator(_normalizar_activo_inactivo)]
