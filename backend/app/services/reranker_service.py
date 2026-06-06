"""Cliente de reranking para reordenar candidatos RAG por relevancia semántica."""
from __future__ import annotations

import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from typing import Any

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

MAX_REQUESTS_SIMULTANEAS = 5
MAX_TIMEOUT_INTERACTIVO_SECONDS = 10.0
RETRY_TIMEOUT_SECONDS = 3.0


@dataclass(frozen=True)
class RerankScore:
    """Score de reranking asociado al índice original del documento."""

    index: int
    score: float


@dataclass(frozen=True)
class RerankResultado:
    """Resultado del intento de reranking."""

    aplicado: bool
    scores: list[RerankScore]
    motivo: str | None = None


class RerankerError(RuntimeError):
    """Error interno del cliente de reranking."""


def _timeout_efectivo(valor_configurado: float) -> float:
    return min(float(valor_configurado), MAX_TIMEOUT_INTERACTIVO_SECONDS)


def _parsear_scores(data: Any, cantidad_textos: int) -> list[RerankScore]:
    if not isinstance(data, dict) or not isinstance(data.get("data"), list):
        raise RerankerError("respuesta sin data[]")

    scores: list[RerankScore] = []
    for item in data["data"]:
        if not isinstance(item, dict):
            raise RerankerError("item de data inválido")
        index = item.get("index")
        score = item.get("score")
        if not isinstance(index, int) or index < 0 or index >= cantidad_textos:
            raise RerankerError(f"index inválido en respuesta: {index!r}")
        if not isinstance(score, int | float):
            raise RerankerError(f"score inválido en respuesta: {score!r}")
        scores.append(RerankScore(index=index, score=float(score)))

    if len(scores) != cantidad_textos:
        raise RerankerError(f"cantidad de scores inválida: {len(scores)} != {cantidad_textos}")

    return sorted(scores, key=lambda item: item.score, reverse=True)


def _post_score(text_1: str, text_2: str | list[str], timeout_seconds: float) -> dict[str, Any]:
    payload = {
        "model": settings.reranker_model,
        "text_1": text_1,
        "text_2": text_2,
    }
    with httpx.Client(timeout=timeout_seconds) as client:
        response = client.post(settings.reranker_url, json=payload)
        response.raise_for_status()
        data = response.json()
    if not isinstance(data, dict):
        raise RerankerError("respuesta no es JSON object")
    return data


def _rerank_batch(query: str, textos: list[str], timeout_seconds: float) -> list[RerankScore]:
    data = _post_score(query, textos, timeout_seconds)
    return _parsear_scores(data, len(textos))


def _rerank_uno(query: str, texto: str, index: int, timeout_seconds: float) -> RerankScore:
    data = _post_score(query, texto, timeout_seconds)
    scores = _parsear_scores(data, 1)
    return RerankScore(index=index, score=scores[0].score)


def _rerank_individual(query: str, textos: list[str], timeout_seconds: float) -> list[RerankScore]:
    scores: list[RerankScore] = []
    with ThreadPoolExecutor(max_workers=MAX_REQUESTS_SIMULTANEAS) as executor:
        futuros = {
            executor.submit(_rerank_uno, query, texto, index, timeout_seconds): index
            for index, texto in enumerate(textos)
        }
        for futuro in as_completed(futuros):
            scores.append(futuro.result())
    return sorted(scores, key=lambda item: item.score, reverse=True)


def rerankear(query: str, textos: list[str]) -> RerankResultado:
    """Reordena documentos por score del reranker; ante error devuelve fallback."""
    query_limpia = (query or "").strip()
    textos_limpios = [(texto or "").strip() for texto in textos]
    if not settings.reranker_enabled:
        return RerankResultado(aplicado=False, scores=[], motivo="disabled")
    if not query_limpia or not textos_limpios:
        return RerankResultado(aplicado=False, scores=[], motivo="empty_input")

    timeout = _timeout_efectivo(settings.reranker_timeout_seconds)
    try:
        return RerankResultado(aplicado=True, scores=_rerank_batch(query_limpia, textos_limpios, timeout))
    except RerankerError as exc:
        logger.warning("Reranker batch no compatible; intento individual acotado: %s", exc)
    except httpx.HTTPStatusError as exc:
        logger.warning("Reranker batch devolvió HTTP %s; intento individual acotado", exc.response.status_code)
    except (httpx.TimeoutException, httpx.RequestError) as exc:
        logger.warning("Reranker no disponible; se conserva orden híbrido original: %s", exc)
        return RerankResultado(aplicado=False, scores=[], motivo="error")

    try:
        scores = _rerank_individual(query_limpia, textos_limpios, min(timeout, RETRY_TIMEOUT_SECONDS))
        return RerankResultado(aplicado=True, scores=scores)
    except Exception as exc:
        logger.warning("Reranker falló; se conserva orden híbrido original: %s", exc)
        return RerankResultado(aplicado=False, scores=[], motivo="error")
