from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class LoteProduccion(Base):
    """Tabla `lote_produccion` del DER de NOVARO'S (módulo/épica: E-03/E-04)."""

    __tablename__ = "lote_produccion"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    fecha_recepcion: Mapped[date | None] = mapped_column(Date, nullable=True)
    fecha_entrega: Mapped[date | None] = mapped_column(Date, nullable=True)
    cantidad_prendas: Mapped[int | None] = mapped_column(Integer, nullable=True)
    estado_lote: Mapped[str | None] = mapped_column(String(20), nullable=True)
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)
    id_referencia: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("referencia_pantalon.id"),
        nullable=True
    )
    id_empresa: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("empresa_contratante.id"),
        nullable=True
    )
    id_supervisor: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("personas.id"),
        nullable=True
    )
