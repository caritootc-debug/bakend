"""Servicio de produccion. RF-04.1 administrar producción, RF-04.2 producción propia y base de RF-04.3."""

from datetime import date
from decimal import Decimal
from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.domain.enums.estado_produccion import EstadoProduccion
from app.domain.rules.pagos import (
    a_dinero,
    calcular_pago,
    calcular_rendimiento,
    prendas_pagables,
    validar_cantidades,
)
from app.domain.utils.estado_utils import es_estado_activo
from app.models.lote_produccion import LoteProduccion
from app.models.operacion import Operacion
from app.models.operario import Operario
from app.models.produccion import Produccion
from app.models.tareas import Tareas
from app.services.crud_base import CRUDService


def _validar_fechas(valores: dict[str, Any]) -> None:
    fecha_inicio = valores.get("fecha_inicio")
    fecha_fin = valores.get("fecha_fin")
    if fecha_inicio is not None and fecha_fin is not None and fecha_fin < fecha_inicio:
        raise BusinessRuleError("La fecha de fin no puede ser anterior a la de inicio.")


def _validar_registro(valores: dict[str, Any]) -> None:
    _validar_fechas(valores)
    validar_cantidades(valores.get("cantidad_realizada"), valores.get("cantidad_rechazada"))


produccion_service = CRUDService(
    model=Produccion,
    nombre="el registro de producción",
    fk_checks=[
        ("id_lote", LoteProduccion, "el lote"),
        ("id_operario", Operario, "el operario"),
        ("id_operacion", Operacion, "la operación"),
    ],
    required_fields=["id_operario", "id_operacion", "id_lote", "fecha_inicio", "cantidad_realizada"],
    extra_validation=_validar_registro,
    dependents=[(Tareas, "id_produccion", "tareas")],
)


# ---------------------------------------------------------------- consultas
def listar_produccion(
    db: Session,
    skip: int = 0,
    limit: int = 100,
    id_operario: int | None = None,
    id_lote: int | None = None,
    id_operacion: int | None = None,
    estado: str | None = None,
    desde: date | None = None,
    hasta: date | None = None,
) -> list[Produccion]:
    """RF-04.1 (administración) y RF-04.2 (con id_operario del usuario autenticado)."""

    stmt = select(Produccion)

    for campo, valor in (
        ("id_operario", id_operario),
        ("id_lote", id_lote),
        ("id_operacion", id_operacion),
        ("estado", estado),
    ):
        if valor is not None:
            stmt = stmt.where(getattr(Produccion, campo) == valor)

    if desde is not None:
        stmt = stmt.where(Produccion.fecha_inicio >= desde)

    if hasta is not None:
        stmt = stmt.where(Produccion.fecha_inicio <= hasta)

    stmt = stmt.order_by(Produccion.fecha_inicio.desc(), Produccion.id.desc()).offset(skip).limit(limit)
    return list(db.scalars(stmt))


def obtener_produccion(db: Session, produccion_id: int) -> Produccion:
    return produccion_service.obtener(db, produccion_id)


def obtener_produccion_de_operario(db: Session, produccion_id: int, id_operario: int) -> Produccion:
    registro = db.get(Produccion, produccion_id)

    # RNF-03: un registro ajeno se responde como "no encontrado".
    if registro is None or registro.id_operario != id_operario:
        raise NotFoundError("No se encontró el registro de producción solicitado.")

    return registro


# ---------------------------------------------------------------- escritura
def _exigir_operario_activo(db: Session, id_operario: int) -> None:
    operario = db.get(Operario, id_operario)

    if operario is not None and not es_estado_activo(operario.estado):
        raise BusinessRuleError("El operario está inactivo: no se le puede registrar producción.")


def _precio(db: Session, id_operacion: int | None) -> Decimal | None:
    operacion = db.get(Operacion, id_operacion) if id_operacion is not None else None
    return operacion.precio if operacion is not None else None


def crear_produccion(db: Session, data) -> Produccion:
    valores = data.model_dump()

    # Los FK (lote, operario, operación) se validan dentro del CRUD; aquí se exige operario activo.
    _exigir_operario_activo(db, valores["id_operario"])

    if valores.get("pago_calculado") is None:
        valores["pago_calculado"] = calcular_pago(
            valores["cantidad_realizada"], valores["cantidad_rechazada"], _precio(db, valores["id_operacion"])
        )

    return produccion_service.crear(db, valores)


