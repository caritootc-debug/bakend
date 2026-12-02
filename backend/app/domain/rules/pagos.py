"""Reglas puras de producción propia y pagos (E-04, RF-04.2 y RF-04.3)."""

from decimal import ROUND_HALF_UP, Decimal

from app.core.exceptions import BusinessRuleError, ConflictError
from app.domain.enums.estado_pago import EstadoPago

DOS_DECIMALES = Decimal("0.01")


def a_dinero(valor: Decimal | int | float | str | None) -> Decimal:
    return Decimal(str(valor or 0)).quantize(DOS_DECIMALES, rounding=ROUND_HALF_UP)


def validar_cantidades(realizada: int | None, rechazada: int | None) -> None:
    """Las prendas rechazadas no pueden superar las realizadas."""

    if realizada is not None and rechazada is not None and rechazada > realizada:
        raise BusinessRuleError(
            "La cantidad rechazada no puede ser mayor que la cantidad realizada."
        )


def prendas_pagables(realizada: int | None, rechazada: int | None) -> int:
    """Solo se pagan las prendas aprobadas: realizadas - rechazadas."""

    return max((realizada or 0) - (rechazada or 0), 0)


def calcular_pago(
    realizada: int | None,
    rechazada: int | None,
    precio_operacion: Decimal | int | float | str | None,
) -> Decimal:
    """RF-04.1/04.2: pago = (realizadas - rechazadas) x precio de la operación."""

    return a_dinero(Decimal(prendas_pagables(realizada, rechazada)) * Decimal(str(precio_operacion or 0)))


def calcular_rendimiento(realizada: int, rechazada: int) -> Decimal:
    """RF-04.3: porcentaje de prendas aprobadas (0 a 100, 2 decimales)."""

    if realizada <= 0:
        return Decimal("0.00")

    return a_dinero(Decimal(prendas_pagables(realizada, rechazada)) * 100 / Decimal(realizada))


# Pendiente puede pagarse o anularse; Pagado y Anulado son finales.
TRANSICIONES_PAGO: dict[str, frozenset[str]] = {
    EstadoPago.PENDIENTE.value: frozenset({EstadoPago.PAGADO.value, EstadoPago.ANULADO.value}),
    EstadoPago.PAGADO.value: frozenset(),
    EstadoPago.ANULADO.value: frozenset(),
}


def validar_transicion_pago(actual: str | None, nuevo: str) -> None:
    estado_actual = actual or EstadoPago.PENDIENTE.value

    if nuevo == estado_actual:
        raise ConflictError(f"El pago ya está en estado '{nuevo}'.")

    if nuevo not in TRANSICIONES_PAGO.get(estado_actual, frozenset()):
        raise ConflictError(
            f"Un pago '{estado_actual}' no puede pasar a '{nuevo}'."
            if TRANSICIONES_PAGO.get(estado_actual)
            else f"Un pago '{estado_actual}' ya no admite cambios de estado."
        )
