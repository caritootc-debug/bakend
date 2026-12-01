from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Modulo(Base):
    """Tabla `modulo` del DER de NOVARO'S (módulo/épica: Planta)."""

    __tablename__ = "modulo"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo_maquina: Mapped[str | None] = mapped_column(String(50), nullable=True)
    nombre_modulo: Mapped[str | None] = mapped_column(String(100), nullable=True)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    id_supervisor: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("personas.id"),
        nullable=True
    )