def registrar_produccion_propia(db: Session, operario: Operario, data) -> Produccion:
    """RF-04.2: el operario autenticado registra su propia producción."""

    if not es_estado_activo(operario.estado):
        raise BusinessRuleError("Tu usuario de operario está inactivo.")

    valores = data.model_dump()
    valores["id_operario"] = operario.id
    valores["estado"] = EstadoProduccion.EN_PROCESO.value
    valores["fecha_inicio"] = valores.get("fecha_inicio") or date.today()
    valores["pago_calculado"] = calcular_pago(
        valores["cantidad_realizada"], valores["cantidad_rechazada"], _precio(db, valores["id_operacion"])
    )
    return produccion_service.crear(db, valores)


def actualizar_produccion(db: Session, produccion_id: int, data) -> Produccion:
    registro = produccion_service.obtener(db, produccion_id)
    cambios = data.model_dump(exclude_unset=True)

    if registro.estado == EstadoProduccion.PAGADA.value or registro.id_pago is not None:
        raise ConflictError(
            "El registro ya está liquidado en un pago y no se puede modificar. "
            "Anula el pago asociado para liberarlo."
        )

    if cambios.get("id_operario") is not None:
        _exigir_operario_activo(db, cambios["id_operario"])

    # Si cambian las cantidades o la operación y no se fija el pago a mano, se recalcula.
    if "pago_calculado" not in cambios and any(
        campo in cambios for campo in ("cantidad_realizada", "cantidad_rechazada", "id_operacion")
    ):
        realizada = cambios.get("cantidad_realizada", registro.cantidad_realizada)
        rechazada = cambios.get("cantidad_rechazada", registro.cantidad_rechazada)
        id_operacion = cambios.get("id_operacion", registro.id_operacion)
        validar_cantidades(realizada, rechazada)
        cambios["pago_calculado"] = calcular_pago(realizada, rechazada, _precio(db, id_operacion))

    return produccion_service.actualizar(db, produccion_id, cambios)


def eliminar_produccion(db: Session, produccion_id: int) -> None:
    registro = produccion_service.obtener(db, produccion_id)

    if registro.estado == EstadoProduccion.PAGADA.value or registro.id_pago is not None:
        raise ConflictError("No se puede eliminar un registro de producción ya liquidado en un pago.")

    produccion_service.eliminar(db, produccion_id)


# ---------------------------------------------------------------- resumen / cálculo
def resumen_operario(
    db: Session,
    id_operario: int,
    desde: date | None = None,
    hasta: date | None = None,
    solo_sin_liquidar: bool = True,
) -> dict[str, Any]:
    """
    Totales de producción de un operario (base de RF-04.3).

    Por defecto solo cuenta lo `Finalizada` y todavía sin liquidar (sin pago asociado):
    es lo que está listo para pagarse.
    """

    if db.get(Operario, id_operario) is None:
        raise NotFoundError("No se encontró el operario solicitado.")

    filas = filas_pagables(db, id_operario, desde, hasta, solo_sin_liquidar)

    realizadas = sum(f.cantidad_realizada or 0 for f in filas)
    rechazadas = sum(f.cantidad_rechazada or 0 for f in filas)
    total = sum((a_dinero(f.pago_calculado) for f in filas), Decimal("0.00"))

    return {
        "id_operario": id_operario,
        "desde": desde,
        "hasta": hasta,
        "registros": len(filas),
        "prendas_realizadas": realizadas,
        "prendas_rechazadas": rechazadas,
        "prendas_pagables": prendas_pagables(realizadas, rechazadas),
        "rendimiento": float(calcular_rendimiento(realizadas, rechazadas)),
        "total_calculado": a_dinero(total),
    }


def filas_pagables(
    db: Session,
    id_operario: int,
    desde: date | None,
    hasta: date | None,
    solo_sin_liquidar: bool = True,
) -> list[Produccion]:
    stmt = select(Produccion).where(Produccion.id_operario == id_operario)

    if solo_sin_liquidar:
        stmt = stmt.where(
            Produccion.id_pago.is_(None),
            func.lower(Produccion.estado) == EstadoProduccion.FINALIZADA.value.lower(),
        )

    if desde is not None:
        stmt = stmt.where(Produccion.fecha_inicio >= desde)

    if hasta is not None:
        stmt = stmt.where(Produccion.fecha_inicio <= hasta)

    return list(db.scalars(stmt.order_by(Produccion.fecha_inicio, Produccion.id)))
