from enum import Enum


class EstadoTarea(str, Enum):
    """Estados de una tarea (E-03, RN-04). Son las 4 columnas del tablero Kanban."""

    PENDIENTE = "Pendiente"
    EN_PROCESO = "En Proceso"
    EN_ESPERA = "En Espera"
    FINALIZADA = "Finalizada"
