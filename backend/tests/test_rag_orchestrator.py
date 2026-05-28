"""
Tests del orquestador RAG jurídico.

Cobertura: app/services/rag_orchestrator.py

Mockea httpx y las dependencias del retriever para que los tests no requieran
ni Ollama ni vLLM ni la BD cargada. Verifica:
  - Parseo de respuesta del clasificador (JSON válido / fallback).
  - Selección de servidor (Ollama vs vLLM) según el modelo.
  - Flujo end-to-end de `ejecutar_rag` con mocks de cada paso.
  - Corto-circuito cuando retrieval devuelve 0 docs (sin llamar al LLM).
  - Health checks Ollama/vLLM con mock de httpx.
"""
from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, Mock, patch

import httpx
import pytest

from app.services import rag_orchestrator as orch
from app.services.rag_orchestrator import (
    RAGError,
    _resolver_servidor,
    chequear_ollama,
    chequear_vllm,
    clasificar_consulta,
    ejecutar_rag,
    generar_respuesta,
)


# ─── Helpers ─────────────────────────────────────────────────────────────────


def _doc(num: str = "10/2024", tema: str = "consentimiento") -> dict:
    """Documento sintético tal como lo devuelve buscar_hibrido.

    El `numero` usa formato compuesto ("10/2024") porque coincide con el
    formato real del corpus URCDP y porque evita activar el branch
    `int(numero_raw)` de `_to_documento` (que es un bug pre-existente
    documentado como TODO en `app/schemas/rag.py` — el schema declara
    `numero: Optional[str]` pero el orchestrator intenta castear a int).
    """
    return {
        "id": "doc-1",
        "numero": num,
        "anio": 2024,
        "tema": tema,
        "resultado": "dictamen",
        "fecha_emision": "2024-01-01",
        "texto_completo": "Cuerpo de la resolución.",
        "score_fts": 0.5,
        "score_embedding": 0.7,
        "score_rrf": 0.032,
    }


# ─── 1. clasificar_consulta: JSON válido se parsea correctamente ─────────────


@pytest.mark.asyncio
async def test_clasificar_consulta_parsea_json_valido():
    """Cuando el LLM router devuelve JSON válido, se mergea sobre el default."""
    json_router = (
        '{"tipo":"informe","area":"datos_personales","corpus":["urcdp"],'
        '"queries":["cobranza sanción","empresa cobranza multa"]}'
    )

    with patch.object(orch, "_chat_completions", new=AsyncMock(return_value=json_router)):
        out = await clasificar_consulta("¿Qué sanciones aplicó la URCDP a cobranzas?")

    assert out["tipo"] == "informe"
    assert out["area"] == "datos_personales"
    assert out["corpus"] == ["urcdp"]
    assert out["queries"] == ["cobranza sanción", "empresa cobranza multa"]


# ─── 2. clasificar_consulta: fallback cuando Ollama falla ────────────────────


@pytest.mark.asyncio
async def test_clasificar_consulta_fallback_cuando_ollama_falla():
    """Si _chat_completions levanta RAGError, retorna default con la consulta original."""
    consulta = "consulta original cualquiera"

    with patch.object(
        orch, "_chat_completions",
        new=AsyncMock(side_effect=RAGError("timeout", status_code=503))
    ):
        out = await clasificar_consulta(consulta)

    assert out["tipo"] == "informe"
    assert out["corpus"] == ["urcdp"]
    assert out["queries"] == [consulta]


@pytest.mark.asyncio
async def test_clasificar_consulta_fallback_cuando_json_invalido():
    """Si el router devuelve algo que no es JSON, retorna default."""
    consulta = "otra consulta"

    with patch.object(orch, "_chat_completions", new=AsyncMock(return_value="esto no es json {")):
        out = await clasificar_consulta(consulta)

    assert out["queries"] == [consulta]
    assert out["corpus"] == ["urcdp"]


# ─── 3. ejecutar_rag: flujo completo con mocks ───────────────────────────────


@pytest.mark.asyncio
async def test_ejecutar_rag_flujo_completo_con_mocks(monkeypatch):
    """clasificar → buscar → preparar → generar — verifica el cableado interno."""
    docs_fake = [_doc(num="42/2024"), _doc(num="43/2024")]
    contexto_fake = "[CTX bloque]"
    respuesta_fake = "Respuesta sintética del LLM."

    # El clasificador devuelve la consulta literal → rama de fallback (1 búsqueda sola)
    async def fake_clasificar(consulta):
        return {
            "tipo": "informe",
            "area": None,
            "corpus": ["urcdp"],
            "queries": [consulta],
        }

    fake_buscar = AsyncMock(return_value=docs_fake)
    fake_preparar = Mock(return_value=contexto_fake)
    fake_generar = AsyncMock(return_value=respuesta_fake)

    # urcdp_rag_service.buscar_hibrido y .preparar_contexto se importan
    # dentro de ejecutar_rag → parchearlos en el módulo origen
    import app.services.urcdp_rag_service as urcdp_svc
    monkeypatch.setattr(urcdp_svc, "buscar_hibrido", fake_buscar)
    monkeypatch.setattr(urcdp_svc, "preparar_contexto", fake_preparar)
    monkeypatch.setattr(orch, "clasificar_consulta", fake_clasificar)
    monkeypatch.setattr(orch, "generar_respuesta", fake_generar)

    out = await ejecutar_rag("¿cuál es el deber del responsable?", db=Mock(), tipo="informe", modelo="qwen3.6:27b")

    assert out.respuesta == respuesta_fake
    assert len(out.documentos) == 2
    assert out.modelo_usado == "qwen3.6:27b"
    assert out.tipo == "informe"
    assert out.tiempo_busqueda_ms >= 0
    assert out.tiempo_generacion_ms >= 0

    fake_buscar.assert_awaited_once()
    fake_preparar.assert_called_once_with(docs_fake)
    fake_generar.assert_awaited_once()
    # La consulta ORIGINAL (no reformulada) llega al LLM grande
    _, kwargs = fake_generar.await_args
    assert kwargs["consulta"] == "¿cuál es el deber del responsable?"
    assert kwargs["contexto"] == contexto_fake


