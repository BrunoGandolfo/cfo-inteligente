"""
Router FastAPI del motor RAG jurídico.

Endpoints:
- POST /api/rag/consultar — ejecuta el flujo RAG completo (auth requerida).
- GET  /api/rag/health    — chequeo de dependencias (sin auth).

El router queda creado pero NO se registra en main.py; Bruno lo enchufa
manualmente cuando los otros agentes hayan subido sus piezas.
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.logger import get_logger
from app.core.security import get_current_user
from app.models import Usuario
from app.schemas.rag import ConsultaRAG, RAGHealthResponse, RespuestaRAG
from app.services.rag_orchestrator import (
    RAGError,
    chequear_bd,
    chequear_ollama,
    chequear_vllm,
    ejecutar_rag,
)

logger = get_logger(__name__)

router = APIRouter()


@router.post("/consultar", response_model=RespuestaRAG)
async def consultar_rag(
    payload: ConsultaRAG,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user),
) -> RespuestaRAG:
    """Ejecuta el flujo RAG: retrieval + contexto + generación con LLM.

    Cualquier error en el flujo se traduce a HTTPException con el status
    apropiado (503 si el servidor de inferencia no responde, 422 si la consulta
    es inválida, etc.). Nunca devuelve 500 sin contexto.
    """
    try:
        respuesta = await ejecutar_rag(
            consulta=payload.consulta,
            db=db,
            tipo=payload.tipo,
            modelo=payload.modelo,
        )
    except RAGError as exc:
        detail = exc.mensaje
        # 503 → mensaje claro de "servidor de inferencia no disponible"
        if exc.status_code == 503:
            detail = f"Servidor de inferencia no disponible: {exc.mensaje}"
        logger.warning(
            "RAG error usuario=%s status=%d: %s",
            getattr(current_user, "email", "?"),
            exc.status_code,
            exc.mensaje,
        )
        raise HTTPException(status_code=exc.status_code, detail=detail) from exc
    except Exception as exc:  # noqa: BLE001
        logger.exception("RAG fallo no controlado")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error inesperado en RAG: {exc}",
        ) from exc

    return respuesta


@router.get("/health", response_model=RAGHealthResponse)
async def health_rag(db: Session = Depends(get_db)) -> RAGHealthResponse:
    """Health check del RAG. Sin auth.

    Verifica BD (SELECT 1), Ollama (/models), vLLM (/models).
    Status:
        - "ok"        si BD ∧ Ollama.
        - "degraded"  si BD ok pero Ollama caído (vLLM puede salvar parcialmente).
        - "offline"   si BD no responde.
    """
    bd_ok = chequear_bd(db)
    ollama_ok = await chequear_ollama()
    vllm_ok = await chequear_vllm()

    if not bd_ok:
        status_str = "offline"
    elif ollama_ok:
        status_str = "ok"
    else:
        status_str = "degraded"

    return RAGHealthResponse(
        bd=bd_ok,
        ollama=ollama_ok,
        vllm=vllm_ok,
        status=status_str,
    )
