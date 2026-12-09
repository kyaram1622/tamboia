"""Aplicación REST de Tambo+ IA."""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy.orm import Session

from api.database import Base, engine, get_db
from api import db_models  # Registra los modelos antes de crear las tablas.
from api.persistence_service import crear_registro, listar_registros
from api.schemas import (
    RecommendationRequest,
    RecommendationResponse,
    SaleRecordCreate,
    SaleRecordRead,
)
from services.recommendation_service import generar_recomendaciones_desde_registros


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Crea las tablas necesarias al iniciar la API."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title="Tambo+ IA API",
    description="API REST para consultar recomendaciones y almacenar registros de ventas.",
    version="1.1.0",
    lifespan=lifespan,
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


@app.post("/api/v1/records", response_model=SaleRecordRead, status_code=201)
def crear_registro_venta(
    payload: SaleRecordCreate,
    db: Session = Depends(get_db),
):
    """Valida y almacena un registro de ventas."""
    return crear_registro(db, payload)


@app.get("/api/v1/records", response_model=list[SaleRecordRead])
def obtener_registros(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    """Lista registros almacenados con paginación."""
    return listar_registros(db, limit=limit, offset=offset)


@app.get("/api/v1/recommendations/stored", response_model=RecommendationResponse)
def obtener_recomendaciones_guardadas(db: Session = Depends(get_db)):
    """Genera recomendaciones a partir de los registros persistidos."""
    records = listar_registros(db, limit=500, offset=0)
    if not records:
        raise HTTPException(
            status_code=404,
            detail="No hay registros almacenados para generar recomendaciones.",
        )

    payload = [record.__dict__ for record in records]
    for item in payload:
        item.pop("_sa_instance_state", None)

    try:
        recomendaciones = generar_recomendaciones_desde_registros(payload)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    return {"recommendations": recomendaciones}
