"""Esquemas de entrada y salida de la API."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class RecommendationRequest(BaseModel):
    """Registros de ventas usados para generar recomendaciones."""

    records: list[dict[str, Any]] = Field(min_length=1)


class RecommendationResponse(BaseModel):
    """Respuesta con las recomendaciones generadas."""

    recommendations: list[dict[str, Any]]


class SaleRecordCreate(BaseModel):
    """Datos validados para registrar una observación de ventas."""

    producto: str = Field(min_length=1, max_length=150)
    tienda: str = Field(min_length=1, max_length=100)
    total_vendido: float = Field(ge=0)
    nivel_demanda: Literal["Alta", "Media", "Baja"]
    cantidad_vendida: float = Field(ge=0)
    es_fin_de_semana: int | None = Field(default=None, ge=0, le=1)
    promocion: str | None = Field(default=None, max_length=100)
    es_campana_comercial: int | None = Field(default=None, ge=0, le=1)


class SaleRecordRead(BaseModel):
    """Representación pública de un registro almacenado."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    producto: str
    tienda: str
    total_vendido: float
    nivel_demanda: str
    cantidad_vendida: float
    es_fin_de_semana: int | None
    promocion: str | None
    es_campana_comercial: int | None


class LoginRequest(BaseModel):
    """Credenciales para iniciar sesión en la API."""

    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=1, max_length=128)


class PasswordChangeRequest(BaseModel):
    """Credenciales necesarias para cambiar la contraseña propia."""

    current_password: str = Field(min_length=1, max_length=128)
    new_password: str = Field(min_length=12, max_length=128)


class TokenResponse(BaseModel):
    """Token de acceso devuelto al iniciar sesión."""

    access_token: str
    token_type: str = "bearer"
    expires_in: int


class ApiUserCreate(BaseModel):
    """Datos para crear una cuenta de API desde una sesión administradora."""

    username: str = Field(min_length=3, max_length=80, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(min_length=12, max_length=128)
    role: Literal["ADMIN", "ANALYST"] = "ANALYST"


class ApiUserRead(BaseModel):
    """Datos públicos de una cuenta de API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    username: str
    role: str
    is_active: bool
