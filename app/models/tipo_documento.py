from sqlalchemy import Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class TipoDocumento(Base):
    """Tabla `tipo_documento` del DER de NOVARO'S (módulo/épica: E-06)."""

    __tablename__ = "tipo_documento"

    id: Mapped[str] = mapped_column(String(10), primary_key=True)
    nombre_tipo: Mapped[str | None] = mapped_column(String(100), nullable=True)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
