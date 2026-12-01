from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Rol(Base):
    """Tabla `rol` del DER de NOVARO'S (módulo/épica: E-06)."""

    __tablename__ = "rol"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    descripcion: Mapped[str | None] = mapped_column(String(100), nullable=True)
