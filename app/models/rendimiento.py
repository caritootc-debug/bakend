from datetime import datetime
from datetime import time

from sqlalchemy import DateTime, ForeignKey, Integer, Text, Time
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Rendimiento(Base):
    """Tabla `rendimiento` del DER de NOVARO'S (módulo/épica: E-04/E-08)."""

    __tablename__ = "rendimiento"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    fecha_hora: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    cantidad_realizada: Mapped[int | None] = mapped_column(Integer, nullable=True)
    cantidad_rechazada: Mapped[int | None] = mapped_column(Integer, nullable=True)
    hora_inicio: Mapped[time | None] = mapped_column(Time, nullable=True)
    hora_fin: Mapped[time | None] = mapped_column(Time, nullable=True)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    id_maquina: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("maquina.id"),
        nullable=True
    )
    id_operario: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("operario.id"),
        nullable=True
    )
