"""Herramienta local para restablecer contraseñas de cuentas de la API.

Ejecutar únicamente en un entorno autorizado con acceso a la base de datos.
"""

from getpass import getpass

from sqlalchemy import select
from sqlalchemy.orm import Session

from api.database import SessionLocal
from api.db_models import ApiUser
from api.security import hash_password


def restablecer_contrasena(db: Session, username: str, new_password: str) -> bool:
    """Actualiza la contraseña de una cuenta e invalida sus JWT anteriores."""
    if not 12 <= len(new_password) <= 128:
        raise ValueError("La contraseña debe tener entre 12 y 128 caracteres.")

    user = db.scalar(select(ApiUser).where(ApiUser.username == username))
    if user is None:
        return False

    user.hashed_password = hash_password(new_password)
    user.token_version += 1
    db.commit()
    return True


def main() -> int:
    username = input("Usuario de la API: ").strip()
    if not username:
        print("Debes indicar un usuario.")
        return 1

    password = getpass("Nueva contraseña (no se mostrará): ")
    confirmation = getpass("Repite la nueva contraseña: ")
    if password != confirmation:
        print("Las contraseñas no coinciden.")
        return 1

    try:
        with SessionLocal() as db:
            updated = restablecer_contrasena(db, username, password)
    except ValueError as error:
        print(str(error))
        return 1

    if not updated:
        print("No existe una cuenta con ese usuario.")
        return 1

    print("Contraseña actualizada. Los JWT anteriores han sido invalidados.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
