"""
Retriever híbrido para el corpus de resoluciones URCDP.

Estrategia:
  1. Generar embedding del query con Ollama (nomic-embed-text, 768 dims).
  2. Ejecutar EN PARALELO:
       (a) FTS español con websearch_to_tsquery + ts_rank_cd.
       (b) Búsqueda por similitud coseno usando pgvector (`embedding <=> :q_vec`).
     La query a Ollama y la query FTS arrancan en paralelo; cuando Ollama responde
     se lanza la query de similitud sobre el mismo `Session` desde el event loop
     (las queries SQL se serializan en el mismo Session — sólo el HTTP corre
     concurrente).
  3. Fusionar resultados con Reciprocal Rank Fusion (k=60).
  4. Devolver top_k documentos.

Resiliencia:
  - Si Ollama no responde o devuelve error, el sistema sigue funcionando con
    SÓLO el branch FTS (modo degradado). Se loguea warning.
  - Si una query SQL falla, se devuelve lista vacía y se loguea el error.
  - Este servicio NO debe propagar excepciones al caller.

Notas de implementación:
  - La columna `embedding vector(768)` existe en BD (migración d4e5f6a7b8c9)
    pero NO está declarada en el modelo SQLAlchemy `ResolucionUrcdp`. Por eso
    todas las queries que involucran embeddings usan `text()` con SQL crudo y
    casting `::vector`.
  - Se filtra `deleted_at IS NULL` en todas las queries (regla de soft delete).
"""
from __future__ import annotations

import asyncio
import logging
import os
from typing import Any, Dict, List, Optional

import httpx
from sqlalchemy import text
from sqlalchemy.orm import Session

# Importado tal como pide el brief; disponible para callers de FastAPI que
# quieran resolver `db` por su cuenta. El servicio en sí recibe `db` por parámetro.
from app.core.database import get_db  # noqa: F401

logger = logging.getLogger(__name__)


# ─── Configuración ───────────────────────────────────────────────────────────
OLLAMA_BASE_URL = os.getenv("URCDP_RAG_OLLAMA_URL", "http://100.71.155.25:11434/v1")
OLLAMA_API_KEY = os.getenv("URCDP_RAG_OLLAMA_API_KEY", "ollama")
EMBED_MODEL = os.getenv("URCDP_RAG_EMBED_MODEL", "nomic-embed-text")

EMBED_TIMEOUT_SECS = 15
MAX_CHARS_EMBED = 6000          # mismo límite usado en generar_embeddings_urcdp.py
EMBED_DIMS = 768

FTS_LIMIT = 20
VECTOR_LIMIT = 20
RRF_K = 60                       # constante estándar de Reciprocal Rank Fusion

CONTEXTO_MAX_CHARS = 14000
CONTEXTO_TEXTO_POR_DOC = 3000


# ─── 1. Generación de embeddings ─────────────────────────────────────────────


async def generar_embedding(texto: str) -> Optional[List[float]]:
    """
    Genera el embedding de un texto usando Ollama (OpenAI-compatible endpoint).

    Args:
        texto: Query del usuario. Se trunca a MAX_CHARS_EMBED chars antes de enviar.

    Returns:
        Lista de floats de 768 dims o None si la llamada falló o el servidor
        Ollama no está accesible. El caller debe asumir None como "modo degradado
        sólo FTS".
    """
    if not texto or not texto.strip():
        return None

    payload = {
        "model": EMBED_MODEL,
        "input": texto[:MAX_CHARS_EMBED],
    }
    headers = {
        "Authorization": f"Bearer {OLLAMA_API_KEY}",
        "Content-Type": "application/json",
    }
    url = f"{OLLAMA_BASE_URL.rstrip('/')}/embeddings"

    try:
        async with httpx.AsyncClient(timeout=EMBED_TIMEOUT_SECS) as client:
            resp = await client.post(url, json=payload, headers=headers)
            resp.raise_for_status()
            data = resp.json()
    except httpx.TimeoutException:
        logger.warning("Ollama timeout (%ss) generando embedding — degradando a sólo FTS", EMBED_TIMEOUT_SECS)
        return None
    except httpx.HTTPError as exc:
        logger.warning("Ollama HTTP error generando embedding: %s — degradando a sólo FTS", exc)
        return None
    except Exception as exc:  # último recurso; el servicio no debe crashear
        logger.warning("Error inesperado generando embedding: %s — degradando a sólo FTS", exc)
        return None

    try:
        embedding = data["data"][0]["embedding"]
    except (KeyError, IndexError, TypeError):
        logger.warning("Respuesta de Ollama sin embedding parseable: keys=%s", list(data.keys()) if isinstance(data, dict) else type(data))
        return None

    if not isinstance(embedding, list) or len(embedding) != EMBED_DIMS:
        logger.warning(
            "Embedding con dimensión inesperada: got=%s expected=%s",
            len(embedding) if isinstance(embedding, list) else "non-list",
            EMBED_DIMS,
        )
        return None

    return embedding


