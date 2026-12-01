from enum import Enum


class TipoSolicitud(str, Enum):
    """Tipos de solicitud del empleado (E-07, RN-03). Se guardan en `dias_libres.tipo`."""

    PERMISO = "Permiso"
    VACACIONES = "Vacaciones"
    DIA_LIBRE = "Día libre"


class EstadoSolicitud(str, Enum):
    """Estados de una solicitud (E-07, RN-04). Se guardan en `dias_libres.estado`."""

    PENDIENTE = "Pendiente"
    APROBADA = "Aprobada"
    RECHAZADA = "Rechazada"
