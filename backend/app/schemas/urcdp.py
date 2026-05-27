"""Schemas Pydantic para el módulo URCDP (Unidad Reguladora de Datos Personales)."""

from datetime import date, datetime
from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class ResolucionURCDPBase(BaseModel):
    """Campos comunes de una resolución URCDP."""

    numero: Optional[str] = None
    anio: Optional[int] = None
    fecha: Optional[date] = None
    tipo: Optional[str] = None
    subtipo: Optional[str] = None
    organismo_denunciado: Optional[str] = None
    tema: Optional[str] = None
    tema_detalle: Optional[str] = None
    resultado: Optional[str] = None
    resultado_detalle: Optional[str] = None
    normas_citadas: Optional[str] = None
    fuente_url: Optional[str] = None
    archivo_origen: Optional[str] = None
    clasificado_por_ia: Optional[bool] = None


class ResolucionURCDPResumen(ResolucionURCDPBase):
    """Resolución sin texto completo — para listados y búsqueda."""

    id: UUID
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ResolucionURCDPCompleta(ResolucionURCDPBase):
    """Resolución con texto completo."""

    id: UUID
    texto_completo: Optional[str] = None
    clasificado_at: Optional[datetime] = None
    rescrapeado: Optional[bool] = None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BusquedaURCDPResponse(BaseModel):
    """Respuesta de búsqueda paginada."""

    total: int
    resoluciones: List[ResolucionURCDPResumen]
    query: Optional[str] = None
    tema: Optional[str] = None
    resultado: Optional[str] = None
    limit: int
    offset: int


class FacetItem(BaseModel):
    """Item de faceta: nombre + cantidad."""

    nombre: str
    count: int


class FacetsURCDPResponse(BaseModel):
    """Facetas disponibles para filtros del frontend."""

    temas: List[FacetItem]
    resultados: List[FacetItem]
    organismos_denunciados: List[FacetItem]
