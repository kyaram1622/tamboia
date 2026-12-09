"""Pruebas del límite de intentos fallidos de autenticación."""
import pytest
from fastapi import HTTPException

from api.login_rate_limit import LoginAttemptLimiter


def test_bloquea_despues_de_cinco_intentos_fallidos():
    limiter = LoginAttemptLimiter(max_attempts=5, window_seconds=900)
    key = limiter.build_key("192.0.2.10", "analyst")
    for _ in range(5):
        limiter.check(key)
        limiter.record_failure(key)
    with pytest.raises(HTTPException) as error:
        limiter.check(key)
    assert error.value.status_code == 429
    assert int(error.value.headers["Retry-After"]) > 0


def test_limite_es_independiente_por_ip_y_cuenta():
    limiter = LoginAttemptLimiter(max_attempts=1, window_seconds=900)
    first = limiter.build_key("192.0.2.10", "analyst")
    other_ip = limiter.build_key("192.0.2.11", "analyst")
    other_account = limiter.build_key("192.0.2.10", "admin")
    limiter.record_failure(first)
    limiter.check(other_ip)
    limiter.check(other_account)
    with pytest.raises(HTTPException):
        limiter.check(first)


def test_nombres_de_usuario_no_distinguen_mayusculas():
    limiter = LoginAttemptLimiter()
    assert limiter.build_key("192.0.2.10", "Analyst") == limiter.build_key("192.0.2.10", "analyst")


def test_autenticacion_correcta_limpia_intentos_previos():
    limiter = LoginAttemptLimiter(max_attempts=1, window_seconds=900)
    key = limiter.build_key("192.0.2.10", "analyst")
    limiter.record_failure(key)
    limiter.reset(key)
    limiter.check(key)


def test_intentos_expiran_despues_de_la_ventana(monkeypatch):
    limiter = LoginAttemptLimiter(max_attempts=1, window_seconds=60)
    key = limiter.build_key("192.0.2.10", "analyst")
    clock = {"now": 100.0}
    monkeypatch.setattr("api.login_rate_limit.monotonic", lambda: clock["now"])
    limiter.record_failure(key)
    clock["now"] = 161.0
    limiter.check(key)
