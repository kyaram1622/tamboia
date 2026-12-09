"""Pruebas de autenticación JWT y autorización por roles."""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.database import Base, get_db
from api.db_models import ApiUser
from api.main import app
from api.security import hash_password


@pytest.fixture
def auth_client(monkeypatch):
    monkeypatch.setenv("JWT_SECRET_KEY", "test-secret-key-with-at-least-32-characters")
    monkeypatch.delenv("API_ADMIN_USERNAME", raising=False)
    monkeypatch.delenv("API_ADMIN_PASSWORD", raising=False)

    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestingSessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    Base.metadata.create_all(bind=engine)

    with TestingSessionLocal() as db:
        db.add_all(
            [
                ApiUser(
                    username="admin-test",
                    hashed_password=hash_password("password-segura-123"),
                    role="ADMIN",
                    is_active=True,
                ),
                ApiUser(
                    username="analyst-test",
                    hashed_password=hash_password("password-segura-456"),
                    role="ANALYST",
                    is_active=True,
                ),
            ]
        )
        db.commit()

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


def login(client, username, password):
    response = client.post(
        "/api/v1/auth/login",
        json={"username": username, "password": password},
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


def test_login_devuelve_token_para_credenciales_validas(auth_client):
    response = auth_client.post(
        "/api/v1/auth/login",
        json={"username": "admin-test", "password": "password-segura-123"},
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["expires_in"] == 1800


def test_login_rechaza_credenciales_incorrectas(auth_client):
    response = auth_client.post(
        "/api/v1/auth/login",
        json={"username": "admin-test", "password": "incorrecta"},
    )

    assert response.status_code == 401


def test_endpoints_de_registros_exigen_autenticacion(auth_client):
    response = auth_client.get("/api/v1/records")

    assert response.status_code == 401


def test_administrador_puede_crear_usuario(auth_client):
    headers = login(auth_client, "admin-test", "password-segura-123")
    response = auth_client.post(
        "/api/v1/users",
        headers=headers,
        json={
            "username": "nuevo-analista",
            "password": "otra-clave-segura-123",
            "role": "ANALYST",
        },
    )

    assert response.status_code == 201
    assert response.json()["role"] == "ANALYST"
    assert "hashed_password" not in response.json()


def test_analista_no_puede_crear_usuarios(auth_client):
    headers = login(auth_client, "analyst-test", "password-segura-456")
    response = auth_client.post(
        "/api/v1/users",
        headers=headers,
        json={
            "username": "no-permitido",
            "password": "otra-clave-segura-123",
            "role": "ANALYST",
        },
    )

    assert response.status_code == 403


def test_usuario_puede_cambiar_su_contrasena_y_revocar_token_anterior(auth_client):
    old_headers = login(auth_client, "admin-test", "password-segura-123")
    response = auth_client.post(
        "/api/v1/auth/change-password",
        headers=old_headers,
        json={
            "current_password": "password-segura-123",
            "new_password": "nueva-clave-segura-789",
        },
    )

    assert response.status_code == 200
    assert auth_client.get("/api/v1/records", headers=old_headers).status_code == 401

    assert auth_client.post(
        "/api/v1/auth/login",
        json={"username": "admin-test", "password": "password-segura-123"},
    ).status_code == 401
    new_headers = login(auth_client, "admin-test", "nueva-clave-segura-789")
    assert auth_client.get("/api/v1/records", headers=new_headers).status_code == 200


def test_cambiar_contrasena_rechaza_contrasena_actual_incorrecta(auth_client):
    headers = login(auth_client, "admin-test", "password-segura-123")
    response = auth_client.post(
        "/api/v1/auth/change-password",
        headers=headers,
        json={
            "current_password": "no-es-la-clave",
            "new_password": "nueva-clave-segura-789",
        },
    )

    assert response.status_code == 400
    assert login(auth_client, "admin-test", "password-segura-123")


def test_cambiar_contrasena_requiere_autenticacion(auth_client):
    response = auth_client.post(
        "/api/v1/auth/change-password",
        json={
            "current_password": "password-segura-123",
            "new_password": "nueva-clave-segura-789",
        },
    )

    assert response.status_code == 401
