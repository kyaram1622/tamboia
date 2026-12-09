"""Pruebas del formato de errores HTTP de la API."""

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
    with TestClient(app, raise_server_exceptions=False) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def test_validacion_devuelve_estructura_de_error_clara(client):
    response = client.post(
        "/api/v1/records",
        json={"producto": "", "tienda": "Tienda 1", "total_vendido": -5},
    )

    assert response.status_code == 422
    body = response.json()
    assert body["detail"] == "Los datos enviados no cumplen con el formato requerido."
    assert isinstance(body["errors"], list)
    assert all({"campo", "mensaje", "tipo"} <= set(item) for item in body["errors"])
    assert all("input" not in item for item in body["errors"])


def test_error_interno_no_expone_detalles_tecnicos(client, monkeypatch):
    def provocar_error(_records):
        raise RuntimeError("detalle interno que no debe exponerse")

    monkeypatch.setattr(
        "api.main.generar_recomendaciones_desde_registros", provocar_error
    )
    response = client.post(
        "/api/v1/recommendations",
        json={
            "records": [
                {
                    "producto": "Producto A",
                    "tienda": "Tienda 1",
                    "total_vendido": 10,
                    "nivel_demanda": "Alta",
                    "cantidad_vendida": 1,
                }
            ]
        },
    )

    assert response.status_code == 500
    assert response.json() == {
        "detail": "Ocurrió un error interno. Inténtalo más tarde."
    }
    assert "detalle interno" not in response.text
