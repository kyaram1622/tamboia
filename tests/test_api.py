import pytest
from fastapi.testclient import TestClient

from api.db_models import ApiUser
from api.main import app
from api.security import get_current_user


@pytest.fixture
def client():
    app.dependency_overrides[get_current_user] = lambda: ApiUser(
        username="test-analyst",
        hashed_password="not-used",
        role="ANALYST",
        is_active=True,
    )
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_health_check_informa_servicio_disponible(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "tamboia-api"}


def test_recommendations_rechaza_registros_sin_campos_requeridos(client):
    response = client.post(
        "/api/v1/recommendations",
        json={"records": [{"producto": "Producto A"}]},
    )

    assert response.status_code == 422
    assert "Faltan campos requeridos" in response.json()["detail"]


def test_recommendations_devuelve_resultado_para_datos_validos(client):
    records = [
        {
            "producto": "Producto A",
            "tienda": "Tienda 1",
            "total_vendido": 300,
            "nivel_demanda": "Alta",
            "cantidad_vendida": 15,
            "es_fin_de_semana": 1,
            "promocion": "2x1",
            "es_campana_comercial": 1,
        },
        {
            "producto": "Producto B",
            "tienda": "Tienda 1",
            "total_vendido": 20,
            "nivel_demanda": "Baja",
            "cantidad_vendida": 1,
            "es_fin_de_semana": 0,
            "promocion": "Sin promocion",
            "es_campana_comercial": 0,
        },
        {
            "producto": "Producto C",
            "tienda": "Tienda 1",
            "total_vendido": 100,
            "nivel_demanda": "Media",
            "cantidad_vendida": 5,
            "es_fin_de_semana": 0,
            "promocion": "Sin promocion",
            "es_campana_comercial": 0,
        },
    ]

    response = client.post(
        "/api/v1/recommendations",
        json={"records": records},
    )

    assert response.status_code == 200
    body = response.json()
    assert isinstance(body["recommendations"], list)
    assert body["recommendations"]
    assert all(
        {"tipo", "icono", "titulo", "texto"} <= set(item)
        for item in body["recommendations"]
    )


def test_recommendations_rechaza_lista_vacia(client):
    response = client.post(
        "/api/v1/recommendations",
        json={"records": []},
    )

    assert response.status_code == 422
