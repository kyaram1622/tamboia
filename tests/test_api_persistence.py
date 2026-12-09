"""Pruebas de integración para la persistencia de la API."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.database import Base, get_db
from api.db_models import ApiUser
from api.main import app
from api.security import get_current_user


@pytest.fixture
def client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: ApiUser(
        username="test-analyst",
        hashed_password="not-used",
        role="ANALYST",
        is_active=True,
    )
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def test_crea_y_consulta_registro_persistido(client):
    payload = {
        "producto": "Arroz",
        "tienda": "Tienda 1",
        "total_vendido": 250.5,
        "nivel_demanda": "Alta",
        "cantidad_vendida": 25,
        "es_fin_de_semana": 1,
        "promocion": "2x1",
        "es_campana_comercial": 0,
    }

    created = client.post("/api/v1/records", json=payload)

    assert created.status_code == 201
    assert created.json()["id"] > 0
    assert created.json()["producto"] == "Arroz"

    listed = client.get("/api/v1/records")

    assert listed.status_code == 200
    assert len(listed.json()) == 1
    assert listed.json()[0]["tienda"] == "Tienda 1"


def test_rechaza_registro_con_valores_negativos(client):
    payload = {
        "producto": "Arroz",
        "tienda": "Tienda 1",
        "total_vendido": -1,
        "nivel_demanda": "Alta",
        "cantidad_vendida": 25,
    }

    response = client.post("/api/v1/records", json=payload)

    assert response.status_code == 422


def test_lista_registros_respeta_limite_y_desplazamiento(client):
    for number in range(3):
        client.post(
            "/api/v1/records",
            json={
                "producto": f"Producto {number}",
                "tienda": "Tienda 1",
                "total_vendido": 100 + number,
                "nivel_demanda": "Media",
                "cantidad_vendida": 10 + number,
            },
        )

    response = client.get("/api/v1/records?limit=2&offset=1")

    assert response.status_code == 200
    assert len(response.json()) == 2


def test_recomendaciones_guardadas_informa_si_no_hay_registros(client):
    response = client.get("/api/v1/recommendations/stored")

    assert response.status_code == 404
    assert "No hay registros almacenados" in response.json()["detail"]
