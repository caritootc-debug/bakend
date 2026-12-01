from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class DiasLibres(Base):
    """Tabla `dias_libres` del DER de NOVARO'S (módulo/épica: E-07)."""

    __tablename__ = "dias_libres"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_operario: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("operario.id"),
        nullable=True
    )
    tipo: Mapped[str | None] = mapped_column(String(50), nullable=True)
    fecha: Mapped[date | None] = mapped_column(Date, nullable=True)
    motivo: Mapped[str | None] = mapped_column(Text, nullable=True)
    estado: Mapped[str | None] = mapped_column(String(30), nullable=True)
