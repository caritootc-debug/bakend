"""Modelos ORM de NOVARO'S (21 tablas del DER + user_sessions de autenticación).

Se importan en orden de dependencias para que Alembic registre todas las tablas
en Base.metadata antes de generar migraciones."""

from app.models.rol import Rol
from app.models.tipo_documento import TipoDocumento
from app.models.personas import Personas
from app.models.operario import Operario
from app.models.empresa_contratante import EmpresaContratante
from app.models.referencia_pantalon import ReferenciaPantalon
from app.models.modulo import Modulo
from app.models.maquina import Maquina
from app.models.operacion import Operacion
from app.models.lote_produccion import LoteProduccion
from app.models.recepcion import Recepcion
from app.models.horarios import Horarios
from app.models.dias_libres import DiasLibres
from app.models.tiempo import Tiempo
from app.models.produccion import Produccion
from app.models.pagos import Pagos
from app.models.tareas import Tareas
from app.models.rendimiento import Rendimiento
from app.models.reporte_maquinaria import ReporteMaquinaria
from app.models.control_calidad import ControlCalidad
from app.models.defecto import Defecto
from app.models.user_session import UserSession

__all__ = [
    "Rol",
    "TipoDocumento",
    "Personas",
    "Operario",
    "EmpresaContratante",
    "ReferenciaPantalon",
    "Modulo",
    "Maquina",
    "Operacion",
    "LoteProduccion",
    "Recepcion",
    "Horarios",
    "DiasLibres",
    "Tiempo",
    "Produccion",
    "Pagos",
    "Tareas",
    "Rendimiento",
    "ReporteMaquinaria",
    "ControlCalidad",
    "Defecto",
    "UserSession",
]
