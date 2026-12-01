from datetime import date
from decimal import Decimal

from sqlalchemy import Date, ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Produccion(Base):
    """Tabla `produccion` del DER de NOVARO'S (módulo/épica: E-04)."""

    __tablename__ = "produccion"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    fecha_inicio: Mapped[date | None] = mapped_column(Date, nullable=True)
    fecha_fin: Mapped[date | None] = mapped_column(Date, nullable=True)
    cantidad_realizada: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cantidad_rechazada: Mapped[int | None] = mapped_column(Integer, nullable=True)
    estado: Mapped[str | None] = mapped_column(String(30), nullable=True)
    pago_calculado: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    id_lote: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("lote_produccion.id"),
        nullable=True
    )
    id_operario: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("operario.id"),
        nullable=True
    )
    id_operacion: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("operacion.id"),
        nullable=True
    )
