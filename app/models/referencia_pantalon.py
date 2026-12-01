from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class ReferenciaPantalon(Base):
    """Tabla `referencia_pantalon` del DER de NOVARO'S (módulo/épica: Planta)."""

    __tablename__ = "referencia_pantalon"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    codigo_referencia: Mapped[str | None] = mapped_column(String(30), nullable=True)
    nombre_referencia: Mapped[str | None] = mapped_column(String(100), nullable=True)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    observaciones: Mapped[str | None] = mapped_column(Text, nullable=True)
