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
