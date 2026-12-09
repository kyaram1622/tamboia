"""Autenticación JWT y control de acceso para la API."""

import os
from datetime import datetime, timedelta, timezone

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pwdlib import PasswordHash
from sqlalchemy import select
from sqlalchemy.orm import Session

from api.database import get_db
from api.db_models import ApiUser

password_hash = PasswordHash.recommended()
bearer_scheme = HTTPBearer(auto_error=False)
ALGORITHM = "HS256"
TOKEN_MINUTES = 30


def _secret_key() -> str:
    secret = os.getenv("JWT_SECRET_KEY", "")
    if len(secret) < 32:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="La autenticación no está configurada correctamente.",
        )
    return secret


def hash_password(password: str) -> str:
    """Genera un hash seguro de contraseña mediante Argon2."""
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    """Compara una contraseña con su hash almacenado."""
    return password_hash.verify(password, hashed_password)


def create_access_token(username: str, role: str, token_version: int = 0) -> str:
    """Genera un JWT firmado con vencimiento limitado y versión de credenciales."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": username,
        "role": role,
        "ver": token_version,
        "iat": now,
        "exp": now + timedelta(minutes=TOKEN_MINUTES),
    }
    return jwt.encode(payload, _secret_key(), algorithm=ALGORITHM)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> ApiUser:
    """Valida el JWT y recupera el usuario activo desde la base de datos."""
    unauthorized = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Autenticación requerida o token inválido.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if credentials is None:
        raise unauthorized

    try:
        payload = jwt.decode(
            credentials.credentials,
            _secret_key(),
            algorithms=[ALGORITHM],
            options={"require": ["exp", "sub"]},
        )
        username = payload.get("sub")
        token_version = payload.get("ver", 0)
        if (
            not isinstance(username, str)
            or not username
            or not isinstance(token_version, int)
            or isinstance(token_version, bool)
        ):
            raise unauthorized
    except (jwt.InvalidTokenError, HTTPException) as error:
        if isinstance(error, HTTPException) and error.status_code == 503:
            raise
        raise unauthorized from error

    user = db.scalar(select(ApiUser).where(ApiUser.username == username))
    if (
        user is None
        or not user.is_active
        or token_version != user.token_version
    ):
        raise unauthorized
    return user


def require_roles(*roles: str):
    """Crea una dependencia que restringe el acceso por rol."""

    def role_checker(current_user: ApiUser = Depends(get_current_user)) -> ApiUser:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="No tienes permisos para realizar esta operación.",
            )
        return current_user

    return role_checker


def bootstrap_admin(db: Session) -> None:
    """Crea el administrador inicial si se configuraron ambas variables."""
    username = os.getenv("API_ADMIN_USERNAME")
    password = os.getenv("API_ADMIN_PASSWORD")
    if not username and not password:
        return
    if not username or not password:
        raise RuntimeError(
            "Configura API_ADMIN_USERNAME y API_ADMIN_PASSWORD juntas."
        )
    if len(password) < 12:
        raise RuntimeError("API_ADMIN_PASSWORD debe tener al menos 12 caracteres.")

    existing = db.scalar(select(ApiUser).where(ApiUser.username == username))
    if existing is None:
        db.add(
            ApiUser(
                username=username,
                hashed_password=hash_password(password),
                role="ADMIN",
                is_active=True,
            )
        )
        db.commit()
