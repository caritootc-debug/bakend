"""
Servicio CRUD genérico para los catálogos y registros operativos de NOVARO'S.

Cada tabla tiene su propio servicio (app/services/<tabla>_service.py) que crea una
instancia de `CRUDService` indicando qué claves foráneas validar, qué campos deben
ser únicos y, si hace falta, una validación adicional.

Los errores se lanzan como excepciones de negocio (app.core.exceptions) y la capa API
las convierte en respuestas HTTP.
"""

from collections.abc import Callable, Sequence
from typing import Any, Generic, TypeVar

from pydantic import BaseModel
from sqlalchemy import func, inspect, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleError, ConflictError, NotFoundError
from app.infrastructure.database.base import Base

ModelT = TypeVar("ModelT", bound=Base)

# (campo, modelo referenciado, etiqueta para el mensaje; p. ej. "el operario")
ForeignKeyCheck = tuple[str, type[Base], str]

# (modelo dependiente, campo FK en ese modelo, etiqueta en plural; p. ej. "lotes")
DependentCheck = tuple[type[Base], str, str]


def ensure_exists(db: Session, model: type[Base], pk: Any, etiqueta: str) -> None:
    """Verifica que exista el registro referenciado (si `pk` no es None)."""

    if pk is not None and db.get(model, pk) is None:
        raise BusinessRuleError(f"No existe {etiqueta} indicado.")


def normalizar_textos(valores: dict[str, Any]) -> dict[str, Any]:
    """Quita espacios sobrantes de los textos (los vacíos quedan como cadena vacía)."""

    return {
        campo: valor.strip() if isinstance(valor, str) else valor
        for campo, valor in valores.items()
    }


def valores_actuales(obj: Base) -> dict[str, Any]:
    """Valores actuales de las columnas de un objeto ORM, por nombre de atributo."""

    return {
        atributo.key: getattr(obj, atributo.key)
        for atributo in inspect(obj).mapper.column_attrs
    }


class CRUDService(Generic[ModelT]):
    def __init__(
        self,
        model: type[ModelT],
        nombre: str,
        fk_checks: Sequence[ForeignKeyCheck] = (),
        unique_fields: Sequence[str] = (),
        required_fields: Sequence[str] = (),
        extra_validation: Callable[[dict[str, Any]], None] | None = None,
        dependents: Sequence[DependentCheck] = (),
        search_fields: Sequence[str] = (),
    ) -> None:
        self.model = model
        self.nombre = nombre  # con artículo: "el operario", "la máquina"
        self.fk_checks = tuple(fk_checks)
        self.unique_fields = tuple(unique_fields)
        self.required_fields = tuple(required_fields)
        self.extra_validation = extra_validation
        # Avance 50 %: tablas que apuntan a este registro (bloquean el borrado con un mensaje claro)
        self.dependents = tuple(dependents)
        # Avance 50 %: campos de texto sobre los que actúa el filtro `q`
        self.search_fields = tuple(search_fields)

    # ----------------------------------------------------------------- lectura
    def listar(
        self,
        db: Session,
        skip: int = 0,
        limit: int = 100,
        q: str | None = None,
        **filtros: Any,
    ) -> list[ModelT]:
        stmt = select(self.model)

        for campo, valor in filtros.items():
            if valor is not None:
                stmt = stmt.where(getattr(self.model, campo) == valor)

        # Búsqueda de texto libre (sin distinguir mayúsculas) sobre `search_fields`.
        texto = (q or "").strip()
        if texto and self.search_fields:
            patron = f"%{texto.lower()}%"
            stmt = stmt.where(
                or_(
                    *[
                        func.lower(getattr(self.model, campo)).like(patron)
                        for campo in self.search_fields
                    ]
                )
            )

        stmt = stmt.order_by(self.model.id).offset(skip).limit(limit)
        return list(db.scalars(stmt))

    def obtener(self, db: Session, pk: Any) -> ModelT:
        obj = db.get(self.model, pk)

        if obj is None:
            raise NotFoundError(f"No se encontró {self.nombre} solicitado.")

        return obj

    # --------------------------------------------------------------- escritura
    def crear(self, db: Session, data: BaseModel | dict[str, Any]) -> ModelT:
        valores = data.model_dump() if isinstance(data, BaseModel) else dict(data)
        valores = normalizar_textos(valores)

        self._validar(db, valores, completos=valores, pk_actual=None)

        obj = self.model(**valores)
        db.add(obj)
        self._guardar(db)
        db.refresh(obj)
        return obj

    def actualizar(
        self,
        db: Session,
        pk: Any,
        data: BaseModel | dict[str, Any],
    ) -> ModelT:
        obj = self.obtener(db, pk)

        cambios = (
            data.model_dump(exclude_unset=True)
            if isinstance(data, BaseModel)
            else dict(data)
        )
        cambios = normalizar_textos(cambios)

        completos = {**valores_actuales(obj), **cambios}
        self._validar(db, cambios, completos=completos, pk_actual=pk)

        for campo, valor in cambios.items():
            setattr(obj, campo, valor)

        self._guardar(db)
        db.refresh(obj)
        return obj

    def eliminar(self, db: Session, pk: Any) -> None:
        obj = self.obtener(db, pk)
        self.verificar_dependientes(db, pk)

        try:
            db.delete(obj)
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise ConflictError(
                f"No se puede eliminar {self.nombre}: tiene registros relacionados."
            ) from exc

    def verificar_dependientes(self, db: Session, pk: Any) -> None:
        """409 con mensaje claro si otras tablas todavía apuntan a este registro."""

        for modelo, campo, etiqueta in self.dependents:
            total = db.scalar(
                select(func.count()).select_from(modelo).where(getattr(modelo, campo) == pk)
            )

            if total:
                raise ConflictError(
                    f"No se puede eliminar {self.nombre}: tiene {total} {etiqueta} asociados."
                )

    # --------------------------------------------------------------- internos
    def _validar(
        self,
        db: Session,
        cambios: dict[str, Any],
        completos: dict[str, Any],
        pk_actual: Any,
    ) -> None:
        # Campos obligatorios: una actualización parcial no puede dejarlos en blanco (null).
        for campo in self.required_fields:
            if campo in cambios and (cambios[campo] is None or cambios[campo] == ""):
                raise BusinessRuleError(f"El campo '{campo}' no puede quedar vacío.")

        # Claves foráneas: solo se comprueban las que vienen en la solicitud.
        for campo, modelo, etiqueta in self.fk_checks:
            if campo in cambios:
                ensure_exists(db, modelo, cambios[campo], etiqueta)

        # Unicidad a nivel de servicio (el DER no declara restricciones UNIQUE).
        for campo in self.unique_fields:
            valor = cambios.get(campo)

            if valor is None:
                continue

            existente = db.scalar(
                select(self.model).where(getattr(self.model, campo) == valor)
            )

            if existente is not None and existente.id != pk_actual:
                raise ConflictError(
                    f"Ya existe un registro con el mismo valor de '{campo}'."
                )

        if self.extra_validation is not None:
            self.extra_validation(completos)

    @staticmethod
    def _guardar(db: Session) -> None:
        try:
            db.commit()
        except IntegrityError as exc:
            db.rollback()
            raise ConflictError(
                "No se pudo guardar: hay datos duplicados o referencias inválidas."
            ) from exc
