"""indices de consulta y vinculo produccion-pago (avance 50 %)

- Agrega produccion.id_pago (FK a pagos.id): liquida cada registro de producción en un pago (RF-04.3).
- Agrega índices NO únicos para las consultas por operario/fecha/estado de asistencia,
  producción, tareas, horarios, días libres y pagos. No cambia datos existentes.

Revision ID: b7d3f1a94e52
Revises: 8c4e2a6f9d03
Create Date: 2026-12-01 09:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision: str = "b7d3f1a94e52"
down_revision: Union[str, None] = "8c4e2a6f9d03"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("produccion", sa.Column("id_pago", sa.Integer(), nullable=True))
    # El índice se crea antes que la FK para que MySQL reutilice ese mismo índice.
    op.create_index("ix_produccion_id_pago", "produccion", ["id_pago"], unique=False)
    op.create_foreign_key("fk_produccion_id_pago_pagos", "produccion", "pagos", ["id_pago"], ["id"])
    op.create_index("ix_produccion_operario_fecha", "produccion", ["id_operario", "fecha_inicio"], unique=False)
    op.create_index("ix_pagos_operario_estado", "pagos", ["id_operario", "estado"], unique=False)
    op.create_index("ix_tiempo_operario_fecha", "tiempo", ["id_operario", "fecha"], unique=False)
    op.create_index("ix_tareas_operario_estado", "tareas", ["id_operario", "estado"], unique=False)
    op.create_index("ix_horarios_operario_dia", "horarios", ["id_operario", "dia"], unique=False)
    op.create_index("ix_dias_libres_operario_fecha", "dias_libres", ["id_operario", "fecha"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_dias_libres_operario_fecha", table_name="dias_libres")
    op.drop_index("ix_horarios_operario_dia", table_name="horarios")
    op.drop_index("ix_tareas_operario_estado", table_name="tareas")
    op.drop_index("ix_tiempo_operario_fecha", table_name="tiempo")
    op.drop_index("ix_pagos_operario_estado", table_name="pagos")
    op.drop_index("ix_produccion_operario_fecha", table_name="produccion")
    op.drop_constraint("fk_produccion_id_pago_pagos", "produccion", type_="foreignkey")
    op.drop_index("ix_produccion_id_pago", table_name="produccion")
    op.drop_column("produccion", "id_pago")
