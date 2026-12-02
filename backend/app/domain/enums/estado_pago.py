from enum import Enum


class EstadoPago(str, Enum):
    """Estados de un pago (E-04, RF-04.3). Se guardan en `pagos.estado`."""

    PENDIENTE = "Pendiente"
    PAGADO = "Pagado"
    ANULADO = "Anulado"


class MetodoPago(str, Enum):
    """Métodos de pago aceptados (`pagos.metodo`)."""

    EFECTIVO = "Efectivo"
    TRANSFERENCIA = "Transferencia"
    CONSIGNACION = "Consignación"
    OTRO = "Otro"
