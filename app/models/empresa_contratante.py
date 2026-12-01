from sqlalchemy import Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class EmpresaContratante(Base):
    """Tabla `empresa_contratante` del DER de NOVARO'S (módulo/épica: Planta)."""

    __tablename__ = "empresa_contratante"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre_empresa: Mapped[str | None] = mapped_column(String(150), nullable=True)
    nit: Mapped[str | None] = mapped_column(String(30), nullable=True)
    telefono: Mapped[str | None] = mapped_column(String(20), nullable=True)
    correo: Mapped[str | None] = mapped_column(String(150), nullable=True)
