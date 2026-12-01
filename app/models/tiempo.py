from datetime import date
from datetime import time

from sqlalchemy import Date, ForeignKey, Integer, String, Time
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Tiempo(Base):
    """Tabla `tiempo` del DER de NOVARO'S (módulo/épica: E-01)."""

    __tablename__ = "tiempo"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_operario: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("operario.id"),
        nullable=True
    )
    empleado: Mapped[str | None] = mapped_column(String(20), nullable=True)
    fecha: Mapped[date | None] = mapped_column(Date, nullable=True)
    hora_entrada: Mapped[time | None] = mapped_column(Time, nullable=True)
    inicio_descanso: Mapped[time | None] = mapped_column(Time, nullable=True)
    fin_descanso: Mapped[time | None] = mapped_column(Time, nullable=True)
    hora_salida: Mapped[time | None] = mapped_column(Time, nullable=True)
    estado: Mapped[str | None] = mapped_column(String(30), nullable=True)
