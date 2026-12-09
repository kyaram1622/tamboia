"""Pruebas del límite de intentos fallidos de autenticación."""

import pytest
from fastapi import HTTPException

from api.login_rate_limit import LoginAttemptLimiter


def test_bloquea_despues_de_cinco_intentos_fallidos():
    limiter = LoginAttemptLimiter(max_attempts=5, window_seconds=900)

    for _ in range(5):
        limiter.check("192.0.2.10")
        limiter.record_failure("192.0.2.10")

    with pytest.raises(HTTPException) as error:
        limiter.check("192.0.2.10")

    assert error.value.status_code == 429
    assert int(error.value.headers["Retry-After"]) > 0


def test_limite_es_independiente_por_direccion_ip():
    limiter = LoginAttemptLimiter(max_attempts=1, window_seconds=900)
    limiter.record_failure("192.0.2.10")

    limiter.check("192.0.2.11")


def test_autenticacion_correcta_limpia_intentos_previos():
    limiter = LoginAttemptLimiter(max_attempts=1, window_seconds=900)
    limiter.record_failure("192.0.2.10")
    limiter.reset("192.0.2.10")

    limiter.check("192.0.2.10")


def test_intentos_expiran_despues_de_la_ventana(monkeypatch):
    limiter = LoginAttemptLimiter(max_attempts=1, window_seconds=60)
    clock = {"now": 100.0}
    monkeypatch.setattr("api.login_rate_limit.monotonic", lambda: clock["now"])
    limiter.record_failure("192.0.2.10")

    clock["now"] = 161.0
    limiter.check("192.0.2.10")