# ─── 2. Búsqueda híbrida ────────────────────────────────────────────────────


_SQL_FTS = text(
    """
    SELECT
        id,
        numero,
        anio,
        tema,
        resultado,
        fecha AS fecha_emision,
        texto_completo,
        ts_rank_cd(
            to_tsvector('spanish', coalesce(texto_completo, '')),
            websearch_to_tsquery('spanish', :q)
        ) AS rank
    FROM resoluciones_urcdp
    WHERE deleted_at IS NULL
      AND (:tema IS NULL OR tema = :tema)
      AND to_tsvector('spanish', coalesce(texto_completo, ''))
          @@ websearch_to_tsquery('spanish', :q)
    ORDER BY rank DESC
    LIMIT :lim
    """
)


_SQL_VECTOR = text(
    """
    SELECT
        id,
        numero,
        anio,
        tema,
        resultado,
        fecha AS fecha_emision,
        texto_completo,
        1 - (embedding <=> CAST(:q_vec AS vector)) AS similarity
    FROM resoluciones_urcdp
    WHERE deleted_at IS NULL
      AND (:tema IS NULL OR tema = :tema)
      AND embedding IS NOT NULL
    ORDER BY embedding <=> CAST(:q_vec AS vector)
    LIMIT :lim
    """
)


def _vector_literal(emb: List[float]) -> str:
    """pgvector acepta texto tipo '[0.1,0.2,...]' que se castea a `vector`."""
    return "[" + ",".join(f"{x:.7f}" for x in emb) + "]"


def _ejecutar_fts(db: Session, query: str, tema: Optional[str] = None) -> List[Dict[str, Any]]:
    """Ejecuta la query FTS y devuelve filas como dicts. Nunca propaga excepción."""
    try:
        rows = db.execute(_SQL_FTS, {"q": query, "lim": FTS_LIMIT, "tema": tema}).mappings().all()
        return [dict(r) for r in rows]
    except Exception as exc:
        logger.exception("Error en query FTS URCDP: %s", exc)
        try:
            db.rollback()
        except Exception:
            pass
        return []


def _ejecutar_vector(db: Session, embedding: List[float], tema: Optional[str] = None) -> List[Dict[str, Any]]:
    """Ejecuta la query de similitud por embedding. Nunca propaga excepción."""
    try:
        rows = db.execute(
            _SQL_VECTOR,
            {"q_vec": _vector_literal(embedding), "lim": VECTOR_LIMIT, "tema": tema},
        ).mappings().all()
        return [dict(r) for r in rows]
    except Exception as exc:
        logger.exception("Error en query vector URCDP: %s", exc)
        try:
            db.rollback()
        except Exception:
            pass
        return []


def _fusionar_rrf(
    filas_fts: List[Dict[str, Any]],
    filas_vec: List[Dict[str, Any]],
    top_k: int,
) -> List[Dict[str, Any]]:
    """
    Reciprocal Rank Fusion.

    Para cada doc:  score = Σ 1 / (k + rank_en_cada_lista)
    `k = RRF_K` (60). Rank es 1-based.

    El dict resultante incluye:
        score_fts:        ts_rank_cd o None si el doc no estuvo en el branch FTS.
        score_embedding:  similitud coseno (1 - distancia) o None.
        score_rrf:        score combinado.
    """
    por_id: Dict[Any, Dict[str, Any]] = {}

    for rank, fila in enumerate(filas_fts, start=1):
        doc_id = fila["id"]
        doc = dict(fila)
        doc["score_fts"] = float(fila.get("rank") or 0.0)
        doc["score_embedding"] = None
        doc.pop("rank", None)
        doc["_rrf"] = 1.0 / (RRF_K + rank)
        por_id[doc_id] = doc

    for rank, fila in enumerate(filas_vec, start=1):
        doc_id = fila["id"]
        contribucion = 1.0 / (RRF_K + rank)
        if doc_id in por_id:
            por_id[doc_id]["score_embedding"] = float(fila.get("similarity") or 0.0)
            por_id[doc_id]["_rrf"] += contribucion
        else:
            doc = dict(fila)
            doc["score_fts"] = None
            doc["score_embedding"] = float(fila.get("similarity") or 0.0)
            doc.pop("similarity", None)
            doc["_rrf"] = contribucion
            por_id[doc_id] = doc

    ordenados = sorted(por_id.values(), key=lambda d: d["_rrf"], reverse=True)

    salida: List[Dict[str, Any]] = []
    for doc in ordenados[:top_k]:
        doc["score_rrf"] = round(doc.pop("_rrf"), 6)
        # Normalizar UUIDs y dates a tipos serializables sin imponer modelo
        if doc.get("id") is not None:
            doc["id"] = str(doc["id"])
        if doc.get("fecha_emision") is not None:
            doc["fecha_emision"] = doc["fecha_emision"].isoformat() if hasattr(doc["fecha_emision"], "isoformat") else doc["fecha_emision"]
        salida.append(doc)
    return salida


