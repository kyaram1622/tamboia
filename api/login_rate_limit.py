"""Limitador básico de intentos fallidos de inicio de sesión.

El estado vive en memoria del proceso. Para despliegues con varias instancias
debe sustituirse por un almacén compartido, como Redis.
"""

from collections import defaultdict, deque
from threading import Lock
from time import monotonic

from fastapi import HTTPException, status


class LoginAttemptLimiter:
    """Bloquea temporalmente una IP tras varios intentos fallidos."""

    def __init__(self, max_attempts: int = 5, window_seconds: int = 900):
        self.max_attempts = max_attempts
        self.window_seconds = window_seconds
        self._attempts: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def _prune(self, client_ip: str, now: float) -> deque[float]:
        attempts = self._attempts[client_ip]
        while attempts and now - attempts[0] >= self.window_seconds:
            attempts.popleft()
        return attempts

    def check(self, client_ip: str) -> None:
        """Rechaza solicitudes cuando la IP superó el límite de fallos."""
        now = monotonic()
        with self._lock:
            attempts = self._prune(client_ip, now)
            if len(attempts) >= self.max_attempts:
                retry_after = max(
                    1, int(self.window_seconds - (now - attempts[0]))
                )
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Demasiados intentos fallidos. Inténtalo más tarde.",
                    headers={"Retry-After": str(retry_after)},
                )

    def record_failure(self, client_ip: str) -> None:
        """Registra un intento fallido para la IP."""
        now = monotonic()
        with self._lock:
            attempts = self._prune(client_ip, now)
            attempts.append(now)

    def reset(self, client_ip: str) -> None:
        """Limpia los fallos acumulados tras una autenticación correcta."""
        with self._lock:
            self._attempts.pop(client_ip, None)


login_attempt_limiter = LoginAttemptLimiter()