# ─── 4. ejecutar_rag: corta temprano cuando retrieval devuelve [] ────────────


@pytest.mark.asyncio
async def test_ejecutar_rag_sin_documentos_no_llama_al_llm(monkeypatch):
    """Si buscar_hibrido devuelve [], se responde con mensaje informativo sin invocar al LLM grande."""
    fake_buscar = AsyncMock(return_value=[])
    fake_preparar = Mock(return_value="")
    fake_generar = AsyncMock(return_value="NO DEBERÍA LLAMARSE")

    async def fake_clasificar(consulta):
        return {"tipo": "informe", "area": None, "corpus": ["urcdp"], "queries": [consulta]}

    import app.services.urcdp_rag_service as urcdp_svc
    monkeypatch.setattr(urcdp_svc, "buscar_hibrido", fake_buscar)
    monkeypatch.setattr(urcdp_svc, "preparar_contexto", fake_preparar)
    monkeypatch.setattr(orch, "clasificar_consulta", fake_clasificar)
    monkeypatch.setattr(orch, "generar_respuesta", fake_generar)

    out = await ejecutar_rag("consulta sin matches", db=Mock())

    assert out.documentos == []
    assert "No se encontraron documentos" in out.respuesta
    fake_generar.assert_not_awaited()
    fake_preparar.assert_not_called()


@pytest.mark.asyncio
async def test_ejecutar_rag_consulta_vacia_lanza_422():
    """Una consulta vacía o blanca tira RAGError(422) — no llega al retrieval."""
    with pytest.raises(RAGError) as exc:
        await ejecutar_rag("   ", db=Mock())
    assert exc.value.status_code == 422


# ─── 5. generar_respuesta: selecciona el server correcto ─────────────────────


def test_resolver_servidor_para_modelo_ollama_apunta_a_ollama():
    """Cualquier modelo qwen* / no-llama-awq cae en Ollama."""
    base_url, api_key = _resolver_servidor("qwen3.6:27b")
    assert base_url == orch.OLLAMA_BASE_URL
    assert api_key == orch.OLLAMA_API_KEY


def test_resolver_servidor_para_modelo_llama_awq_apunta_a_vllm():
    """Modelos llama-*-awq van al servidor vLLM."""
    base_url, api_key = _resolver_servidor("casperhansen/llama-3.3-70b-instruct-awq")
    assert base_url == orch.VLLM_BASE_URL
    assert api_key == orch.VLLM_API_KEY


@pytest.mark.asyncio
async def test_generar_respuesta_usa_base_url_correcta_segun_modelo(monkeypatch):
    """generar_respuesta pasa la base_url adecuada (Ollama o vLLM) a _chat_completions."""
    captura = {}

    async def fake_chat(**kwargs):
        captura.update(kwargs)
        return "OK"

    monkeypatch.setattr(orch, "_chat_completions", fake_chat)

    # Modelo Ollama
    await generar_respuesta("c", "ctx", "informe", "qwen3.6:27b", corpus=["urcdp"])
    assert captura["base_url"] == orch.OLLAMA_BASE_URL

    # Modelo vLLM
    await generar_respuesta("c", "ctx", "informe", "llama-3.3-70b-instruct-awq", corpus=["urcdp"])
    assert captura["base_url"] == orch.VLLM_BASE_URL


# ─── 6. Health checks: Ollama / vLLM con mock de httpx ───────────────────────


@pytest.mark.asyncio
async def test_chequear_ollama_devuelve_true_cuando_responde_2xx():
    """Si /models responde <500, chequear_ollama es True."""
    resp_mock = MagicMock()
    resp_mock.status_code = 200

    client_mock = MagicMock()
    client_mock.__aenter__ = AsyncMock(return_value=client_mock)
    client_mock.__aexit__ = AsyncMock(return_value=None)
    client_mock.get = AsyncMock(return_value=resp_mock)

    with patch.object(orch.httpx, "AsyncClient", return_value=client_mock):
        assert await chequear_ollama() is True


@pytest.mark.asyncio
async def test_chequear_vllm_devuelve_false_cuando_falla_conexion():
    """Si httpx levanta excepción, chequear_vllm es False (no propaga)."""
    client_mock = MagicMock()
    client_mock.__aenter__ = AsyncMock(return_value=client_mock)
    client_mock.__aexit__ = AsyncMock(return_value=None)
    client_mock.get = AsyncMock(side_effect=httpx.ConnectError("connection refused"))

    with patch.object(orch.httpx, "AsyncClient", return_value=client_mock):
        assert await chequear_vllm() is False


@pytest.mark.asyncio
async def test_chequear_ollama_devuelve_false_si_responde_5xx():
    """5xx cuenta como no-disponible — el branch lo trata como degradado."""
    resp_mock = MagicMock()
    resp_mock.status_code = 503

    client_mock = MagicMock()
    client_mock.__aenter__ = AsyncMock(return_value=client_mock)
    client_mock.__aexit__ = AsyncMock(return_value=None)
    client_mock.get = AsyncMock(return_value=resp_mock)

    with patch.object(orch.httpx, "AsyncClient", return_value=client_mock):
        assert await chequear_ollama() is False
