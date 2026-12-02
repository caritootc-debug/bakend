"""Reglas puras de la jornada laboral (E-01, RN-03). No dependen de la base de datos."""

from datetime import date, datetime, time
from typing import Any

from app.core.exceptions import BusinessRuleError
from app.domain.enums.movimiento_jornada import EstadoJornada, MovimientoJornada

CAMPOS_ORDEN = ("hora_entrada", "inicio_descanso", "fin_descanso", "hora_salida")
ETIQUETAS = {
    "hora_entrada": "la entrada",
    "inicio_descanso": "el inicio del descanso",
    "fin_descanso": "el fin del descanso",
    "hora_salida": "la salida",
}


def validar_secuencia(registro: dict[str, Any]) -> None:
    """
    Valida una jornada completa (también las correcciones manuales):

    - no puede haber un movimiento posterior sin los anteriores que lo habilitan
      (descanso sin entrada, fin de descanso sin inicio, salida sin entrada);
    - un descanso abierto (inicio sin fin) impide la salida;
    - las horas deben ir en orden estrictamente creciente.
    """

    entrada = registro.get("hora_entrada")
    inicio = registro.get("inicio_descanso")
    fin = registro.get("fin_descanso")
    salida = registro.get("hora_salida")

    if inicio is not None and entrada is None:
        raise BusinessRuleError("No puede haber descanso sin una hora de entrada.")
    if fin is not None and inicio is None:
        raise BusinessRuleError("No puede haber fin de descanso sin inicio de descanso.")
    if salida is not None and entrada is None:
        raise BusinessRuleError("No puede haber salida sin una hora de entrada.")
    if salida is not None and inicio is not None and fin is None:
        raise BusinessRuleError("Debes registrar el fin del descanso antes de la salida.")

    anterior: time | None = None
    anterior_campo: str | None = None

    for campo in CAMPOS_ORDEN:
        valor = registro.get(campo)

        if valor is None:
            continue

        if anterior is not None and valor <= anterior:
            raise BusinessRuleError(
                f"{ETIQUETAS[campo].capitalize()} debe ser posterior a {ETIQUETAS[anterior_campo]}."
            )

        anterior, anterior_campo = valor, campo


def estado_de_jornada(registro: dict[str, Any]) -> str | None:
    """Estado coherente con los movimientos presentes."""

    if registro.get("hora_entrada") is None:
        return None
    if registro.get("hora_salida") is not None:
        return EstadoJornada.FINALIZADA.value
    if registro.get("inicio_descanso") is not None and registro.get("fin_descanso") is None:
        return EstadoJornada.EN_DESCANSO.value
    return EstadoJornada.EN_JORNADA.value


def siguiente_movimiento(registro: dict[str, Any] | None) -> list[str]:
    """Movimientos que el operario puede registrar ahora (lista vacía si la jornada terminó)."""

    if registro is None or registro.get("hora_entrada") is None:
        return [MovimientoJornada.ENTRADA.value]
    if registro.get("hora_salida") is not None:
        return []
    if registro.get("inicio_descanso") is not None and registro.get("fin_descanso") is None:
        return [MovimientoJornada.FIN_DESCANSO.value]

    opciones = []
    if registro.get("inicio_descanso") is None:
        opciones.append(MovimientoJornada.INICIO_DESCANSO.value)
    opciones.append(MovimientoJornada.SALIDA.value)
    return opciones


def _segundos(valor: time) -> int:
    return valor.hour * 3600 + valor.minute * 60 + valor.second


def horas_trabajadas(registro: dict[str, Any]) -> float | None:
    """Horas efectivas = (salida - entrada) - descanso. None si la jornada no ha terminado."""

    entrada = registro.get("hora_entrada")
    salida = registro.get("hora_salida")

    if entrada is None or salida is None:
        return None

    total = _segundos(salida) - _segundos(entrada)
    inicio = registro.get("inicio_descanso")
    fin = registro.get("fin_descanso")

    if inicio is not None and fin is not None:
        total -= _segundos(fin) - _segundos(inicio)

    return round(max(total, 0) / 3600, 2)


def ahora_local() -> tuple[date, time]:
    ahora = datetime.now()
    return ahora.date(), ahora.time().replace(microsecond=0)
