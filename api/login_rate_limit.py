"""Limitador básico de intentos fallidos de inicio de sesión.

El estado vive en memoria del proceso. Para despliegues con varias instancias
debe sustituirse por un almacén compartido, como Redis.
"""
from collections import defaultdict, deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException, status


class LoginAttemptLimiter:
    """Bloquea temporalmente una combinación de IP y cuenta."""

    def __init__(self, max_attempts: int = 5, window_seconds: int = 900):
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._attempts: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    @staticmethod
    def build_key(client_ip: str, username: str) -> str:
        """Genera una clave estable por IP y nombre de usuario."""
        return f"{client_ip}:{username.strip().casefold()}"

    def _prune(self, attempt_key: str, now: float) -> deque[float]:
        attempts = self._attempts[attempt_key]
        while attempts and now - attempts[0] >= self.window_seconds:
            attempts.popleft()
        return attempts

    def check(self, attempt_key: str) -> None:
        now = monotonic()
        with self._lock:
            attempts = self._prune(attempt_key, now)
            if len(attempts) >= self.max_attempts:
                retry_after = max(1, int(self.window_seconds - (now - attempts[0])))
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Demasiados intentos fallidos. Inténtalo más tarde.",
                    headers={"Retry-After": str(retry_after)},
                )

    def record_failure(self, attempt_key: str) -> None:
        now = monotonic()
        with self._lock:
            self._prune(attempt_key, now).append(now)

    def reset(self, attempt_key: str) -> None:
        with self._lock:
            self._attempts.pop(attempt_key, None)


login_attempt_limiter = LoginAttemptLimiter()
