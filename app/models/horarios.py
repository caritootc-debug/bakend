from datetime import time

from sqlalchemy import ForeignKey, Integer, String, Time
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Horarios(Base):
    """Tabla `horarios` del DER de NOVARO'S (módulo/épica: E-07)."""

    __tablename__ = "horarios"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_operario: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("operario.id"),
        nullable=True
    )
    dia: Mapped[str | None] = mapped_column(String(20), nullable=True)
    es_libre: Mapped[int | None] = mapped_column(mysql.TINYINT, nullable=True)
    hora_inicio: Mapped[time | None] = mapped_column(Time, nullable=True)
    hora_fin: Mapped[time | None] = mapped_column(Time, nullable=True)
