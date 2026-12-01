from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.dialects import mysql
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Personas(Base):
    """Tabla `personas` del DER de NOVARO'S (módulo/épica: E-06)."""

    __tablename__ = "personas"

    id: Mapped[str] = mapped_column(String(20), primary_key=True)
    nombres: Mapped[str | None] = mapped_column(String(100), nullable=True)
    apellidos: Mapped[str | None] = mapped_column(String(100), nullable=True)
    estado: Mapped[str | None] = mapped_column(String(20), nullable=True)
    telefono: Mapped[str | None] = mapped_column(String(20), nullable=True)
    genero: Mapped[str | None] = mapped_column(String(20), nullable=True)
    id_rol: Mapped[int | None] = mapped_column(Integer, ForeignKey("rol.id"), nullable=True)
    gmail: Mapped[str | None] = mapped_column(String(155), nullable=True)
    nombre_usuario: Mapped[str | None] = mapped_column(String(50), nullable=True)
    contrasena: Mapped[bytes | None] = mapped_column(
        "contraseña",
        mysql.VARBINARY(255),
        nullable=True
    )
    id_tipo_documento: Mapped[str | None] = mapped_column(
        String(10),
        ForeignKey("tipo_documento.id"),
        nullable=True
    )
    correo: Mapped[str | None] = mapped_column(String(150), nullable=True)
