"""Operaciones de persistencia para los registros de ventas."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from api.db_models import SaleRecord
from api.schemas import SaleRecordCreate


def crear_registro(db: Session, payload: SaleRecordCreate) -> SaleRecord:
    """Guarda un registro y devuelve la entidad persistida."""
    record = SaleRecord(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def listar_registros(db: Session, limit: int = 100, offset: int = 0) -> list[SaleRecord]:
    """Devuelve registros paginados, del más reciente al más antiguo."""
    statement = (
        select(SaleRecord)
        .order_by(SaleRecord.created_at.desc(), SaleRecord.id.desc())
        .offset(offset)
        .limit(limit)
    )
    return list(db.scalars(statement).all())
