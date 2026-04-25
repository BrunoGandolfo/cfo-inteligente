"""Modelo de alias coloquiales para resolver normas jurídicas."""

from __future__ import annotations

import re
import unicodedata
import uuid
from typing import Optional

from sqlalchemy import Column, DateTime, ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship, validates

from app.core.database import Base, utc_now

_NON_ALNUM_RE = re.compile(r"[^A-Z0-9]+")


def normalize_alias_value(value: Optional[str]) -> str:
    """Normaliza un alias para comparación robusta y almacenamiento estable."""
    if not value:
        return ""

    normalized = unicodedata.normalize("NFKD", str(value))
    normalized = normalized.encode("ASCII", "ignore").decode("ASCII")
    normalized = normalized.upper().strip()
    normalized = _NON_ALNUM_RE.sub("", normalized)
    return normalized


class LeyAlias(Base):
    """Alias normalizado que apunta a una norma jurídica."""

    __tablename__ = "ley_aliases"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    alias = Column(String(255), nullable=False, unique=True)
    norma_id = Column(
        UUID(as_uuid=True),
        ForeignKey("normas.id", ondelete="CASCADE"),
        nullable=False,
    )
    created_at = Column(DateTime, nullable=False, default=utc_now)
    deleted_at = Column(DateTime, nullable=True)

    norma = relationship("Norma")

    __table_args__ = (
        Index("ix_ley_aliases_norma_id", "norma_id"),
        Index("ix_ley_aliases_deleted_at", "deleted_at"),
    )

    @validates("alias")
    def _normalize_alias(self, _key: str, value: Optional[str]) -> str:
        normalized = normalize_alias_value(value)
        if not normalized:
            raise ValueError("El alias no puede ser vacío")
        return normalized
