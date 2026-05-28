"""
Tests del servicio de búsqueda híbrida URCDP.

Cobertura: app/services/urcdp_rag_service.py

Mockea httpx (Ollama) y las funciones internas que tocan la BD para que los
tests sean determinísticos y NO requieran ni Ollama ni la tabla
`resoluciones_urcdp` cargada. La fusión RRF, el truncado de contexto y el
manejo degradado se verifican sobre datos sintéticos.
"""
from __future__ import annotations

import uuid
from datetime import date
from unittest.mock import AsyncMock, MagicMock, Mock, patch

import httpx
import pytest

from app.services import urcdp_rag_service as svc
from app.services.urcdp_rag_service import (
    EMBED_DIMS,
    RRF_K,
    buscar_hibrido,
    generar_embedding,
    preparar_contexto,
)


# ─── Helpers ─────────────────────────────────────────────────────────────────


def _fila(numero: str, anio: int, *, tema: str = "consentimiento",
          resultado: str = "dictamen", texto: str = "texto",
          rank: float | None = None, similarity: float | None = None,
          fecha: date | None = None, _id: str | None = None) -> dict:
    """Construye una fila tal como las devuelve la query SQL del servicio."""
    fila: dict = {
        "id": _id or str(uuid.uuid4()),
        "numero": numero,
        "anio": anio,
        "tema": tema,
        "resultado": resultado,
        "fecha_emision": fecha,
        "texto_completo": texto,
    }
    if rank is not None:
        fila["rank"] = rank
    if similarity is not None:
        fila["similarity"] = similarity
    return fila


# ─── 1. RRF: FTS + embeddings se fusionan correctamente ──────────────────────


@pytest.mark.asyncio
async def test_buscar_hibrido_fusiona_fts_y_embeddings_con_rrf():
    """Cuando ambos branches devuelven filas, RRF combina y ordena por score combinado."""
    id_compartido = str(uuid.uuid4())
    id_solo_fts = str(uuid.uuid4())
    id_solo_emb = str(uuid.uuid4())

    filas_fts = [
        _fila("1", 2020, rank=0.9, _id=id_compartido),  # rank 1 en FTS
        _fila("2", 2021, rank=0.5, _id=id_solo_fts),    # rank 2 en FTS
    ]
    filas_vec = [
        _fila("1", 2020, similarity=0.8, _id=id_compartido),  # rank 1 en VEC
        _fila("3", 2022, similarity=0.7, _id=id_solo_emb),    # rank 2 en VEC
    ]

    embedding_fake = [0.1] * EMBED_DIMS

    with patch.object(svc, "_ejecutar_fts", return_value=filas_fts), \
         patch.object(svc, "_ejecutar_vector", return_value=filas_vec), \
         patch.object(svc, "generar_embedding", new=AsyncMock(return_value=embedding_fake)):
        resultados = await buscar_hibrido("query test", db=Mock(), top_k=10)

    # 3 documentos únicos (compartido se fusiona)
    assert len(resultados) == 3

    por_id = {d["id"]: d for d in resultados}

    # El doc compartido obtiene contribución de ambos branches:
    # 1/(60+1) [FTS] + 1/(60+1) [VEC] ≈ 0.03278
    compartido = por_id[id_compartido]
    assert compartido["score_fts"] == pytest.approx(0.9)
    assert compartido["score_embedding"] == pytest.approx(0.8)
    assert compartido["score_rrf"] == pytest.approx(
        round(1 / (RRF_K + 1) + 1 / (RRF_K + 1), 6)
    )

    # Doc sólo en FTS: score_embedding=None, RRF = 1/(60+2)
    solo_fts = por_id[id_solo_fts]
    assert solo_fts["score_fts"] == pytest.approx(0.5)
    assert solo_fts["score_embedding"] is None
    assert solo_fts["score_rrf"] == pytest.approx(round(1 / (RRF_K + 2), 6))

    # Doc sólo en embeddings: score_fts=None
    solo_emb = por_id[id_solo_emb]
    assert solo_emb["score_fts"] is None
    assert solo_emb["score_embedding"] == pytest.approx(0.7)

    # Orden DESC por score_rrf
    scores = [d["score_rrf"] for d in resultados]
    assert scores == sorted(scores, reverse=True)
    # El compartido tiene el RRF más alto
    assert resultados[0]["id"] == id_compartido


