"""
Tests del router FastAPI del motor RAG jurídico.

Cobertura: app/api/rag.py

Mockea el orquestador completo (`ejecutar_rag`, `chequear_*`) para no depender
de Ollama ni de la BD real. Sigue el patrón estándar del proyecto:
TestClient + `app.dependency_overrides[get_db|get_current_user]`.
"""
from __future__ import annotations

import uuid
from unittest.mock import AsyncMock, Mock, patch

import pytest
from fastapi.testclient import TestClient

from app.api import rag as rag_router_module
from app.core.database import get_db
from app.core.security import get_current_user
from app.main import app
from app.schemas.rag import DocumentoRecuperado, RespuestaRAG


# ─── Fixtures de auth y client ───────────────────────────────────────────────


@pytest.fixture
def mock_usuario():
    """Usuario autenticado mínimo para pasar el `get_current_user`."""
    u = Mock()
    u.id = uuid.uuid4()
    u.email = "test@cfointeligente.com"
    u.nombre = "Test User"
    u.es_socio = True
    u.activo = True
    return u


@pytest.fixture
def client_autenticado(mock_usuario):
    """TestClient con `get_db` y `get_current_user` mockeados (usuario válido)."""
    mock_db = Mock()

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_current_user] = lambda: mock_usuario
    client = TestClient(app)
    yield client, mock_db, mock_usuario
    app.dependency_overrides.clear()


@pytest.fixture
def client_sin_auth():
    """TestClient sin override de `get_current_user` — requests sin token fallan 401."""
    mock_db = Mock()

    def override_get_db():
        yield mock_db

    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()


# ─── 1. POST /api/rag/consultar con auth válida ──────────────────────────────


def test_post_consultar_con_auth_valida_devuelve_200(client_autenticado):
    """Con usuario autenticado y consulta válida, devuelve 200 con la estructura esperada."""
    client, _mock_db, _usuario = client_autenticado

    respuesta_fake = RespuestaRAG(
        respuesta="Texto de respuesta del LLM.",
        documentos=[
            DocumentoRecuperado(
                id=str(uuid.uuid4()),
                numero="42/2024",  # el schema declara Optional[str]
                anio=2024,
                tema="consentimiento",
                resultado="dictamen",
                score_rrf=0.0321,
                extracto="Extracto de la resolución.",
            )
        ],
        modelo_usado="qwen3.6:27b",
        tiempo_busqueda_ms=120,
        tiempo_generacion_ms=4500,
        tipo="informe",
    )

    with patch.object(
        rag_router_module, "ejecutar_rag",
        new=AsyncMock(return_value=respuesta_fake),
    ):
        res = client.post(
            "/api/rag/consultar",
            json={"consulta": "¿Qué resolvió la URCDP sobre consentimiento?"},
        )

    assert res.status_code == 200, res.text
    body = res.json()
    assert body["respuesta"] == "Texto de respuesta del LLM."
    assert body["modelo_usado"] == "qwen3.6:27b"
    assert body["tipo"] == "informe"
    assert isinstance(body["documentos"], list) and len(body["documentos"]) == 1
    assert body["documentos"][0]["tema"] == "consentimiento"
    assert body["tiempo_busqueda_ms"] == 120
    assert body["tiempo_generacion_ms"] == 4500


# ─── 2. POST /api/rag/consultar sin auth → 401 ───────────────────────────────


def test_post_consultar_sin_auth_devuelve_401(client_sin_auth):
    """Sin Authorization header, la dependencia de auth falla con 401."""
    res = client_sin_auth.post(
        "/api/rag/consultar",
        json={"consulta": "consulta cualquiera"},
    )
    assert res.status_code == 401


# ─── 3. POST /api/rag/consultar con consulta inválida → 422 ──────────────────


def test_post_consultar_con_consulta_muy_corta_devuelve_422(client_autenticado):
    """El schema ConsultaRAG exige min_length=3; Pydantic devuelve 422."""
    client, *_ = client_autenticado

    res = client.post("/api/rag/consultar", json={"consulta": "x"})
    assert res.status_code == 422
    detalle = res.json().get("detail", [])
    # Pydantic debe mencionar el campo `consulta`
    assert any("consulta" in str(d).lower() for d in detalle)


def test_post_consultar_sin_campo_consulta_devuelve_422(client_autenticado):
    """Falta el campo obligatorio `consulta` → 422 de validación."""
    client, *_ = client_autenticado
    res = client.post("/api/rag/consultar", json={})
    assert res.status_code == 422


# ─── 4. GET /api/rag/health ──────────────────────────────────────────────────


def test_get_health_devuelve_200_con_campos_esperados(client_autenticado):
    """El health devuelve status + bd/ollama/vllm aunque las dependencias estén caídas."""
    client, *_ = client_autenticado

    with patch.object(rag_router_module, "chequear_bd", return_value=True), \
         patch.object(rag_router_module, "chequear_ollama", new=AsyncMock(return_value=True)), \
         patch.object(rag_router_module, "chequear_vllm", new=AsyncMock(return_value=False)):
        res = client.get("/api/rag/health")

    assert res.status_code == 200
    body = res.json()
    assert body["bd"] is True
    assert body["ollama"] is True
    assert body["vllm"] is False
    assert body["status"] == "ok"


def test_get_health_devuelve_degraded_si_ollama_caido(client_autenticado):
    """BD viva pero Ollama caído → status='degraded'."""
    client, *_ = client_autenticado

    with patch.object(rag_router_module, "chequear_bd", return_value=True), \
         patch.object(rag_router_module, "chequear_ollama", new=AsyncMock(return_value=False)), \
         patch.object(rag_router_module, "chequear_vllm", new=AsyncMock(return_value=False)):
        res = client.get("/api/rag/health")

    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "degraded"
    assert {"bd", "ollama", "vllm", "status"}.issubset(body.keys())


def test_get_health_devuelve_offline_si_bd_caida(client_autenticado):
    """Sin BD → status='offline' independientemente de los demás."""
    client, *_ = client_autenticado

    with patch.object(rag_router_module, "chequear_bd", return_value=False), \
         patch.object(rag_router_module, "chequear_ollama", new=AsyncMock(return_value=True)), \
         patch.object(rag_router_module, "chequear_vllm", new=AsyncMock(return_value=True)):
        res = client.get("/api/rag/health")

    assert res.status_code == 200
    assert res.json()["status"] == "offline"
