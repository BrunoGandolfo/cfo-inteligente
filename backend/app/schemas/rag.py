"""
Schemas Pydantic para el endpoint RAG jurídico.

El motor RAG recibe una consulta del usuario, recupera documentos relevantes del
corpus jurídico (URCDP / leyes / sentencias) y genera una respuesta con citas
usando un LLM local vía Ollama.
"""

from typing import List, Optional, Union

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
            "Modelo de Ollama a usar para generar la respuesta."
        ),
    )


class DocumentoRecuperado(BaseModel):
    """Documento recuperado por la fase de retrieval, incluido como cita.

    Notas sobre tipos:
      - ``numero`` es ``str`` porque en ``resoluciones_urcdp.numero`` viene
        con formato compuesto tipo "12/018/2018", no es un entero. Antes era
        ``int`` y caía siempre a None por la coerción fallida.
        TODO(rag_orchestrator): la coerción ``int(numero_raw)`` en
        ``backend/app/services/rag_orchestrator.py`` línea ~311 ya no aplica
        y debe limpiarse cuando se toque ese archivo (otro agente lo está
        modificando ahora).
      - ``anio`` acepta ``int`` o ``str`` para tolerar ambas representaciones
        del retrieval; el modelo SQL lo guarda como ``Integer``.
      - ``fecha`` se serializa como string (formato ISO 'YYYY-MM-DD') para no
        forzar parsing en el cliente. La columna en BD es ``Date``.
      - ``extracto`` (no ``texto_extracto``) sigue siendo el nombre del campo
        que el orchestrator pobla con los primeros ~500 chars de
        ``texto_completo``.
    """

    id: str
    numero: Optional[str] = None
    anio: Optional[Union[int, str]] = None
    fecha: Optional[str] = None
    tema: Optional[str] = None
    resultado: Optional[str] = None
    score_rrf: float = Field(..., description="Score de Reciprocal Rank Fusion.")
    extracto: str = Field(..., description="Primeros ~500 caracteres del texto completo.")
    texto_completo: Optional[str] = Field(
        None,
        description="Texto completo de la resolución. Se envía al frontend para expandir.",
    )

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
    status: str  # "ok" | "degraded" | "offline"
