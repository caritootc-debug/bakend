"""E-01: secuencia y cálculo de la jornada (reglas puras)."""

from datetime import time

import pytest

from app.core.exceptions import BusinessRuleError
from app.domain.rules.jornada import (
    estado_de_jornada,
    horas_trabajadas,
    siguiente_movimiento,
    validar_secuencia,
)


def jornada(entrada=None, inicio=None, fin=None, salida=None):
    return {"hora_entrada": entrada, "inicio_descanso": inicio, "fin_descanso": fin, "hora_salida": salida}


def test_jornada_completa_valida():
    validar_secuencia(jornada(time(8), time(12), time(13), time(17)))


def test_jornada_parcial_valida():
    validar_secuencia(jornada(time(8)))
    validar_secuencia(jornada(time(8), time(12)))  # descanso abierto


@pytest.mark.parametrize(
    "registro",
    [
        jornada(None, time(12)),  # descanso sin entrada
        jornada(time(8), None, time(13)),  # fin de descanso sin inicio
        jornada(None, None, None, time(17)),  # salida sin entrada
        jornada(time(8), time(12), None, time(17)),  # salida con descanso abierto
        jornada(time(9), time(8)),  # descanso antes de la entrada
        jornada(time(8), time(12), time(11)),  # fin antes del inicio
        jornada(time(8), time(12), time(13), time(12, 30)),  # salida antes del fin del descanso
        jornada(time(8), None, None, time(8)),  # entrada == salida
    ],
)
def test_secuencias_invalidas(registro):
    with pytest.raises(BusinessRuleError):
        validar_secuencia(registro)


def test_horas_trabajadas_descuenta_el_descanso():
    assert horas_trabajadas(jornada(time(8), time(12), time(13), time(17))) == 8.0


def test_horas_trabajadas_sin_descanso():
    assert horas_trabajadas(jornada(time(8), None, None, time(16, 30))) == 8.5


def test_horas_trabajadas_none_si_la_jornada_sigue_abierta():
    assert horas_trabajadas(jornada(time(8))) is None
    assert horas_trabajadas(jornada(time(8), time(12), time(13))) is None


def test_estado_de_jornada():
    assert estado_de_jornada(jornada()) is None
    assert estado_de_jornada(jornada(time(8))) == "En jornada"
    assert estado_de_jornada(jornada(time(8), time(12))) == "En descanso"
    assert estado_de_jornada(jornada(time(8), time(12), time(13))) == "En jornada"
    assert estado_de_jornada(jornada(time(8), time(12), time(13), time(17))) == "Finalizada"


def test_siguiente_movimiento():
    assert siguiente_movimiento(None) == ["entrada"]
    assert siguiente_movimiento(jornada(time(8))) == ["inicio_descanso", "salida"]
    assert siguiente_movimiento(jornada(time(8), time(12))) == ["fin_descanso"]
    assert siguiente_movimiento(jornada(time(8), time(12), time(13))) == ["salida"]
    assert siguiente_movimiento(jornada(time(8), None, None, time(17))) == []
