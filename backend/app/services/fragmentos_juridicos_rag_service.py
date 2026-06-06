"""Busqueda hibrida sobre el espacio unificado de fragmentos juridicos."""
from __future__ import annotations

import logging
from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session

from app.core.config import settings
from app.services.embedding_service import EmbeddingError, generar_embedding, vector_literal
from app.services.reranker_service import rerankear

logger = logging.getLogger(__name__)

FTS_LIMIT = 20
VECTOR_LIMIT = 20
RRF_K = 60


_SQL_FTS = text(
    """
    SELECT
        id::text AS id,
        fuente::text AS fuente,
        documento_origen_id::text AS documento_origen_id,
        orden,
        texto,
        texto_contextualizado,
        metadata_cita,
        ts_rank_cd(documento_tsv, websearch_to_tsquery('spanish', :q)) AS rank
    FROM fragmentos_juridicos
    WHERE deleted_at IS NULL
      AND fuente = CAST(:fuente AS fragmento_juridico_fuente)
      AND documento_tsv @@ websearch_to_tsquery('spanish', :q)
    ORDER BY rank DESC
    LIMIT :lim
    """
)


_SQL_VECTOR = text(
    """
    SELECT
        id::text AS id,
        fuente::text AS fuente,
        documento_origen_id::text AS documento_origen_id,
        orden,
        texto,
        texto_contextualizado,
        metadata_cita,
        1 - (embedding <=> CAST(:q_vec AS vector)) AS similarity
    FROM fragmentos_juridicos
    WHERE deleted_at IS NULL
      AND fuente = CAST(:fuente AS fragmento_juridico_fuente)
      AND embedding IS NOT NULL
    ORDER BY embedding <=> CAST(:q_vec AS vector)
    LIMIT :lim
    """
)


def _ejecutar_fts(db: Session, query: str, fuente: str, limit: int = FTS_LIMIT) -> list[dict[str, Any]]:
    try:
        rows = db.execute(_SQL_FTS, {"q": query, "fuente": fuente, "lim": limit}).mappings().all()
        return [dict(row) for row in rows]
    except Exception as exc:
        logger.exception("Error en busqueda FTS de fragmentos_juridicos: %s", exc)
        try:
            db.rollback()
        except Exception:
            pass
        return []


def _ejecutar_vector(
    db: Session,
    embedding: list[float],
    fuente: str,
    limit: int = VECTOR_LIMIT,
) -> list[dict[str, Any]]:
    try:
        rows = db.execute(
            _SQL_VECTOR,
            {"q_vec": vector_literal(embedding), "fuente": fuente, "lim": limit},
        ).mappings().all()
        return [dict(row) for row in rows]
    except Exception as exc:
        logger.exception("Error en busqueda vectorial de fragmentos_juridicos: %s", exc)
        try:
            db.rollback()
        except Exception:
            pass
        return []


def _fusionar_rrf(
    filas_fts: list[dict[str, Any]],
    filas_vec: list[dict[str, Any]],
    top_k: int,
) -> list[dict[str, Any]]:
    fusionados: dict[str, dict[str, Any]] = {}

    def incluir(fila: dict[str, Any], origen: str, rank: int) -> None:
        item_id = fila["id"]
        item = fusionados.setdefault(
            item_id,
            {
                **fila,
                "score_fts": 0.0,
                "score_embedding": 0.0,
                "score_rrf": 0.0,
                "origenes": [],
            },
        )
        item["score_rrf"] += 1.0 / (RRF_K + rank)
        item["origenes"].append(origen)
        if origen == "fts":
            item["score_fts"] = float(fila.get("rank") or 0.0)
        else:
            item["score_embedding"] = float(fila.get("similarity") or 0.0)

    for rank, fila in enumerate(filas_fts, start=1):
        incluir(fila, "fts", rank)
    for rank, fila in enumerate(filas_vec, start=1):
        incluir(fila, "vector", rank)

    return sorted(fusionados.values(), key=lambda item: item["score_rrf"], reverse=True)[:top_k]


def buscar_hibrido_fragmentos(
    query: str,
    db: Session,
    *,
    fuente: str = "NORMATIVA",
    top_k: int | None = None,
    fts_limit: int | None = None,
    vector_limit: int | None = None,
    usar_reranker: bool | None = None,
) -> list[dict[str, Any]]:
    """Busca fragmentos por FTS + similitud coseno y fusiona resultados con RRF."""
    query_limpia = (query or "").strip()
    if not query_limpia:
        return []

    top_final = top_k or settings.rag_top_final
    candidatos_rerank = max(settings.rag_candidatos_rerank, top_final)
    limite_fts = fts_limit or candidatos_rerank
    limite_vector = vector_limit or candidatos_rerank

    filas_fts = _ejecutar_fts(db, query_limpia, fuente, limite_fts)
    try:
        embedding = generar_embedding(query_limpia)
        filas_vec = _ejecutar_vector(db, embedding, fuente, limite_vector)
    except EmbeddingError as exc:
        logger.warning("No se pudo embeber la consulta; usando solo FTS: %s", exc)
        filas_vec = []

    candidatos = _fusionar_rrf(filas_fts, filas_vec, candidatos_rerank)
    if not candidatos:
        return []

    reranker_activo = settings.reranker_enabled if usar_reranker is None else usar_reranker
    if not reranker_activo:
        return candidatos[:top_final]

    textos = [
        (candidato.get("texto_contextualizado") or candidato.get("texto") or "")
        for candidato in candidatos
    ]
    resultado_rerank = rerankear(query_limpia, textos)
    if not resultado_rerank.aplicado:
        logger.warning(
            "Reranker no aplicado (%s); se conserva orden híbrido original",
            resultado_rerank.motivo,
        )
        return candidatos[:top_final]

    por_indice = {score.index: score.score for score in resultado_rerank.scores}
    rerankeados: list[dict[str, Any]] = []
    for indice, candidato in enumerate(candidatos):
        if indice not in por_indice:
            continue
        item = dict(candidato)
        item["score_reranker"] = por_indice[indice]
        rerankeados.append(item)

    return sorted(rerankeados, key=lambda item: item["score_reranker"], reverse=True)[:top_final]
