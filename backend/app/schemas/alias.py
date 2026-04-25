"""Schemas Pydantic para alias jurídicos."""

from __future__ import annotations

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class NormaAliasResumen(BaseModel):
    """Resumen mínimo de la norma a la que apunta un alias."""

    id: UUID
    tipo_norma: str
    numero: int
    anio: int
    nombre: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class LeyAliasResponse(BaseModel):
    """Representación serializable de un alias jurídico."""

    id: UUID
    alias: str
    norma_id: UUID
    created_at: datetime
    deleted_at: Optional[datetime] = None
    norma: Optional[NormaAliasResumen] = None

    model_config = ConfigDict(from_attributes=True)


class AliasResolutionResponse(BaseModel):
    """Respuesta de resolución de alias."""

    consulta: str
    consulta_normalizada: str
    norma: Optional[NormaAliasResumen] = None
