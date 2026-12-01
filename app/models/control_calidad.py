from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class ControlCalidad(Base):
    """Tabla `control_calidad` del DER de NOVARO'S (módulo/épica: Planta)."""

    __tablename__ = "control_calidad"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    fecha_revision: Mapped[date | None] = mapped_column(Date, nullable=True)
    cantidad_revisada: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cantidad_rechazada: Mapped[int | None] = mapped_column(Integer, nullable=True)
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)
    id_lote: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("lote_produccion.id"),
        nullable=True
    )
    id_operacion: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("operacion.id"),
        nullable=True
    )
