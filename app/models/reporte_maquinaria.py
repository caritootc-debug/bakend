from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class ReporteMaquinaria(Base):
    """Tabla `reporte_maquinaria` del DER de NOVARO'S (módulo/épica: Planta)."""

    __tablename__ = "reporte_maquinaria"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    id_maquina: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("maquina.id"),
        nullable=True
    )
    descripcion: Mapped[str | None] = mapped_column(String(50), nullable=True)
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)
    nombre_maquina: Mapped[str | None] = mapped_column(String(100), nullable=True)
