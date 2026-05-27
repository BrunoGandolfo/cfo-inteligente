"""
Servicio para resoluciones URCDP (Unidad Reguladora y de Control de Datos Personales).

Búsqueda full-text en español sobre texto_completo, filtros por tema/resultado,
listados paginados, facetas para selects del frontend y soft delete.
"""

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import desc, func
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.models.resolucion_urcdp import ResolucionURCDP

logger = get_logger(__name__)


def buscar(
    db: Session,
    query: Optional[str] = None,
    tema: Optional[str] = None,
    resultado: Optional[str] = None,
    limit: int = 20,
    offset: int = 0,
) -> Dict[str, Any]:
    """
    Búsqueda combinada de resoluciones URCDP.

    - Si hay query: full-text search en español sobre texto_completo + ILIKE
      en numero, tema, tema_detalle, resultado_detalle, organismo_denunciado y
      normas_citadas, ranqueando por ts_rank.
    - Si hay tema o resultado: filtros exactos adicionales.
    - Sin query: listado filtrado por tema/resultado ordenado por fecha DESC.
    """
    base = db.query(ResolucionURCDP).filter(ResolucionURCDP.deleted_at.is_(None))

    if tema:
        base = base.filter(ResolucionURCDP.tema == tema)
    if resultado:
        base = base.filter(ResolucionURCDP.resultado == resultado)

    query_limpio = query.strip() if query else ""

    if not query_limpio:
        total = base.count()
        resoluciones = (
            base.order_by(ResolucionURCDP.fecha.desc().nullslast())
            .offset(offset)
            .limit(limit)
            .all()
        )
        return {
            "total": total,
            "resoluciones": resoluciones,
            "query": None,
            "tema": tema,
            "resultado": resultado,
            "limit": limit,
            "offset": offset,
        }

    patron = f"%{query_limpio}%"
    tsvector = func.to_tsvector("spanish", func.coalesce(ResolucionURCDP.texto_completo, ""))
    tsquery = func.plainto_tsquery("spanish", query_limpio)
    rank = func.ts_rank(tsvector, tsquery).label("rank")

    ft_query = base.with_entities(ResolucionURCDP, rank).filter(
        tsvector.op("@@")(tsquery),
    ).order_by(desc("rank"))
    ft_resultados = ft_query.all()
    ft_resoluciones = [row[0] for row in ft_resultados]
    ft_ids = {r.id for r in ft_resoluciones}

    ilike_query = base.filter(
        (ResolucionURCDP.numero.ilike(patron))
        | (ResolucionURCDP.tema.ilike(patron))
        | (ResolucionURCDP.tema_detalle.ilike(patron))
        | (ResolucionURCDP.resultado_detalle.ilike(patron))
        | (ResolucionURCDP.organismo_denunciado.ilike(patron))
        | (ResolucionURCDP.normas_citadas.ilike(patron))
    )
    if ft_ids:
        ilike_query = ilike_query.filter(~ResolucionURCDP.id.in_(ft_ids))
    ilike_resoluciones = ilike_query.all()

    combinadas = ft_resoluciones + ilike_resoluciones
    total = len(combinadas)
    pagina = combinadas[offset : offset + limit]

    return {
        "total": total,
        "resoluciones": pagina,
        "query": query_limpio,
        "tema": tema,
        "resultado": resultado,
        "limit": limit,
        "offset": offset,
    }


def listar(
    db: Session,
    limit: int = 20,
    offset: int = 0,
    tema: Optional[str] = None,
    resultado: Optional[str] = None,
    anio: Optional[int] = None,
    tipo: Optional[str] = None,
) -> Dict[str, Any]:
    """Lista resoluciones con filtros opcionales, ordenadas por fecha DESC."""
    query = db.query(ResolucionURCDP).filter(ResolucionURCDP.deleted_at.is_(None))

    if tema:
        query = query.filter(ResolucionURCDP.tema == tema)
    if resultado:
        query = query.filter(ResolucionURCDP.resultado == resultado)
    if anio:
        query = query.filter(ResolucionURCDP.anio == anio)
    if tipo:
        query = query.filter(ResolucionURCDP.tipo == tipo)

    total = query.count()
    resoluciones = (
        query.order_by(ResolucionURCDP.fecha.desc().nullslast())
        .offset(offset)
        .limit(limit)
        .all()
    )

    return {
        "total": total,
        "resoluciones": resoluciones,
        "limit": limit,
        "offset": offset,
    }


def obtener(db: Session, resolucion_id: uuid.UUID) -> Optional[ResolucionURCDP]:
    """Obtiene una resolución por ID, excluyendo eliminadas."""
    return (
        db.query(ResolucionURCDP)
        .filter(
            ResolucionURCDP.id == resolucion_id,
            ResolucionURCDP.deleted_at.is_(None),
        )
        .first()
    )


def facets(db: Session) -> Dict[str, List[Dict[str, Any]]]:
    """
    Retorna las facetas disponibles con conteos para alimentar selects.
    Solo incluye resoluciones no eliminadas y con valor no nulo en cada campo.
    """
    def _facet(columna) -> List[Dict[str, Any]]:
        filas = (
            db.query(columna, func.count().label("count"))
            .filter(
                ResolucionURCDP.deleted_at.is_(None),
                columna.isnot(None),
                func.trim(columna) != "",
            )
            .group_by(columna)
            .order_by(func.count().desc(), columna.asc())
            .all()
        )
        return [{"nombre": nombre, "count": count} for nombre, count in filas]

    return {
        "temas": _facet(ResolucionURCDP.tema),
        "resultados": _facet(ResolucionURCDP.resultado),
        "organismos_denunciados": _facet(ResolucionURCDP.organismo_denunciado),
    }


def eliminar(db: Session, resolucion_id: uuid.UUID) -> bool:
    """Soft delete. Retorna True si se eliminó, False si no existía."""
    resolucion = (
        db.query(ResolucionURCDP)
        .filter(
            ResolucionURCDP.id == resolucion_id,
            ResolucionURCDP.deleted_at.is_(None),
        )
        .first()
    )
    if resolucion is None:
        return False

    resolucion.deleted_at = datetime.now(timezone.utc)
    db.commit()
    logger.info(f"Resolución URCDP eliminada (soft delete): {resolucion_id}")
    return True
