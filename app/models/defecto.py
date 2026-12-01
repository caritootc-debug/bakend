from sqlalchemy import ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.infrastructure.database.base import Base


class Defecto(Base):
    """Tabla `defecto` del DER de NOVARO'S (módulo/épica: Planta)."""

    __tablename__ = "defecto"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    nombre_defecto: Mapped[str | None] = mapped_column(String(100), nullable=True)
    descripcion: Mapped[str | None] = mapped_column(Text, nullable=True)
    tipo_defecto: Mapped[str | None] = mapped_column(String(30), nullable=True)
    arreglo: Mapped[str | None] = mapped_column(Text, nullable=True)
    id_control: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("control_calidad.id"),
        nullable=True
    )
    id_lote: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("lote_produccion.id"),
        nullable=True
    )
    id_supervisor: Mapped[str | None] = mapped_column(
        String(20),
        ForeignKey("personas.id"),
        nullable=True
    )
