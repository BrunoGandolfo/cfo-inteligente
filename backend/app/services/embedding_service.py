"""Cliente reutilizable de embeddings jurídicos vía Atlas/Ollama OpenAI-compatible."""
from __future__ import annotations

import logging
import os
import time
from dataclasses import dataclass
from typing import Iterable, Sequence

import httpx

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class EmbeddingConfig:
    base_url: str = os.getenv("LEGAL_EMBEDDINGS_BASE_URL", "http://100.71.155.25:11434/v1")
    api_key: str = os.getenv("LEGAL_EMBEDDINGS_API_KEY", "ollama")
    model: str = os.getenv("LEGAL_EMBEDDINGS_MODEL", "nomic-embed-text")
    dimensions: int = int(os.getenv("LEGAL_EMBEDDINGS_DIMS", "768"))
    timeout_seconds: float = float(os.getenv("LEGAL_EMBEDDINGS_TIMEOUT", "30"))
    max_chars: int = int(os.getenv("LEGAL_EMBEDDINGS_MAX_CHARS", "6000"))


class EmbeddingError(RuntimeError):
    """Error recuperable o definitivo al generar embeddings."""


def _embedding_url(base_url: str) -> str:
    return f"{base_url.rstrip('/')}/embeddings"


def generar_embedding(
    texto: str,
    *,
    config: EmbeddingConfig | None = None,
    backoffs: Sequence[int] = (30, 60),
) -> list[float]:
    """Genera un embedding vectorial usando el endpoint /v1/embeddings."""
    cfg = config or EmbeddingConfig()
    contenido = (texto or "").strip()
    if not contenido:
        raise EmbeddingError("texto vacío")

    payload = {
        "model": cfg.model,
        "input": contenido[: cfg.max_chars],
    }
    headers = {
        "Authorization": f"Bearer {cfg.api_key}",
        "Content-Type": "application/json",
    }
    delays: Iterable[int | None] = [*backoffs, None]
    last_error: Exception | None = None

    for attempt, delay in enumerate(delays, start=1):
        try:
            with httpx.Client(timeout=cfg.timeout_seconds) as client:
                response = client.post(_embedding_url(cfg.base_url), json=payload, headers=headers)
                response.raise_for_status()
            data = response.json()
            embedding = data["data"][0]["embedding"]
            if not isinstance(embedding, list) or len(embedding) != cfg.dimensions:
                raise EmbeddingError(
                    f"dimensión inválida: {len(embedding) if isinstance(embedding, list) else 'non-list'}"
                )
            return [float(value) for value in embedding]
        except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError, EmbeddingError) as exc:
            last_error = exc
            if delay is None:
                break
            logger.warning(
                "Fallo generando embedding (intento %s/%s): %s. Reintento en %ss.",
                attempt,
                len(backoffs) + 1,
                exc,
                delay,
            )
            time.sleep(delay)

    raise EmbeddingError(f"No se pudo generar embedding: {last_error}") from last_error


def vector_literal(embedding: Sequence[float]) -> str:
    """Formato textual aceptado por pgvector para CAST(:value AS vector)."""
    return "[" + ",".join(f"{float(value):.8f}" for value in embedding) + "]"
