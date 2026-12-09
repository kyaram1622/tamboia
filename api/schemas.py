"""Esquemas de entrada y salida de la API."""

from typing import Any

from pydantic import BaseModel, Field


class RecommendationRequest(BaseModel):
    """Registros de ventas usados para generar recomendaciones."""

    records: list[dict[str, Any]] = Field(min_length=1)


class RecommendationResponse(BaseModel):
    """Respuesta con las recomendaciones generadas."""

    recommendations: list[dict[str, Any]]
