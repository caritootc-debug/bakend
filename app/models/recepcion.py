from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Recepcion(Base):
    """Tabla `recepcion` del DER de NOVARO'S (módulo/épica: Planta)."""

    __tablename__ = "recepcion"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_personas: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("personas.id"),
        nullable=True
    )
    telefonos: Mapped[str | None] = mapped_column(String(20), nullable=True)
    nit: Mapped[str | None] = mapped_column(String(30), nullable=True)
    cantidad: Mapped[int | None] = mapped_column(Integer, nullable=True)
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)
    id_empresa: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("empresa_contratante.id"),
        nullable=True
    )
