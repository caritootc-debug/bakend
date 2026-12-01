from decimal import Decimal

from sqlalchemy import ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Operacion(Base):
    """Tabla `operacion` del DER de NOVARO'S (módulo/épica: E-03/E-04)."""

    __tablename__ = "operacion"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre_operacion: Mapped[str | None] = mapped_column(String(100), nullable=True)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    precio: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    id_maquina: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("maquina.id"),
        nullable=True
    )
