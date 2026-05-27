"""
Schemas Pydantic para el endpoint RAG jurídico.

El motor RAG recibe una consulta del usuario, recupera documentos relevantes del
corpus jurídico (URCDP / leyes / sentencias) y genera una respuesta con citas
usando un LLM local (Ollama / vLLM).
"""

from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ConsultaRAG(BaseModel):
    """Body del endpoint POST /api/rag/consultar."""

    consulta: str = Field(..., min_length=3, description="Pregunta del usuario.")
    tipo: str = Field(
        "informe",
        description="'informe' (respuesta extensa) o 'repregunta' (respuesta breve sobre contexto previo).",
    )
    conversation_id: Optional[str] = Field(
        None,
        description="ID de conversación previa cuando tipo='repregunta'.",
    )
    modelo: str = Field(
        "qwen3.6:27b",
        description=(
            "Modelo a usar. Modelos Ollama (qwen*, etc.) usan el servidor Ollama; "
            "modelos llama-*-awq usan el servidor vLLM."
        ),
    )


class DocumentoRecuperado(BaseModel):
    """Documento recuperado por la fase de retrieval, incluido como cita."""

    id: str
    numero: Optional[int] = None
    anio: Optional[int] = None
    tema: Optional[str] = None
    resultado: Optional[str] = None
    score_rrf: float = Field(..., description="Score de Reciprocal Rank Fusion.")
    extracto: str = Field(..., description="Primeros ~500 caracteres del texto completo.")

    model_config = ConfigDict(from_attributes=True)


class RespuestaRAG(BaseModel):
    """Respuesta del endpoint POST /api/rag/consultar."""

    respuesta: str
    documentos: List[DocumentoRecuperado]
    modelo_usado: str
    tiempo_busqueda_ms: int
    tiempo_generacion_ms: int
    tipo: str


class RAGHealthResponse(BaseModel):
    """Respuesta del endpoint GET /api/rag/health."""

    bd: bool
    ollama: bool
    vllm: bool
    status: str  # "ok" | "degraded" | "offline"
