"""Rutas de producción: RF-04.1 (administración), RF-04.2 (producción propia) y resumen base de RF-04.3."""

from datetime import date

from fastapi import APIRouter, Depends, Query, Response, status
from sqlalchemy.orm import Session

from app.api.dependencies import get_current_operario, get_current_staff
from app.domain.enums.estado_produccion import EstadoProduccion
from app.infrastructure.database.session import get_db
from app.models.operario import Operario
from app.models.personas import Personas
from app.schemas.produccion import (
    ProduccionCreate,
    ProduccionPropiaCreate,
    ProduccionResponse,
    ProduccionUpdate,
    ResumenProduccionResponse,
)
from app.services import produccion_service as svc

router = APIRouter(prefix="/produccion", tags=["Producción (RF-04.1 / RF-04.2)"])


# ------------------------------------------------------------- producción propia (RF-04.2)
@router.get("/mis-registros", response_model=list[ProduccionResponse])
def mis_registros(
    desde: date | None = None,
    hasta: date | None = None,
    estado: EstadoProduccion | None = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: Session = Depends(get_db),
    operario: Operario = Depends(get_current_operario),
):
    """RF-04.2: producción del operario autenticado (siempre filtrada por su id_operario)."""

    return svc.listar_produccion(
        db,
        skip,
        limit,
        id_operario=operario.id,
        estado=estado.value if estado else None,
        desde=desde,
        hasta=hasta,
    )


@router.post("/mis-registros", response_model=ProduccionResponse, status_code=status.HTTP_201_CREATED)
def registrar_mi_produccion(
    data: ProduccionPropiaCreate,
    db: Session = Depends(get_db),
    operario: Operario = Depends(get_current_operario),
):
    """RF-04.2: el operario registra su propia producción; el pago se calcula solo."""

    return svc.registrar_produccion_propia(db, operario, data)


@router.get("/mis-registros/{produccion_id}", response_model=ProduccionResponse)
def obtener_mi_registro(
    produccion_id: int,
    db: Session = Depends(get_db),
    operario: Operario = Depends(get_current_operario),
):
    """RF-04.2: detalle de un registro propio (uno ajeno responde 404)."""

    return svc.obtener_produccion_de_operario(db, produccion_id, operario.id)


@router.get("/mi-resumen", response_model=ResumenProduccionResponse)
def mi_resumen(
    desde: date | None = None,
    hasta: date | None = None,
    db: Session = Depends(get_db),
    operario: Operario = Depends(get_current_operario),
):
    """RF-04.2: lo que el operario lleva producido y listo para liquidar (Finalizada, sin pago)."""

    return svc.resumen_operario(db, operario.id, desde, hasta)


# ------------------------------------------------------------- administración (RF-04.1)
@router.get("/resumen", response_model=ResumenProduccionResponse)
def resumen_de_operario(
    id_operario: int,
    desde: date | None = None,
    hasta: date | None = None,
    incluir_liquidada: bool = False,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """RF-04.3 (base): totales y total calculado de un operario en un periodo."""

    return svc.resumen_operario(db, id_operario, desde, hasta, solo_sin_liquidar=not incluir_liquidada)


@router.get("", response_model=list[ProduccionResponse])
def listar_produccion(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    id_operario: int | None = None,
    id_lote: int | None = None,
    id_operacion: int | None = None,
    estado: str | None = None,
    desde: date | None = Query(None, description="fecha_inicio desde (incluida)."),
    hasta: date | None = Query(None, description="fecha_inicio hasta (incluida)."),
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Lista registros (paginado; filtros por operario, lote, operación, estado y fechas)."""

    return svc.listar_produccion(db, skip, limit, id_operario, id_lote, id_operacion, estado, desde, hasta)


@router.post("", response_model=ProduccionResponse, status_code=status.HTTP_201_CREATED)
def crear_produccion(
    data: ProduccionCreate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Registra producción (si no se envía el pago, se calcula con el precio de la operación)."""

    return svc.crear_produccion(db, data)


@router.get("/{produccion_id}", response_model=ProduccionResponse)
def obtener_produccion(
    produccion_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Consulta un registro de producción por su identificador."""

    return svc.obtener_produccion(db, produccion_id)


@router.put("/{produccion_id}", response_model=ProduccionResponse)
def actualizar_produccion(
    produccion_id: int,
    data: ProduccionUpdate,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Actualiza los campos enviados (recalcula el pago si cambian cantidades u operación)."""

    return svc.actualizar_produccion(db, produccion_id, data)


@router.delete("/{produccion_id}", status_code=status.HTTP_204_NO_CONTENT)
def eliminar_produccion(
    produccion_id: int,
    db: Session = Depends(get_db),
    _: Personas = Depends(get_current_staff),
):
    """Elimina un registro (409 si está liquidado en un pago o tiene tareas asociadas)."""

    svc.eliminar_produccion(db, produccion_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
