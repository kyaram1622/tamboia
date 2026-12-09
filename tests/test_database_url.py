from sqlalchemy.engine import make_url

from api.database import normalizar_database_url


def test_normaliza_url_postgresql_de_render_a_psycopg3():
    url = normalizar_database_url(
        "postgresql://usuario:clave@host:5432/tamboia"
    )

    assert make_url(url).drivername == "postgresql+psycopg"
    assert make_url(url).username == "usuario"
    assert make_url(url).password == "clave"


def test_normaliza_alias_postgres_a_psycopg3():
    url = normalizar_database_url("postgres://usuario:clave@host:5432/tamboia")

    assert make_url(url).drivername == "postgresql+psycopg"


def test_conserva_url_sqlite():
    url = normalizar_database_url("sqlite:///./tamboia.db")

    assert url == "sqlite:///./tamboia.db"


def test_conserva_url_postgresql_con_driver_explicito():
    url = normalizar_database_url(
        "postgresql+psycopg://usuario:clave@host:5432/tamboia"
    )

    assert make_url(url).drivername == "postgresql+psycopg"
