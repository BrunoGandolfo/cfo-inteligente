"""Resolución de alias jurídicos hacia normas canónicas."""

from __future__ import annotations

from typing import List, Optional

from sqlalchemy.orm import Session, joinedload

from app.models.ley_alias import LeyAlias, normalize_alias_value
from app.models.norma import Norma


def normalizar_alias(alias: str | None) -> str:
    """Expone la normalización para uso externo y tests."""
    return normalize_alias_value(alias)


def resolver_alias(db: Session, alias: str | None) -> Optional[Norma]:
    """Resuelve un alias coloquial a su norma asociada."""
    alias_normalizado = normalizar_alias(alias)
    if not alias_normalizado:
        return None

    ley_alias = (
        db.query(LeyAlias)
        .options(joinedload(LeyAlias.norma))
        .filter(
            LeyAlias.alias == alias_normalizado,
            LeyAlias.deleted_at.is_(None),
            LeyAlias.norma.has(Norma.deleted_at.is_(None)),
        )
        .first()
    )
    if ley_alias is None:
        return None
    return ley_alias.norma


def listar_alias(db: Session) -> List[LeyAlias]:
    """Lista aliases activos ordenados por su valor normalizado."""
    return (
        db.query(LeyAlias)
        .options(joinedload(LeyAlias.norma))
        .filter(
            LeyAlias.deleted_at.is_(None),
            LeyAlias.norma.has(Norma.deleted_at.is_(None)),
        )
        .order_by(LeyAlias.alias.asc())
        .all()
    )
