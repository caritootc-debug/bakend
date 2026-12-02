from enum import Enum


class EstadoProduccion(str, Enum):
    """Estados de un registro de producción (E-04). Coinciden con las opciones del frontend."""

    EN_PROCESO = "En proceso"
    FINALIZADA = "Finalizada"
    PAGADA = "Pagada"