# ─── 2. Ollama caído → modo degradado sólo FTS ───────────────────────────────


@pytest.mark.asyncio
async def test_buscar_hibrido_sin_ollama_degrada_a_solo_fts():
    """Si generar_embedding devuelve None, NO se ejecuta la query vector y se devuelven sólo resultados FTS."""
    filas_fts = [
        _fila("1", 2020, rank=0.9),
        _fila("2", 2021, rank=0.5),
    ]
    vector_mock = Mock(return_value=[])

    with patch.object(svc, "_ejecutar_fts", return_value=filas_fts), \
         patch.object(svc, "_ejecutar_vector", new=vector_mock), \
         patch.object(svc, "generar_embedding", new=AsyncMock(return_value=None)):
        resultados = await buscar_hibrido("query test", db=Mock(), top_k=10)

    assert len(resultados) == 2
    # La query vectorial NO debió ejecutarse al no haber embedding del query.
    vector_mock.assert_not_called()
    # Todos sin score_embedding
    for doc in resultados:
        assert doc["score_embedding"] is None
        assert doc["score_fts"] is not None


# ─── 3. FTS sin matches → vienen solo resultados por embeddings ──────────────


@pytest.mark.asyncio
async def test_buscar_hibrido_sin_fts_usa_solo_embeddings():
    """Si FTS devuelve [] pero los embeddings sí, se devuelve sólo el branch vectorial."""
    filas_vec = [
        _fila("9", 2024, similarity=0.85),
        _fila("10", 2024, similarity=0.80),
    ]

    with patch.object(svc, "_ejecutar_fts", return_value=[]), \
         patch.object(svc, "_ejecutar_vector", return_value=filas_vec), \
         patch.object(svc, "generar_embedding", new=AsyncMock(return_value=[0.0] * EMBED_DIMS)):
        resultados = await buscar_hibrido("query", db=Mock(), top_k=5)

    assert len(resultados) == 2
    for doc in resultados:
        assert doc["score_fts"] is None
        assert doc["score_embedding"] is not None


# ─── 4. Ambos branches vacíos → [] sin excepción ─────────────────────────────


@pytest.mark.asyncio
async def test_buscar_hibrido_sin_resultados_retorna_lista_vacia():
    """Cuando FTS y embeddings no encuentran nada, el servicio devuelve [] (no lanza)."""
    with patch.object(svc, "_ejecutar_fts", return_value=[]), \
         patch.object(svc, "_ejecutar_vector", return_value=[]), \
         patch.object(svc, "generar_embedding", new=AsyncMock(return_value=[0.0] * EMBED_DIMS)):
        resultados = await buscar_hibrido("query sin matches", db=Mock(), top_k=8)
    assert resultados == []


@pytest.mark.asyncio
async def test_buscar_hibrido_query_vacio_retorna_lista_vacia():
    """Query vacío o sólo espacios cortocircuita en [] sin tocar BD ni Ollama."""
    assert await buscar_hibrido("", db=Mock(), top_k=8) == []
    assert await buscar_hibrido("   ", db=Mock(), top_k=8) == []


# ─── 5. preparar_contexto: truncado por doc (3000) y total (14000) ───────────


def test_preparar_contexto_trunca_texto_por_documento_y_total():
    """Cada doc se trunca a 3000 chars; el bloque total a 14000 chars (sin partir bloques)."""
    texto_largo = "x" * 5000  # > 3000 chars → se debe truncar
    docs = []
    for i in range(20):  # 20 docs de >3k cada uno → fuerza el corte del total
        docs.append({
            "id": f"doc-{i}",
            "numero": str(i),
            "anio": 2020 + i,
            "tema": "tema",
            "resultado": "resultado",
            "fecha_emision": "2020-01-01",
            "texto_completo": texto_largo,
        })

    contexto = preparar_contexto(docs)

    # Cada bloque debe tener texto truncado con "…" al final
    assert "x" * 3001 not in contexto, "Algún doc no se truncó a 3000 chars"
    assert "…" in contexto, "No aparece el marcador de truncado"
    # El total debe estar dentro del límite duro de 14000
    assert len(contexto) <= svc.CONTEXTO_MAX_CHARS
    # Y debe contener al menos el primer doc
    assert "[Resolución URCDP 0/2020]" in contexto
    # Debe haber cortado antes de meter los 20 docs
    assert contexto.count("[Resolución URCDP") < 20


