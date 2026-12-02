from enum import Enum


class MovimientoJornada(str, Enum):
    """Movimientos de la jornada laboral (E-01, RN-03)."""

    ENTRADA = "entrada"
    INICIO_DESCANSO = "inicio_descanso"
    FIN_DESCANSO = "fin_descanso"
    SALIDA = "salida"


class EstadoJornada(str, Enum):
    """Valores que toma `tiempo.estado` según el último movimiento registrado."""

    EN_JORNADA = "En jornada"
    EN_DESCANSO = "En descanso"
    FINALIZADA = "Finalizada"
