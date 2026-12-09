"""Aplicación REST de Tambo+ IA."""

import pandas as pd
from fastapi import FastAPI, HTTPException

from api.schemas import RecommendationRequest, RecommendationResponse
from services.recommendation_service import generar_recomendaciones_desde_registros

app = FastAPI(
    title="Tambo+ IA API",
    description="API REST para consultar recomendaciones basadas en registros de ventas.",
    version="1.0.0",
)


@app.get("/health")
def health_check():
    """Indica que el servicio está disponible."""
    return {"status": "ok", "service": "tamboia-api"}


@app.post(
    "/api/v1/recommendations",
    response_model=RecommendationResponse,
)
def obtener_recomendaciones(payload: RecommendationRequest):
    """Genera recomendaciones a partir de registros enviados por el cliente."""
    try:
        recomendaciones = generar_recomendaciones_desde_registros(payload.records)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    return {"recommendations": recomendaciones}
