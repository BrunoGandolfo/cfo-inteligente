"""API para resoluciones URCDP (Unidad Reguladora y de Control de Datos Personales)."""

import logging
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.access_control import USUARIOS_ACCESO_JURISPRUDENCIA, tiene_acceso
from app.core.database import get_db
from app.core.security import get_current_user
from app.models import Usuario
from app.schemas.urcdp import (
    BusquedaURCDPResponse,
    FacetsURCDPResponse,
    ResolucionURCDPCompleta,
    ResolucionURCDPResumen,
)
from app.services import urcdp_service

logger = logging.getLogger(__name__)

router = APIRouter()


def _verificar_acceso(current_user: Usuario) -> None:
    """Valida acceso al módulo URCDP. Reusa whitelist de jurisprudencia."""
    if not current_user.es_socio and not tiene_acceso(
        current_user.email,
        USUARIOS_ACCESO_JURISPRUDENCIA,
    ):
        raise HTTPException(
            status_code=403,
            detail="Sin acceso al módulo URCDP",
        )


@router.get("/facets", response_model=FacetsURCDPResponse)
def obtener_facets(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    """Facetas disponibles (temas, resultados, organismos) con conteo."""
    _verificar_acceso(current_user)
    return urcdp_service.facets(db)


@router.get("/buscar", response_model=BusquedaURCDPResponse)
def buscar_resoluciones(
    q: Optional[str] = Query(None, description="Texto a buscar (full-text + ILIKE)"),
    tema: Optional[str] = Query(None, description="Filtro exacto por tema"),
    resultado: Optional[str] = Query(None, description="Filtro exacto por resultado"),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    """Busca resoluciones URCDP por texto libre y/o filtros."""
    _verificar_acceso(current_user)

    resultado_busqueda = urcdp_service.buscar(
        db=db,
        query=q,
        tema=tema,
        resultado=resultado,
        limit=limit,
        offset=offset,
    )
    return BusquedaURCDPResponse(
        total=resultado_busqueda["total"],
        resoluciones=[
            ResolucionURCDPResumen.model_validate(r)
            for r in resultado_busqueda["resoluciones"]
        ],
        query=resultado_busqueda["query"],
        tema=resultado_busqueda["tema"],
        resultado=resultado_busqueda["resultado"],
        limit=resultado_busqueda["limit"],
        offset=resultado_busqueda["offset"],
    )


@router.get("/", response_model=BusquedaURCDPResponse)
def listar_resoluciones(
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    tema: Optional[str] = Query(None),
    resultado: Optional[str] = Query(None),
    anio: Optional[int] = Query(None, ge=2000, le=2100),
    tipo: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    """Lista paginada de resoluciones con filtros opcionales."""
    _verificar_acceso(current_user)

    resultado_listado = urcdp_service.listar(
        db=db,
        limit=limit,
        offset=offset,
        tema=tema,
        resultado=resultado,
        anio=anio,
        tipo=tipo,
    )
    return BusquedaURCDPResponse(
        total=resultado_listado["total"],
        resoluciones=[
            ResolucionURCDPResumen.model_validate(r)
            for r in resultado_listado["resoluciones"]
        ],
        query=None,
        tema=tema,
        resultado=resultado,
        limit=resultado_listado["limit"],
        offset=resultado_listado["offset"],
    )


@router.get("/{resolucion_id}", response_model=ResolucionURCDPCompleta)
def obtener_resolucion(
    resolucion_id: UUID,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    """Obtiene una resolución completa por ID."""
    _verificar_acceso(current_user)

    resolucion = urcdp_service.obtener(db, resolucion_id)
    if resolucion is None:
        raise HTTPException(status_code=404, detail="Resolución no encontrada")
    return ResolucionURCDPCompleta.model_validate(resolucion)


@router.delete("/{resolucion_id}")
def eliminar_resolucion(
    resolucion_id: UUID,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
):
    """Soft delete de una resolución. Solo socios."""
    _verificar_acceso(current_user)
    if not current_user.es_socio:
        raise HTTPException(
            status_code=403,
            detail="Solo socios pueden eliminar resoluciones URCDP",
        )

    eliminada = urcdp_service.eliminar(db, resolucion_id)
    if not eliminada:
        raise HTTPException(status_code=404, detail="Resolución no encontrada")

    logger.info(
        "Resolución URCDP eliminada: %s por usuario %s",
        resolucion_id,
        current_user.id,
    )
    return {"mensaje": "Resolución eliminada", "id": str(resolucion_id)}
