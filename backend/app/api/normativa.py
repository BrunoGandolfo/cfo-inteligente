"""API del módulo Normativa.

Endpoints públicos del módulo (todos requieren JWT + whitelist
`USUARIOS_ACCESO_JURISPRUDENCIA` o ser socio):

- GET /api/normativa/buscar?q=...     → full-text search en artículos
- GET /api/normativa/sugerencias?q=... → autocomplete sobre aliases
- GET /api/normativa/resolver-alias?q=... → match exacto alias → norma
- GET /api/normativa/normas/{norma_id} → detalle de norma con artículos + relaciones
"""

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.access_control import USUARIOS_ACCESO_JURISPRUDENCIA, tiene_acceso
from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Usuario
from app.schemas.normativa import (
    AliasResolveResponse,
    BusquedaNormativaResponse,
    NormaResponse,
    SugerenciaResponse,
)
from app.services import normativa_service

router = APIRouter()


def _verificar_acceso(current_user: Usuario) -> None:
    """Compartido con jurisprudencia: socios + lista blanca."""
    if not current_user.es_socio and not tiene_acceso(
        current_user.email,
        USUARIOS_ACCESO_JURISPRUDENCIA,
    ):
        raise HTTPException(
            status_code=403,
            detail="Sin acceso al módulo de Normativa",
        )


@router.get("/buscar", response_model=BusquedaNormativaResponse)
def buscar(
    q: str = Query(..., description="Términos de búsqueda"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    """Full-text search sobre artículos con ranking y snippet."""
    _verificar_acceso(current_user)
    return normativa_service.buscar_articulos(db, q, limit=limit, offset=offset)


@router.get("/sugerencias", response_model=list[SugerenciaResponse])
def sugerencias(
    q: str = Query("", description="Prefijo a sugerir (vacío = top alfabético)"),
    limit: int = Query(8, ge=1, le=20),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    """Sugerencias de autocomplete sobre aliases coloquiales."""
    _verificar_acceso(current_user)
    return normativa_service.sugerencias(db, q, limit=limit)


@router.get("/resolver-alias", response_model=AliasResolveResponse)
def resolver_alias(
    q: str = Query(..., description="Alias coloquial a resolver"),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    """Resuelve un alias 1:1 a una norma."""
    _verificar_acceso(current_user)
    resultado = normativa_service.resolver_alias(db, q)
    return resultado if resultado else AliasResolveResponse()


@router.get("/normas/{norma_id}", response_model=NormaResponse)
def obtener_norma(
    norma_id: UUID,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    """Detalle completo de una norma con artículos, aliases y relaciones."""
    _verificar_acceso(current_user)
    norma = normativa_service.obtener_norma(db, norma_id)
    if norma is None:
        raise HTTPException(status_code=404, detail="Norma no encontrada")
    return norma
