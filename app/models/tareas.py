from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Tareas(Base):
    """Tabla `tareas` del DER de NOVARO'S (módulo/épica: E-03)."""

    __tablename__ = "tareas"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_operario: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("operario.id"),
        nullable=True
    )
    titulo: Mapped[str | None] = mapped_column(String(100), nullable=True)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    estado: Mapped[str | None] = mapped_column(String(30), nullable=True)
    fecha_asignacion: Mapped[date | None] = mapped_column(Date, nullable=True)
    fecha_limite: Mapped[date | None] = mapped_column(Date, nullable=True)
    id_operacion: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("operacion.id"),
        nullable=True
    )
    id_lote: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("lote_produccion.id"),
        nullable=True
    )
    cantidad_planificada: Mapped[int | None] = mapped_column(Integer, nullable=True)
    fecha_inicio: Mapped[date | None] = mapped_column(Date, nullable=True)
    fecha_finalizacion: Mapped[date | None] = mapped_column(Date, nullable=True)
    id_produccion: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("produccion.id"),
        nullable=True
    )