def test_preparar_contexto_lista_vacia_retorna_string_vacio():
    """Sin documentos, devuelve string vacío."""
    assert preparar_contexto([]) == ""


def test_preparar_contexto_respeta_formato_estructurado():
    """El formato por documento incluye Tema/Resultado/Fecha/Texto y un separador '---'."""
    docs = [{
        "id": "abc",
        "numero": "42",
        "anio": 2024,
        "tema": "consentimiento",
        "resultado": "dictamen",
        "fecha_emision": "2024-03-15",
        "texto_completo": "Cuerpo de la resolución.",
    }]
    ctx = preparar_contexto(docs)
    assert "[Resolución URCDP 42/2024]" in ctx
    assert "Tema: consentimiento" in ctx
    assert "Resultado: dictamen" in ctx
    assert "Fecha: 2024-03-15" in ctx
    assert "Texto: Cuerpo de la resolución." in ctx
    assert "---" in ctx


# ─── 6. generar_embedding: mock de httpx ─────────────────────────────────────


@pytest.mark.asyncio
async def test_generar_embedding_retorna_vector_con_mock_de_httpx():
    """Cuando Ollama responde 200 con un embedding de 768 dims, se devuelve la lista."""
    vector_esperado = [0.1] * EMBED_DIMS

    resp_mock = MagicMock()
    resp_mock.raise_for_status = MagicMock(return_value=None)
    resp_mock.json = MagicMock(return_value={"data": [{"embedding": vector_esperado}]})

    client_mock = MagicMock()
    client_mock.__aenter__ = AsyncMock(return_value=client_mock)
    client_mock.__aexit__ = AsyncMock(return_value=None)
    client_mock.post = AsyncMock(return_value=resp_mock)

    with patch.object(svc.httpx, "AsyncClient", return_value=client_mock):
        embedding = await generar_embedding("hola mundo")

    assert embedding == vector_esperado
    client_mock.post.assert_awaited_once()


@pytest.mark.asyncio
async def test_generar_embedding_retorna_none_si_ollama_timeout():
    """Si httpx levanta TimeoutException, retorna None (modo degradado)."""
    client_mock = MagicMock()
    client_mock.__aenter__ = AsyncMock(return_value=client_mock)
    client_mock.__aexit__ = AsyncMock(return_value=None)
    client_mock.post = AsyncMock(side_effect=httpx.TimeoutException("timeout"))

    with patch.object(svc.httpx, "AsyncClient", return_value=client_mock):
        embedding = await generar_embedding("hola mundo")

    assert embedding is None


@pytest.mark.asyncio
async def test_generar_embedding_retorna_none_si_dimension_incorrecta():
    """Si Ollama devuelve un vector de tamaño inesperado, retorna None."""
    resp_mock = MagicMock()
    resp_mock.raise_for_status = MagicMock(return_value=None)
    resp_mock.json = MagicMock(return_value={"data": [{"embedding": [0.1, 0.2, 0.3]}]})

    client_mock = MagicMock()
    client_mock.__aenter__ = AsyncMock(return_value=client_mock)
    client_mock.__aexit__ = AsyncMock(return_value=None)
    client_mock.post = AsyncMock(return_value=resp_mock)

    with patch.object(svc.httpx, "AsyncClient", return_value=client_mock):
        assert await generar_embedding("query") is None


@pytest.mark.asyncio
async def test_generar_embedding_texto_vacio_retorna_none_sin_llamar_ollama():
    """Con texto vacío no se llama a Ollama y se retorna None."""
    client_mock = MagicMock()
    client_mock.__aenter__ = AsyncMock(return_value=client_mock)
    client_mock.__aexit__ = AsyncMock(return_value=None)
    client_mock.post = AsyncMock()

    with patch.object(svc.httpx, "AsyncClient", return_value=client_mock):
        assert await generar_embedding("") is None
        assert await generar_embedding("   ") is None

    client_mock.post.assert_not_called()
