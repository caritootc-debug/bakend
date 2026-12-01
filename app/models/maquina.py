from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Maquina(Base):
    """Tabla `maquina` del DER de NOVARO'S (módulo/épica: Planta)."""

    __tablename__ = "maquina"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo_maquina: Mapped[str | None] = mapped_column(String(20), nullable=True)
    tipo_maquina: Mapped[str | None] = mapped_column(String(50), nullable=True)
    estado: Mapped[str | None] = mapped_column(String(30), nullable=True)
    condiciones: Mapped[str | None] = mapped_column(Text, nullable=True)
    id_modulo: Mapped[int | None] = mapped_column(Integer, ForeignKey("modulo.id"), nullable=True)
