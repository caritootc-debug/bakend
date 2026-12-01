from decimal import Decimal

from sqlalchemy import ForeignKey, Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Pagos(Base):
    """Tabla `pagos` del DER de NOVARO'S (módulo/épica: E-04)."""

    __tablename__ = "pagos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    cantidad: Mapped[Decimal | None] = mapped_column(Numeric(10, 2), nullable=True)
    estado: Mapped[str | None] = mapped_column(String(30), nullable=True)
    metodo: Mapped[str | None] = mapped_column(String(30), nullable=True)
    rendimiento: Mapped[Decimal | None] = mapped_column(Numeric(5, 2), nullable=True)
    id_operario: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("operario.id"),
        nullable=True
    )
