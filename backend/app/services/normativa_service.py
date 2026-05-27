"""Servicio del módulo Normativa.

Consume `busqueda_fulltext_service` para FTS sobre artículos y compone el
resto de operaciones (detalle de norma con artículos + relaciones + aliases,
resolución de alias, sugerencias de autocomplete).
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.ley_alias import LeyAlias, normalize_alias_value
from app.models.norma import Norma, NormaArticulo, NormaRelacion
from app.services import busqueda_fulltext_service

_SNIPPET_RADIUS = 90
_SNIPPET_LEN = 240
_WORD_RE = re.compile(r"[\wÁÉÍÓÚÜÑáéíóúüñ]+", re.UNICODE)


def _norma_meta(norma: Norma) -> Dict[str, Any]:
    return {
        "tipo_norma": norma.tipo_norma,
        "numero": norma.numero,
        "anio": norma.anio,
        "nombre": norma.nombre,
    }


def _extract_snippet(texto: Optional[str], query: str) -> str:
    """Extrae un snippet de ~240 caracteres alrededor de la primera coincidencia."""
    if not texto:
        return ""
    if not query:
        return texto[:_SNIPPET_LEN].strip()

    terms = [t.lower() for t in _WORD_RE.findall(query) if len(t) >= 3]
    lowered = texto.lower()
    start_idx = -1
    for term in terms:
        idx = lowered.find(term)
        if idx >= 0:
            start_idx = idx
            break

    if start_idx < 0:
        return texto[:_SNIPPET_LEN].strip()

    slice_start = max(start_idx - _SNIPPET_RADIUS, 0)
    slice_end = min(slice_start + _SNIPPET_LEN, len(texto))
    prefix = "…" if slice_start > 0 else ""
    suffix = "…" if slice_end < len(texto) else ""
    return f"{prefix}{texto[slice_start:slice_end].strip()}{suffix}"


def buscar_articulos(
    db: Session,
    query: str,
    *,
    limit: int = 20,
    offset: int = 0,
) -> Dict[str, Any]:
    """Búsqueda full-text sobre artículos, devuelve estructura para el frontend."""
    consulta = (query or "").strip()
    if not consulta:
        return {"resultados": [], "total": 0}

    # Pedimos `limit + offset` y aplicamos slice en Python — el servicio
    # subyacente no expone offset y el corpus es chico por query (top-K)
    raw = busqueda_fulltext_service.buscar_articulos(
        db,
        consulta,
        limit=limit + offset,
    )

    total = len(raw)
    pagina = raw[offset : offset + limit]

    # Cargamos los artículos con su norma para obtener campos opcionales
    # (notas, referencias, indexacion) sin volver a hacer 1 query por artículo
    articulo_ids = [UUID(r.articulo_id) for r in pagina]
    detalle_por_id: Dict[UUID, NormaArticulo] = {}
    if articulo_ids:
        rows = (
            db.execute(
                select(NormaArticulo).where(NormaArticulo.id.in_(articulo_ids))
            )
            .scalars()
            .all()
        )
        detalle_por_id = {row.id: row for row in rows}

    resultados: List[Dict[str, Any]] = []
    for r in pagina:
        articulo_uuid = UUID(r.articulo_id)
        detalle = detalle_por_id.get(articulo_uuid)
        resultados.append(
            {
                "id": articulo_uuid,
                "norma_id": UUID(r.norma_id),
                "numero_articulo": r.numero_articulo,
                "titulo": r.titulo,
                "texto": r.texto,
                "notas": detalle.notas if detalle else None,
                "referencias": detalle.referencias if detalle else None,
                "indexacion": detalle.indexacion if detalle else None,
                "ley": {
                    "tipo_norma": r.tipo_norma,
                    "numero": r.numero_norma,
                    "anio": r.anio_norma,
                    "nombre": r.nombre_norma,
                },
                "ranking": round(r.rank, 4),
                "snippet": _extract_snippet(r.texto, consulta),
            }
        )

    return {"resultados": resultados, "total": total}


def obtener_norma(db: Session, norma_id: UUID) -> Optional[Dict[str, Any]]:
    """Detalle completo: norma + artículos + aliases + relaciones (entrantes/salientes)."""
    norma = (
        db.execute(
            select(Norma)
            .where(Norma.id == norma_id, Norma.deleted_at.is_(None))
            .options(selectinload(Norma.articulos))
        )
        .scalars()
        .first()
    )
    if norma is None:
        return None

    # Aliases activos de la norma
    aliases = (
        db.execute(
            select(LeyAlias.alias).where(
                LeyAlias.norma_id == norma_id,
                LeyAlias.deleted_at.is_(None),
            )
        )
        .scalars()
        .all()
    )

    # Relaciones entrantes: otras normas la modifican / derogan / etc.
    entrantes_rows = (
        db.execute(
            select(NormaRelacion)
            .where(NormaRelacion.norma_destino_id == norma_id)
            .options(selectinload(NormaRelacion.norma_origen))
        )
        .scalars()
        .all()
    )

    # Relaciones salientes: esta norma actúa sobre otras
    salientes_rows = (
        db.execute(
            select(NormaRelacion)
            .where(NormaRelacion.norma_origen_id == norma_id)
            .options(selectinload(NormaRelacion.norma_destino))
        )
        .scalars()
        .all()
    )

    def _serializar_relacion(rel: NormaRelacion, otra_norma: Optional[Norma]) -> Dict[str, Any]:
        return {
            "id": rel.id,
            "tipo": rel.tipo_relacion,
            "descripcion": rel.texto_original,
            "norma": _norma_meta(otra_norma) if otra_norma is not None else None,
            "norma_referencia": rel.norma_destino_ref,
            "articulo_origen": rel.articulo_origen,
            "articulo_destino": rel.articulo_destino,
        }

    # Ordenar artículos por numero_articulo (numérico cuando se puede)
    def _articulo_sort_key(a: NormaArticulo):
        try:
            return (0, int(a.numero_articulo))
        except (TypeError, ValueError):
            return (1, a.numero_articulo or "")

    articulos_ordenados = sorted(norma.articulos, key=_articulo_sort_key)
    articulos_serializados = [
        {
            "id": a.id,
            "norma_id": a.norma_id,
            "numero_articulo": a.numero_articulo,
            "titulo": a.titulo,
            "texto": a.texto,
            "notas": a.notas,
            "referencias": a.referencias,
            "indexacion": a.indexacion,
            "ley": _norma_meta(norma),
        }
        for a in articulos_ordenados
    ]

    return {
        "id": norma.id,
        "tipo_norma": norma.tipo_norma,
        "numero": norma.numero,
        "anio": norma.anio,
        "nombre": norma.nombre,
        "fecha_promulgacion": norma.fecha_promulgacion,
        "fecha_publicacion": norma.fecha_publicacion,
        "resumen": None,  # no existe en BD; se deja para futura curaduría
        "aliases": list(aliases),
        "articulos": articulos_serializados,
        "relaciones_entrantes": [
            _serializar_relacion(rel, rel.norma_origen) for rel in entrantes_rows
        ],
        "relaciones_salientes": [
            _serializar_relacion(rel, rel.norma_destino) for rel in salientes_rows
        ],
    }


def resolver_alias(db: Session, query: str) -> Optional[Dict[str, Any]]:
    """Resuelve un alias coloquial a su norma (match exacto sobre alias normalizado)."""
    normalized = normalize_alias_value(query)
    if not normalized:
        return None

    alias_row = (
        db.execute(
            select(LeyAlias)
            .where(
                LeyAlias.alias == normalized,
                LeyAlias.deleted_at.is_(None),
            )
            .options(selectinload(LeyAlias.norma))
        )
        .scalars()
        .first()
    )

    if alias_row is None or alias_row.norma is None:
        return None

    return {
        "norma_id": alias_row.norma_id,
        "norma": _norma_meta(alias_row.norma),
    }


def sugerencias(db: Session, query: str, *, limit: int = 8) -> List[Dict[str, Any]]:
    """Sugerencias de autocomplete sobre aliases. Vacío ⇒ primeros `limit`."""
    consulta = (query or "").strip()
    normalized = normalize_alias_value(consulta)

    stmt = (
        select(LeyAlias)
        .where(LeyAlias.deleted_at.is_(None))
        .options(selectinload(LeyAlias.norma))
        .order_by(LeyAlias.alias.asc())
        .limit(limit)
    )

    if normalized:
        prefix_term = f"{normalized}%"
        contains_term = f"%{normalized}%"
        stmt = (
            select(LeyAlias)
            .where(
                LeyAlias.deleted_at.is_(None),
                or_(
                    LeyAlias.alias.like(prefix_term),
                    LeyAlias.alias.like(contains_term),
                ),
            )
            .options(selectinload(LeyAlias.norma))
            .order_by(LeyAlias.alias.asc())
            .limit(limit)
        )

    rows = db.execute(stmt).scalars().all()

    salida: List[Dict[str, Any]] = []
    for row in rows:
        norma = row.norma
        if norma is None:
            continue
        label = norma.nombre or f"{norma.tipo_norma} {norma.numero}/{norma.anio}"
        subtitle = f"{norma.tipo_norma} {norma.numero}/{norma.anio}"
        salida.append(
            {
                "label": label,
                "subtitle": subtitle,
                "alias": row.alias,
                "norma_id": row.norma_id,
            }
        )

    return salida
