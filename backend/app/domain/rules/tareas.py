"""Reglas puras del flujo de tareas (E-03, RN-04). No dependen de la base de datos."""

from datetime import date

from app.core.exceptions import BusinessRuleError
from app.domain.enums.estado_tarea import EstadoTarea

P, EP, EE, F = (
    EstadoTarea.PENDIENTE.value,
    EstadoTarea.EN_PROCESO.value,
    EstadoTarea.EN_ESPERA.value,
    EstadoTarea.FINALIZADA.value,
)

# Flujo normal (lo puede recorrer el operario dueño de la tarea).
TRANSICIONES_OPERARIO: dict[str, frozenset[str]] = {
    P: frozenset({EP}),
    EP: frozenset({EE, F}),
    EE: frozenset({EP}),
    F: frozenset(),  # una tarea finalizada solo la puede reabrir la administración
}

# Administración / supervisión: además del flujo normal, pueden devolver o reabrir.
TRANSICIONES_STAFF: dict[str, frozenset[str]] = {
    P: frozenset({EP, EE}),
    EP: frozenset({P, EE, F}),
    EE: frozenset({P, EP, F}),
    F: frozenset({EP}),
}


def transiciones_permitidas(actual: str | None, es_staff: bool) -> frozenset[str]:
    tabla = TRANSICIONES_STAFF if es_staff else TRANSICIONES_OPERARIO
    return tabla.get(actual or P, frozenset())


def validar_transicion(actual: str | None, nuevo: str, es_staff: bool) -> None:
    """Lanza 422 si el cambio de estado no está permitido."""

    estado_actual = actual or P

    if nuevo == estado_actual:
        raise BusinessRuleError(f"La tarea ya está en estado '{nuevo}'.")

    if nuevo not in transiciones_permitidas(estado_actual, es_staff):
        permitidas = sorted(transiciones_permitidas(estado_actual, es_staff))
        detalle = ", ".join(permitidas) if permitidas else "ninguno (solo administración puede reabrirla)"
        raise BusinessRuleError(
            f"No se puede pasar una tarea de '{estado_actual}' a '{nuevo}'. "
            f"Estados permitidos desde '{estado_actual}': {detalle}."
        )


def fechas_por_estado(
    estado: str, fecha_inicio: date | None, hoy: date | None = None
) -> dict[str, date | None]:
    """RN-06: fechas de inicio y finalización que corresponden al nuevo estado."""

    hoy = hoy or date.today()
    cambios: dict[str, date | None] = {}

    if estado in (EstadoTarea.EN_PROCESO.value, EstadoTarea.FINALIZADA.value) and fecha_inicio is None:
        cambios["fecha_inicio"] = hoy

    cambios["fecha_finalizacion"] = hoy if estado == EstadoTarea.FINALIZADA.value else None
    return cambios
