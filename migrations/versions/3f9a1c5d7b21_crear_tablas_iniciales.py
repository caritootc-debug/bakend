"""crear tablas iniciales

Crea las 21 tablas del DER de NOVARO'S (avance 15%).

Revision ID: 3f9a1c5d7b21
Revises: 
Create Date: 2026-11-21 10:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = "3f9a1c5d7b21"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "empresa_contratante",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("nombre_empresa", sa.String(length=150), nullable=True),
        sa.Column("nit", sa.String(length=30), nullable=True),
        sa.Column("telefono", sa.String(length=20), nullable=True),
        sa.Column("correo", sa.String(length=150), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "operario",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("nombres", sa.String(length=100), nullable=True),
        sa.Column("apellidos", sa.String(length=100), nullable=True),
        sa.Column("estado", sa.String(length=20), nullable=True),
        sa.Column("telefono", sa.String(length=20), nullable=True),
        sa.Column("fecha_ingreso", sa.Date(), nullable=True),
        sa.Column("documento", sa.String(length=20), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "referencia_pantalon",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("codigo_referencia", sa.String(length=30), nullable=True),
        sa.Column("nombre_referencia", sa.String(length=100), nullable=True),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("observaciones", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "rol",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("descripcion", sa.String(length=100), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "tipo_documento",
        sa.Column("id", sa.String(length=10), nullable=False),
        sa.Column("nombre_tipo", sa.String(length=100), nullable=True),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "dias_libres",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id_operario", sa.Integer(), nullable=True),
        sa.Column("tipo", sa.String(length=50), nullable=True),
        sa.Column("fecha", sa.Date(), nullable=True),
        sa.Column("motivo", sa.Text(), nullable=True),
        sa.Column("estado", sa.String(length=30), nullable=True),
        sa.ForeignKeyConstraint(["id_operario"], ["operario.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "horarios",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id_operario", sa.Integer(), nullable=True),
        sa.Column("dia", sa.String(length=20), nullable=True),
        sa.Column("es_libre", mysql.TINYINT(), nullable=True),
        sa.Column("hora_inicio", sa.Time(), nullable=True),
        sa.Column("hora_fin", sa.Time(), nullable=True),
        sa.ForeignKeyConstraint(["id_operario"], ["operario.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "pagos",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("cantidad", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column("estado", sa.String(length=30), nullable=True),
        sa.Column("metodo", sa.String(length=30), nullable=True),
        sa.Column("rendimiento", sa.Numeric(precision=5, scale=2), nullable=True),
        sa.Column("id_operario", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["id_operario"], ["operario.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "personas",
        sa.Column("id", sa.String(length=20), nullable=False),
        sa.Column("nombres", sa.String(length=100), nullable=True),
        sa.Column("apellidos", sa.String(length=100), nullable=True),
        sa.Column("estado", sa.String(length=20), nullable=True),
        sa.Column("telefono", sa.String(length=20), nullable=True),
        sa.Column("genero", sa.String(length=20), nullable=True),
        sa.Column("id_rol", sa.Integer(), nullable=True),
        sa.Column("gmail", sa.String(length=155), nullable=True),
        sa.Column("nombre_usuario", sa.String(length=50), nullable=True),
        sa.Column("contraseña", mysql.VARBINARY(length=255), nullable=True),
        sa.Column("id_tipo_documento", sa.String(length=10), nullable=True),
        sa.Column("correo", sa.String(length=150), nullable=True),
        sa.ForeignKeyConstraint(["id_rol"], ["rol.id"]),
        sa.ForeignKeyConstraint(["id_tipo_documento"], ["tipo_documento.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "tiempo",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id_operario", sa.Integer(), nullable=True),
        sa.Column("empleado", sa.String(length=20), nullable=True),
        sa.Column("fecha", sa.Date(), nullable=True),
        sa.Column("hora_entrada", sa.Time(), nullable=True),
        sa.Column("inicio_descanso", sa.Time(), nullable=True),
        sa.Column("fin_descanso", sa.Time(), nullable=True),
        sa.Column("hora_salida", sa.Time(), nullable=True),
        sa.Column("estado", sa.String(length=30), nullable=True),
        sa.ForeignKeyConstraint(["id_operario"], ["operario.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "lote_produccion",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("fecha_recepcion", sa.Date(), nullable=True),
        sa.Column("fecha_entrega", sa.Date(), nullable=True),
        sa.Column("cantidad_prendas", sa.Integer(), nullable=True),
        sa.Column("estado_lote", sa.String(length=20), nullable=True),
        sa.Column("observaciones", sa.Text(), nullable=True),
        sa.Column("id_referencia", sa.Integer(), nullable=True),
        sa.Column("id_empresa", sa.Integer(), nullable=True),
        sa.Column("id_supervisor", sa.String(length=20), nullable=True),
        sa.ForeignKeyConstraint(["id_referencia"], ["referencia_pantalon.id"]),
        sa.ForeignKeyConstraint(["id_empresa"], ["empresa_contratante.id"]),
        sa.ForeignKeyConstraint(["id_supervisor"], ["personas.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "modulo",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("codigo_maquina", sa.String(length=50), nullable=True),
        sa.Column("nombre_modulo", sa.String(length=100), nullable=True),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("id_supervisor", sa.String(length=20), nullable=True),
        sa.ForeignKeyConstraint(["id_supervisor"], ["personas.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "recepcion",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id_personas", sa.String(length=20), nullable=True),
        sa.Column("telefonos", sa.String(length=20), nullable=True),
        sa.Column("nit", sa.String(length=30), nullable=True),
        sa.Column("cantidad", sa.Integer(), nullable=True),
        sa.Column("observaciones", sa.Text(), nullable=True),
        sa.Column("id_empresa", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["id_personas"], ["personas.id"]),
        sa.ForeignKeyConstraint(["id_empresa"], ["empresa_contratante.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "maquina",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("codigo_maquina", sa.String(length=20), nullable=True),
        sa.Column("tipo_maquina", sa.String(length=50), nullable=True),
        sa.Column("estado", sa.String(length=30), nullable=True),
        sa.Column("condiciones", sa.Text(), nullable=True),
        sa.Column("id_modulo", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["id_modulo"], ["modulo.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "operacion",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("nombre_operacion", sa.String(length=100), nullable=True),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("precio", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column("id_maquina", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["id_maquina"], ["maquina.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "rendimiento",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("fecha_hora", sa.DateTime(), nullable=True),
        sa.Column("cantidad_realizada", sa.Integer(), nullable=True),
        sa.Column("cantidad_rechazada", sa.Integer(), nullable=True),
        sa.Column("hora_inicio", sa.Time(), nullable=True),
        sa.Column("hora_fin", sa.Time(), nullable=True),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("id_maquina", sa.Integer(), nullable=True),
        sa.Column("id_operario", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["id_maquina"], ["maquina.id"]),
        sa.ForeignKeyConstraint(["id_operario"], ["operario.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "reporte_maquinaria",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id_maquina", sa.Integer(), nullable=True),
        sa.Column("descripcion", sa.String(length=50), nullable=True),
        sa.Column("observaciones", sa.Text(), nullable=True),
        sa.Column("nombre_maquina", sa.String(length=100), nullable=True),
        sa.ForeignKeyConstraint(["id_maquina"], ["maquina.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "control_calidad",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("fecha_revision", sa.Date(), nullable=True),
        sa.Column("cantidad_revisada", sa.Integer(), nullable=True),
        sa.Column("cantidad_rechazada", sa.Integer(), nullable=True),
        sa.Column("observaciones", sa.Text(), nullable=True),
        sa.Column("id_lote", sa.Integer(), nullable=True),
        sa.Column("id_operacion", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["id_lote"], ["lote_produccion.id"]),
        sa.ForeignKeyConstraint(["id_operacion"], ["operacion.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "produccion",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("fecha_inicio", sa.Date(), nullable=True),
        sa.Column("fecha_fin", sa.Date(), nullable=True),
        sa.Column("cantidad_realizada", sa.Integer(), nullable=True),
        sa.Column("cantidad_rechazada", sa.Integer(), nullable=True),
        sa.Column("estado", sa.String(length=30), nullable=True),
        sa.Column("pago_calculado", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column("id_lote", sa.Integer(), nullable=True),
        sa.Column("id_operario", sa.Integer(), nullable=True),
        sa.Column("id_operacion", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["id_lote"], ["lote_produccion.id"]),
        sa.ForeignKeyConstraint(["id_operario"], ["operario.id"]),
        sa.ForeignKeyConstraint(["id_operacion"], ["operacion.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "defecto",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("nombre_defecto", sa.String(length=100), nullable=True),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("tipo_defecto", sa.String(length=30), nullable=True),
        sa.Column("arreglo", sa.Text(), nullable=True),
        sa.Column("id_control", sa.Integer(), nullable=True),
        sa.Column("id_lote", sa.Integer(), nullable=True),
        sa.Column("id_supervisor", sa.String(length=20), nullable=True),
        sa.ForeignKeyConstraint(["id_control"], ["control_calidad.id"]),
        sa.ForeignKeyConstraint(["id_lote"], ["lote_produccion.id"]),
        sa.ForeignKeyConstraint(["id_supervisor"], ["personas.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_table(
        "tareas",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("id_operario", sa.Integer(), nullable=True),
        sa.Column("titulo", sa.String(length=100), nullable=True),
        sa.Column("descripcion", sa.Text(), nullable=True),
        sa.Column("estado", sa.String(length=30), nullable=True),
        sa.Column("fecha_asignacion", sa.Date(), nullable=True),
        sa.Column("fecha_limite", sa.Date(), nullable=True),
        sa.Column("id_operacion", sa.Integer(), nullable=True),
        sa.Column("id_lote", sa.Integer(), nullable=True),
        sa.Column("cantidad_planificada", sa.Integer(), nullable=True),
        sa.Column("fecha_inicio", sa.Date(), nullable=True),
        sa.Column("fecha_finalizacion", sa.Date(), nullable=True),
        sa.Column("id_produccion", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(["id_operario"], ["operario.id"]),
        sa.ForeignKeyConstraint(["id_operacion"], ["operacion.id"]),
        sa.ForeignKeyConstraint(["id_lote"], ["lote_produccion.id"]),
        sa.ForeignKeyConstraint(["id_produccion"], ["produccion.id"]),
        sa.PrimaryKeyConstraint("id"),
    )


def downgrade() -> None:
    op.drop_table("tareas")
    op.drop_table("defecto")
    op.drop_table("produccion")
    op.drop_table("control_calidad")
    op.drop_table("reporte_maquinaria")
    op.drop_table("rendimiento")
    op.drop_table("operacion")
    op.drop_table("maquina")
    op.drop_table("recepcion")
    op.drop_table("modulo")
    op.drop_table("lote_produccion")
    op.drop_table("tiempo")
    op.drop_table("personas")
    op.drop_table("pagos")
    op.drop_table("horarios")
    op.drop_table("dias_libres")
    op.drop_table("tipo_documento")
    op.drop_table("rol")
    op.drop_table("referencia_pantalon")
    op.drop_table("operario")
    op.drop_table("empresa_contratante")
