"""Pruebas para la herramienta local de restablecimiento de contraseñas."""

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

from api.database import Base
from api.db_models import ApiUser
from api.security import verify_password
from scripts.reset_api_user_password import restablecer_contrasena


@pytest.fixture
def db_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        db.add(
            ApiUser(
                username="admin-reset",
                hashed_password="hash-inicial",
                role="ADMIN",
                is_active=True,
                token_version=0,
            )
        )
        db.commit()
        yield db
    Base.metadata.drop_all(engine)
    engine.dispose()


def test_restablecer_contrasena_actualiza_hash_e_invalida_tokens(db_session):
    updated = restablecer_contrasena(
        db_session, "admin-reset", "clave-nueva-segura-123"
    )

    user = db_session.query(ApiUser).filter_by(username="admin-reset").one()
    assert updated is True
    assert verify_password("clave-nueva-segura-123", user.hashed_password)
    assert user.token_version == 1


@pytest.mark.parametrize("password", ["corta", "x" * 129])
def test_restablecer_contrasena_rechaza_longitud_invalida(db_session, password):
    with pytest.raises(ValueError):
        restablecer_contrasena(db_session, "admin-reset", password)


def test_restablecer_contrasena_devuelve_false_si_no_existe_usuario(db_session):
    updated = restablecer_contrasena(
        db_session, "no-existe", "clave-nueva-segura-123"
    )

    assert updated is False
