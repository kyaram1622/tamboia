"""Aplicación REST de Tambo+ IA."""

from contextlib import asynccontextmanager
import logging

from fastapi import Depends, FastAPI, HTTPException, Query, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from api.database import SessionLocal, get_db
from api.db_models import ApiUser
from api.login_rate_limit import login_attempt_limiter
from api.persistence_service import crear_registro, listar_registros
from api.schemas import (
    ApiUserCreate,
    ApiUserRead,
    LoginRequest,
    PasswordChangeRequest,
    RecommendationRequest,
    RecommendationResponse,
    SaleRecordCreate,
    SaleRecordRead,
    TokenResponse,
)
from api.security import (
    TOKEN_MINUTES,
    bootstrap_admin,
    create_access_token,
    get_current_user,
    hash_password,
    require_roles,
    verify_password,
)
from services.recommendation_service import generar_recomendaciones_desde_registros


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Prepara la cuenta administradora inicial.

    El esquema debe estar actualizado previamente con `alembic upgrade head`.
    """
    with SessionLocal() as db:
        bootstrap_admin(db)
    yield


app = FastAPI(
    title="Tambo+ IA API",
    description="API REST para recomendaciones y registros de ventas con autenticación.",
    version="1.3.0",
    lifespan=lifespan,
)


@app.exception_handler(RequestValidationError)
async def manejar_datos_invalidos(
    request: Request, error: RequestValidationError
) -> JSONResponse:
    """Devuelve errores de validación claros sin incluir los valores enviados."""
    errores = [
        {
            "campo": ".".join(str(parte) for parte in item["loc"] if parte != "body"),
            "mensaje": item["msg"],
            "tipo": item["type"],
        }
        for item in error.errors()
    ]
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "detail": "Los datos enviados no cumplen con el formato requerido.",
            "errors": errores,
        },
    )


@app.exception_handler(SQLAlchemyError)
async def manejar_error_base_datos(
    request: Request, error: SQLAlchemyError
) -> JSONResponse:
    """Registra el detalle técnico y devuelve un mensaje seguro al cliente."""
    logger.exception("Error de base de datos en %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        content={"detail": "No se pudo completar la operación en la base de datos."},
    )


@app.exception_handler(Exception)
async def manejar_error_interno(request: Request, error: Exception) -> JSONResponse:
    """Evita exponer trazas o detalles internos al consumidor de la API."""
    logger.exception("Error inesperado en %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={"detail": "Ocurrió un error interno. Inténtalo más tarde."},
    )


@app.get("/health")
def health_check():
    """Indica que el servicio está disponible."""
    return {"status": "ok", "service": "tamboia-api"}


@app.post("/api/v1/auth/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    request: Request,
    db: Session = Depends(get_db),
):
    """Autentica una cuenta y devuelve un JWT de corta duración."""
    client_ip = request.client.host if request.client else "unknown"
    # Evita que una cuenta bloquee a otros usuarios que comparten la IP pública.
    attempt_key = login_attempt_limiter.build_key(client_ip, payload.username)
    login_attempt_limiter.check(attempt_key)

    user = db.scalar(select(ApiUser).where(ApiUser.username == payload.username))
    if user is None or not user.is_active or not verify_password(
        payload.password, user.hashed_password
    ):
        login_attempt_limiter.record_failure(attempt_key)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario o contraseña incorrectos.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    login_attempt_limiter.reset(attempt_key)
    token = create_access_token(user.username, user.role, user.token_version)
    return {
        "access_token": token,
        "token_type": "bearer",
        "expires_in": TOKEN_MINUTES * 60,
    }


@app.post("/api/v1/auth/change-password")
def cambiar_contrasena(
    payload: PasswordChangeRequest,
    db: Session = Depends(get_db),
    current_user: ApiUser = Depends(get_current_user),
):
    """Cambia la contraseña propia y revoca los JWT emitidos anteriormente."""
    if not verify_password(payload.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La contraseña actual no es correcta.",
        )
    if payload.current_password == payload.new_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La nueva contraseña debe ser diferente de la actual.",
        )

    current_user.hashed_password = hash_password(payload.new_password)
    current_user.token_version += 1
    db.commit()
    return {
        "detail": "Contraseña actualizada. Inicia sesión nuevamente.",
    }


@app.post(
    "/api/v1/users",
    response_model=ApiUserRead,
    status_code=status.HTTP_201_CREATED,
)
def crear_usuario_api(
    payload: ApiUserCreate,
    db: Session = Depends(get_db),
    _: ApiUser = Depends(require_roles("ADMIN")),
):
    """Permite que un administrador cree cuentas para consumir la API."""
    existing = db.scalar(select(ApiUser).where(ApiUser.username == payload.username))
    if existing is not None:
        raise HTTPException(status_code=409, detail="El nombre de usuario ya existe.")

    user = ApiUser(
        username=payload.username,
        hashed_password=hash_password(payload.password),
        role=payload.role,
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@app.post(
    "/api/v1/recommendations",
    response_model=RecommendationResponse,
)
def obtener_recomendaciones(
    payload: RecommendationRequest,
    _: ApiUser = Depends(require_roles("ADMIN", "ANALYST")),
):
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
    _: ApiUser = Depends(require_roles("ADMIN", "ANALYST")),
):
    """Valida y almacena un registro de ventas."""
    return crear_registro(db, payload)


@app.get("/api/v1/records", response_model=list[SaleRecordRead])
def obtener_registros(
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
    _: ApiUser = Depends(require_roles("ADMIN", "ANALYST")),
):
    """Lista registros almacenados con paginación."""
    return listar_registros(db, limit=limit, offset=offset)


@app.get("/api/v1/recommendations/stored", response_model=RecommendationResponse)
def obtener_recomendaciones_guardadas(
    db: Session = Depends(get_db),
    _: ApiUser = Depends(require_roles("ADMIN", "ANALYST")),
):
    """Genera recomendaciones a partir de los registros persistidos."""
    records = listar_registros(db, limit=500, offset=0)
    if not records:
        raise HTTPException(
            status_code=404,
            detail="No hay registros almacenados para generar recomendaciones.",
        )

    payload = [
        {
            "producto": record.producto,
            "tienda": record.tienda,
            "total_vendido": record.total_vendido,
            "nivel_demanda": record.nivel_demanda,
            "cantidad_vendida": record.cantidad_vendida,
            "es_fin_de_semana": record.es_fin_de_semana,
            "promocion": record.promocion,
            "es_campana_comercial": record.es_campana_comercial,
        }
        for record in records
    ]

    try:
        recomendaciones = generar_recomendaciones_desde_registros(payload)
    except ValueError as error:
        raise HTTPException(status_code=422, detail=str(error)) from error

    return {"recommendations": recomendaciones}
