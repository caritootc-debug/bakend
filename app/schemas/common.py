"""Tipos y esquemas compartidos por varios módulos."""

from decimal import Decimal
from typing import Annotated

from pydantic import BaseModel, Field, PlainSerializer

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
