"""Schemas Pydantic para el módulo Normativa (consumido por frontend Normativa.jsx)."""

from __future__ import annotations

from datetime import date
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class LeyMeta(BaseModel):
    """Metadata mínima de una norma — se anida en artículos y relaciones."""

    tipo_norma: str
    numero: int
    anio: int
    nombre: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class ArticuloBase(BaseModel):
    """Artículo de una norma sin scoring."""

    id: UUID
    norma_id: UUID
    numero_articulo: str
    titulo: Optional[str] = None
    texto: Optional[str] = None
    notas: Optional[str] = None
    referencias: Optional[str] = None
    indexacion: Optional[str] = None
    ley: LeyMeta

    model_config = ConfigDict(from_attributes=True)


class ArticuloResultado(ArticuloBase):
    """Artículo retornado por la búsqueda full-text con ranking + snippet."""

    ranking: float
    snippet: str


class RelacionResponse(BaseModel):
    """Relación entre normas (modifica, deroga, reglamenta, etc.)."""

    id: UUID
    tipo: str
    descripcion: Optional[str] = None
    norma: Optional[LeyMeta] = None
    norma_referencia: Optional[str] = None
    articulo_origen: Optional[str] = None
    articulo_destino: Optional[str] = None


class NormaResponse(BaseModel):
    """Detalle completo de una norma con artículos, aliases y relaciones."""

    id: UUID
    tipo_norma: str
    numero: int
    anio: int
    nombre: Optional[str] = None
    fecha_promulgacion: Optional[date] = None
    fecha_publicacion: Optional[date] = None
    resumen: Optional[str] = None
    aliases: List[str] = []
    articulos: List[ArticuloBase] = []
    relaciones_entrantes: List[RelacionResponse] = []
    relaciones_salientes: List[RelacionResponse] = []

    model_config = ConfigDict(from_attributes=True)


class BusquedaNormativaResponse(BaseModel):
    """Respuesta de búsqueda full-text sobre artículos."""

    resultados: List[ArticuloResultado]
    total: int


class SugerenciaResponse(BaseModel):
    """Sugerencia de autocomplete (alias coloquial → norma)."""

    label: str
    subtitle: str
    alias: str
    norma_id: UUID


class AliasResolveResponse(BaseModel):
    """Resolución 1:1 de un alias a su norma."""

    norma: Optional[LeyMeta] = None
    norma_id: Optional[UUID] = None
