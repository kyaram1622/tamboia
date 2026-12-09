"""Modelos relacionales utilizados por la API."""

from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from api.database import Base


class SaleRecord(Base):
    """Registro de ventas almacenado para consultas y recomendaciones."""

    __tablename__ = "sale_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    producto: Mapped[str] = mapped_column(String(150), nullable=False, index=True)
    tienda: Mapped[str] = mapped_column(String(100), nullable=False, index=True)
    total_vendido: Mapped[float] = mapped_column(Float, nullable=False)
    nivel_demanda: Mapped[str] = mapped_column(String(20), nullable=False)
    cantidad_vendida: Mapped[float] = mapped_column(Float, nullable=False)
    es_fin_de_semana: Mapped[int | None] = mapped_column(Integer, nullable=True)
    promocion: Mapped[str | None] = mapped_column(String(100), nullable=True)
    es_campana_comercial: Mapped[int | None] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