async def buscar_hibrido(query: str, db: Session, top_k: int = 8, tema: Optional[str] = None) -> List[Dict[str, Any]]:
    """
    Retriever híbrido: FTS + similitud coseno fusionados con RRF.

    Lanza la generación del embedding (HTTP a Ollama) y la query FTS en
    paralelo. Cuando el embedding está disponible, ejecuta la query de
    similitud sobre el mismo Session. Si Ollama falla, se devuelve sólo el
    resultado FTS.

    Args:
        query: Texto del usuario en lenguaje natural.
        db: Sesión SQLAlchemy SYNC (se usa con `asyncio.to_thread`).
        top_k: cantidad de documentos a devolver (default 8).
        tema: filtro opcional por tema exacto de resolución; `None` busca en todo el corpus.

    Returns:
        Lista de hasta `top_k` dicts con las claves:
            id, numero, anio, tema, resultado, fecha_emision,
            texto_completo, score_fts, score_embedding, score_rrf
        Lista vacía si no hubo resultados o si fallaron ambos branches.
    """
    if not query or not query.strip():
        return []

    q_limpio = query.strip()

    # Lanzar en paralelo: HTTP a Ollama + query FTS a BD (la BD corre en thread).
    fts_task = asyncio.create_task(asyncio.to_thread(_ejecutar_fts, db, q_limpio, tema))
    emb_task = asyncio.create_task(generar_embedding(q_limpio))

    try:
        embedding = await emb_task
    except Exception as exc:
        logger.warning("Embedding task raised inesperadamente: %s", exc)
        embedding = None

    filas_vec: List[Dict[str, Any]] = []
    if embedding is not None:
        # La query vector va sobre el mismo Session que FTS; espero a que FTS
        # termine antes de lanzar vector para no pisar el cursor del Session.
        try:
            filas_fts = await fts_task
        except Exception as exc:
            logger.exception("FTS task raised: %s", exc)
            filas_fts = []
        try:
            filas_vec = await asyncio.to_thread(_ejecutar_vector, db, embedding, tema)
        except Exception as exc:
            logger.exception("Vector task raised: %s", exc)
            filas_vec = []
    else:
        logger.info("URCDP RAG: corriendo en modo degradado (sólo FTS, sin embeddings)")
        try:
            filas_fts = await fts_task
        except Exception as exc:
            logger.exception("FTS task raised: %s", exc)
            filas_fts = []

    if not filas_fts and not filas_vec:
        return []

    return _fusionar_rrf(filas_fts, filas_vec, top_k)


# ─── 3. Preparación de contexto para el LLM ─────────────────────────────────


def preparar_contexto(documentos: List[Dict[str, Any]]) -> str:
    """
    Arma el bloque de contexto para inyectar en el prompt del LLM.

    Formato por documento:
        [Resolución URCDP {numero}/{anio}]
        Tema: {tema}
        Resultado: {resultado}
        Fecha: {fecha_emision}
        Texto: {texto_completo truncado a 3000 chars}
        ---

    Trunca el contexto total a CONTEXTO_MAX_CHARS para dejar espacio al prompt
    y a la respuesta dentro del context window de 16K. Los documentos que no
    entren se descartan en orden — el caller debería pasar los docs ya ordenados
    por relevancia (es lo que devuelve `buscar_hibrido`).
    """
    if not documentos:
        return ""

    bloques: List[str] = []
    total = 0
    for doc in documentos:
        numero = doc.get("numero") or "s/n"
        anio = doc.get("anio") or "s/a"
        tema = doc.get("tema") or "—"
        resultado = doc.get("resultado") or "—"
        fecha = doc.get("fecha_emision") or "—"
        texto = (doc.get("texto_completo") or "").strip()
        if len(texto) > CONTEXTO_TEXTO_POR_DOC:
            texto = texto[:CONTEXTO_TEXTO_POR_DOC].rstrip() + "…"

        bloque = (
            f"[Resolución URCDP {numero}/{anio}]\n"
            f"Tema: {tema}\n"
            f"Resultado: {resultado}\n"
            f"Fecha: {fecha}\n"
            f"Texto: {texto}\n"
            "---"
        )

        if total + len(bloque) + 1 > CONTEXTO_MAX_CHARS:
            break
        bloques.append(bloque)
        total += len(bloque) + 1

    return "\n".join(bloques)
