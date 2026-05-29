"""
Orquestador RAG jurídico — conecta retrieval, prompt y LLM local.

Flujo:
1. ``clasificar_consulta`` — modelo liviano (mistral-small) decide tipo/corpus.
2. ``buscar_hibrido`` (urcdp_rag_service) — recupera top-k docs por RRF.
3. ``preparar_contexto`` (urcdp_rag_service) — arma el contexto textual.
4. ``generar_respuesta`` — LLM grande vía Ollama.

Para v1 la generación va por Ollama.
Todas las llamadas a LLM son async vía httpx.
"""

from __future__ import annotations

import json
import re
import time
from typing import Any, Dict, List, Optional

import httpx
from sqlalchemy.orm import Session

from app.core.logger import get_logger
from app.schemas.rag import DocumentoRecuperado, RespuestaRAG

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# Configuración de servidores LLM
# ---------------------------------------------------------------------------

OLLAMA_BASE_URL = "http://100.71.155.25:11434/v1"
OLLAMA_API_KEY = "ollama"

MODELO_ROUTER = "mistral-small"
MODELO_GENERACION_DEFAULT = "qwen3.6:27b"
MODELO_VLLM = "llama3.3:70b-instruct-q4_K_M"

TIMEOUT_ROUTER_S = 15
TIMEOUT_INFORME_S = 120
TIMEOUT_REPREGUNTA_S = 90
TIMEOUT_HEALTH_S = 3
# Pre-warm: cold start de mistral-small en Ollama puede tardar 15-30s al cargar
# pesos en VRAM. Best-effort, no afecta el resultado del health check.
TIMEOUT_PREWARM_S = 30

MAX_TOKENS_INFORME = 4000
MAX_TOKENS_REPREGUNTA = 3000
TEMPERATURE = 0.3


def _strip_thinking(text: str) -> str:
    """Elimina prefijos de 'thinking' que algunos modelos anteponen a la respuesta.

    Qwen 3.x y otros modelos a veces generan bloques de razonamiento
    ("Here's a thinking process:", "<think>...</think>", "Thinking Process:")
    antes de la respuesta real. Esta función los detecta y elimina.
    """
    if not text or len(text) < 50:
        return text or ""

    # Caso 1: tags <think>...</think>
    think_end = text.find("</think>")
    if think_end != -1:
        return text[think_end + 8:].strip()

    # Caso 2: "Here's a thinking process:" o "Thinking Process:" como prefijo
    thinking_markers = [
        "here's a thinking process",
        "thinking process:",
        "here's my thinking",
        "let me think",
        "my thinking:",
        "analyze user input",
        "step 1:",
        "step-by-step",
        "i need to",
        "i'll analyze",
        "i will analyze",
        "let me analyze",
        "draft construction",
        "apply method",
        "key elements:",
        "core issue:",
    ]

    text_lower = text[:300].lower()
    has_thinking = any(marker in text_lower for marker in thinking_markers)

    if not has_thinking:
        return text

    # Buscar TODAS las ocurrencias del inicio del informe jurídico
    # y usar la ÚLTIMA (la real siempre viene después del thinking)
    patron = re.compile(
        r'(?:^|\n)\s*(?:'
        r'(?:1[\.\)]\s*[Rr]esumen)|'
        r'(?:\*\*1[\.\)]\s*[Rr]esumen)|'
        r'(?:[Rr]esumen\s+ejecutivo)|'
        r'(?:\*\*[Rr]esumen\s+ejecutivo)|'
        r'(?:#{1,3}\s*(?:1[\.\)]?\s*)?[Rr]esumen)'
        r')',
        re.IGNORECASE,
    )
    matches = list(patron.finditer(text))
    if matches:
        # Usar la ÚLTIMA ocurrencia — la respuesta real siempre viene al final
        last_match = matches[-1]
        return text[last_match.start():].strip()

    # Si no encontramos un heading claro, buscar doble newline después
    # de al menos 200 chars (el thinking suele ser largo)
    doble_nl = text.find("\n\n", 200)
    if doble_nl != -1 and doble_nl < len(text) - 100:
        return text[doble_nl:].strip()

    # Último recurso: devolver tal cual
    return text


# Mapeo de keywords a temas de la BD resoluciones_urcdp.
# Se evalúa en orden; el primero que matchee gana.
_TEMA_KEYWORDS: list[tuple[str, list[str]]] = [
    ("cobranza", ["cobranza", "cobranzas", "cobro", "cobros", "moroso", "morosos", "deuda impaga", "deuda", "deudas", "deudor", "deudora", "acreedor", "intimación", "intimacion"]),
    ("videovigilancia", ["videovigilancia", "cámara", "cámaras de seguridad", "video vigilancia"]),
    ("marketing", ["marketing", "spam", "publicidad", "correo no solicitado", "email marketing"]),
    ("salud", ["salud", "médico", "historia clínica", "paciente", "datos de salud"]),
    ("laboral", ["laboral", "empleado", "trabajador", "empleo", "relación laboral"]),
    ("consentimiento", ["consentimiento", "autorización", "consentir"]),
    ("datos_sensibles", ["datos sensibles", "dato sensible", "orientación sexual", "religión", "afiliación sindical"]),
    ("seguridad_informatica", ["seguridad informática", "brecha", "filtración", "hackeo", "vulnerabilidad"]),
    ("seguridad_publica", ["seguridad pública", "cédula", "documento identidad"]),
    ("transferencia_internacional", ["transferencia internacional", "datos al exterior", "exportación de datos"]),
    ("inscripcion_bd", ["inscripción", "registro base de datos", "inscribir base"]),
    ("telecomunicaciones", ["telecomunicaciones", "telefonía", "operador telefónico"]),
    ("financiero", ["financiero", "banco", "tarjeta de crédito", "datos financieros"]),
    ("clearing", ["clearing", "infocorp", "buró de crédito", "crediticio"]),
]


def _detectar_tema_keywords(consulta: str) -> Optional[str]:
    """Detecta tema de la BD por coincidencia de keywords en la consulta.

    Retorna el primer tema que matchee, o None.
    """
    q = consulta.lower()
    for tema, keywords in _TEMA_KEYWORDS:
        if any(kw in q for kw in keywords):
            return tema
    return None


class RAGError(Exception):
    """Error de orquestación RAG. El router lo traduce a HTTP."""

    def __init__(self, mensaje: str, status_code: int = 500):
        super().__init__(mensaje)
        self.mensaje = mensaje
        self.status_code = status_code


# ---------------------------------------------------------------------------
# Selección de servidor según modelo solicitado
# ---------------------------------------------------------------------------


def _resolver_servidor(modelo: str) -> tuple[str, str]:
    """Devuelve (base_url, api_key) para el modelo pedido.

    Se mantiene por compatibilidad con callers existentes; todos los modelos
    se resuelven contra Ollama.
    """
    return OLLAMA_BASE_URL, OLLAMA_API_KEY


# ---------------------------------------------------------------------------
# Llamada genérica a chat/completions OpenAI-compatible
# ---------------------------------------------------------------------------


async def _chat_completions(
    *,
    base_url: str,
    api_key: str,
    modelo: str,
    messages: List[Dict[str, str]],
    max_tokens: int,
    temperature: float,
    timeout_s: int,
    response_format_json: bool = False,
) -> str:
    """POST {base_url}/chat/completions. Devuelve el texto del primer choice.

    Levanta RAGError con status 503 ante fallo de conexión/timeout.
    """
    payload: Dict[str, Any] = {
        "model": modelo,
        "messages": messages,
        "max_tokens": max_tokens,
        "temperature": temperature,
    }
    if response_format_json:
        payload["response_format"] = {"type": "json_object"}

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    url = f"{base_url}/chat/completions"
    try:
        async with httpx.AsyncClient(timeout=timeout_s) as client:
            response = await client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
    except httpx.TimeoutException as exc:
        raise RAGError(
            f"Timeout al consultar el servidor de inferencia ({timeout_s}s).",
            status_code=503,
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise RAGError(
            f"Servidor de inferencia respondió {exc.response.status_code}: "
            f"{exc.response.text[:200]}",
            status_code=502,
        ) from exc
    except httpx.HTTPError as exc:
        raise RAGError(
            f"Servidor de inferencia no disponible: {exc}",
            status_code=503,
        ) from exc

    try:
        msg = data["choices"][0]["message"]
        # Fallback defensivo: si `content` viene vacío/None (caso típico de
        # Qwen thinking mode cuando /no_think no surtió efecto), tomamos el
        # `reasoning` como respaldo para no perder la respuesta.
        return msg.get("content") or msg.get("reasoning", "")
    except (KeyError, IndexError, TypeError) as exc:
        raise RAGError(
            "Respuesta del LLM con formato inesperado (sin choices[0].message.content).",
            status_code=502,
        ) from exc


# ---------------------------------------------------------------------------
# Paso 1: clasificación rápida
# ---------------------------------------------------------------------------


# Stopwords aplicadas al fallback sin LLM. Conserva sustantivos y verbos
# relevantes, descarta interrogativos, auxiliares, artículos y preposiciones.
_STOPWORDS_FALLBACK = frozenset({
    "qué", "que", "cómo", "como", "cuál", "cual", "dónde", "donde",
    "cuándo", "cuando", "por", "ha", "han", "las", "los",
    "una", "un", "de", "del", "en", "al", "a", "la", "el", "y", "o",
    "se", "con", "para", "es", "son", "fue", "su", "sus",
})


def _normalizar_palabra(palabra: str) -> str:
    """Lowercase + strip de signos de puntuación e interrogación habituales."""
    return palabra.strip().lower().strip("¿?¡!.,;:()[]\"'«»")


def _construir_variantes_fallback(consulta: str) -> List[str]:
    """Genera hasta 3 queries de fallback sin LLM.

    Devuelve la consulta original más:
      - V1: las primeras 3-4 palabras de contenido (no stopwords).
      - V2: la consulta sin signos de interrogación ni stopwords.

    Filtra duplicados (case-insensitive) para no inflar la búsqueda con la
    misma cadena dos veces.
    """
    consulta_limpia = consulta.strip()
    palabras = [p for p in consulta_limpia.split() if p.strip()]
    normalizadas = [_normalizar_palabra(p) for p in palabras]
    contenidas = [n for n in normalizadas if n and n not in _STOPWORDS_FALLBACK]

    variante_keywords = " ".join(contenidas[:4])
    variante_sin_stop = " ".join(contenidas)

    variantes: List[str] = []
    vistos = set()
    for candidato in (consulta_limpia, variante_keywords, variante_sin_stop):
        clave = candidato.strip().lower()
        if not clave or clave in vistos:
            continue
        variantes.append(candidato)
        vistos.add(clave)
    return variantes


def _default_classification(consulta: str) -> Dict[str, Any]:
    """Construye el default de clasificación con variantes de fallback."""
    return {
        "tipo": "informe",
        "area": None,
        "corpus": ["urcdp"],
        "queries": _construir_variantes_fallback(consulta),
    }


async def clasificar_consulta(consulta: str) -> Dict[str, Any]:
    """Clasifica la consulta usando un modelo liviano.

    Espera del LLM un JSON con campos al menos: ``tipo``, ``area``, ``corpus``,
    ``queries``. Si Ollama no responde, devuelve timeout, o el JSON está mal
    formado, devuelve un default seguro con la consulta original + 2 variantes
    sin LLM (multi-query incluso sin clasificador).

    Args:
        consulta: pregunta literal del usuario.

    Returns:
        Dict con claves: ``tipo``, ``area``, ``corpus``, ``queries``.
    """
    default = _default_classification(consulta)

    try:
        from app.core.legal_prompts import QUERY_CLASSIFIER_PROMPT
    except ImportError:
        logger.warning(
            "Clasificador fallback (legal_prompts no disponible): %d queries generadas.",
            len(default["queries"]),
        )
        return default

    messages = [
        {"role": "system", "content": QUERY_CLASSIFIER_PROMPT},
        {"role": "user", "content": consulta + "\n\n/no_think"},
    ]

    # Único intento con timeout corto: mistral-small se asume pre-cargado por el
    # health check. Si falla, no reintentamos — vamos directo al fallback.
    try:
        raw = await _chat_completions(
            base_url=OLLAMA_BASE_URL,
            api_key=OLLAMA_API_KEY,
            modelo=MODELO_ROUTER,
            messages=messages,
            max_tokens=1000,
            temperature=0.0,
            timeout_s=TIMEOUT_ROUTER_S,
            response_format_json=True,
        )
    except RAGError as exc:
        motivo = "timeout" if "timeout" in exc.mensaje.lower() else "error conexión"
        logger.warning(
            "Clasificador fallback (%s): %s — %d queries generadas.",
            motivo,
            exc.mensaje,
            len(default["queries"]),
        )
        return default

    try:
        logger.debug("Clasificador raw response: %.500s", raw)
        parsed = json.loads(raw)
    except json.JSONDecodeError:
        # Intento 2: el modelo puede haber envuelto el JSON en texto de
        # pensamiento ("Thinking Process: ... {json} ..."). Extraemos.
        match = re.search(r'\{[^{}]*("tipo"|"area"|"tema_db")[^{}]*\}', raw, re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group())
                logger.info(
                    "Clasificador recuperado por extracción regex: tipo=%s tema_db=%s",
                    parsed.get("tipo"), parsed.get("tema_db"),
                )
                resultado = {**default, **(parsed if isinstance(parsed, dict) else {})}
                if not isinstance(resultado.get("corpus"), list) or not resultado["corpus"]:
                    resultado["corpus"] = default["corpus"]
                if not isinstance(resultado.get("queries"), list) or not resultado["queries"]:
                    resultado["queries"] = default["queries"]
                return resultado
            except json.JSONDecodeError:
                pass

        logger.warning(
            "Clasificador fallback (JSON inválido): %.300s — %d queries generadas.",
            raw,
            len(default["queries"]),
        )
        return default

    # Normalización + merge con defaults para tolerar campos faltantes.
    resultado = {**default, **(parsed if isinstance(parsed, dict) else {})}
    if not isinstance(resultado.get("corpus"), list) or not resultado["corpus"]:
        resultado["corpus"] = default["corpus"]
    if not isinstance(resultado.get("queries"), list) or not resultado["queries"]:
        resultado["queries"] = default["queries"]

    logger.info(
        "Clasificador OK: tipo=%s area=%s corpus=%s queries=%d",
        resultado.get("tipo"),
        resultado.get("area"),
        resultado.get("corpus"),
        len(resultado["queries"]),
    )
    return resultado


# ---------------------------------------------------------------------------
# Paso 4: generación
# ---------------------------------------------------------------------------


def _elegir_system_prompt(corpus: List[str]) -> str:
    """Elige SYSTEM_PROMPT_RAG_URCDP si el corpus es solo URCDP, sino GENERAL.

    Tolera ausencia del módulo legal_prompts devolviendo un prompt mínimo.
    """
    try:
        from app.core.legal_prompts import (
            SYSTEM_PROMPT_RAG_GENERAL,
            SYSTEM_PROMPT_RAG_URCDP,
        )
    except ImportError:
        logger.warning("legal_prompts no disponible; usando prompt fallback.")
        return (
            "Sos un asistente jurídico. Respondé en base al CONTEXTO que se te "
            "provee. Si la información no está en el contexto, decilo. "
            "CONTEXTO:\n{contexto_documentos}\n\nCONSULTA:\n{consulta_usuario}"
        )

    corpus_set = {c.lower() for c in (corpus or [])}
    if corpus_set <= {"urcdp"}:
        return SYSTEM_PROMPT_RAG_URCDP
    return SYSTEM_PROMPT_RAG_GENERAL


async def generar_respuesta(
    consulta: str,
    contexto: str,
    tipo: str,
    modelo: str,
    corpus: Optional[List[str]] = None,
) -> str:
    """Llama al LLM grande con el system prompt + contexto + consulta.

    Args:
        consulta: pregunta literal del usuario.
        contexto: bloque de texto preparado por ``preparar_contexto``.
        tipo: ``"informe"`` o ``"repregunta"`` — determina max_tokens y timeout.
        modelo: id del modelo de Ollama.
        corpus: corpus involucrados — selecciona el system prompt.

    Returns:
        Texto plano de la respuesta del LLM.
    """
    system_template = _elegir_system_prompt(corpus or ["urcdp"])
    try:
        system_content = system_template.format(
            contexto_documentos=contexto,
            consulta_usuario=consulta,
            historial_conversacion="",
        )
    except (KeyError, IndexError):
        # Si el prompt no tiene placeholders, lo dejamos como está.
        system_content = system_template

    messages = [
        {"role": "system", "content": system_content},
        # /no_think: directiva oficial de Qwen 3.x para desactivar el thinking
        # mode (que enviaría toda la respuesta al campo `reasoning` en vez de
        # `content`). El system prompt URCDP nuevo es lo bastante complejo
        # como para activarlo en algunos modelos.
        {"role": "user", "content": consulta + "\n\nRespondé en español rioplatense.\n/no_think"},
    ]

    es_informe = (tipo or "informe").lower() == "informe"
    max_tokens = MAX_TOKENS_INFORME if es_informe else MAX_TOKENS_REPREGUNTA
    timeout_s = TIMEOUT_INFORME_S if es_informe else TIMEOUT_REPREGUNTA_S
    base_url, api_key = _resolver_servidor(modelo)

    raw_response = await _chat_completions(
        base_url=base_url,
        api_key=api_key,
        modelo=modelo,
        messages=messages,
        max_tokens=max_tokens,
        temperature=TEMPERATURE,
        timeout_s=timeout_s,
    )
    return _strip_thinking(raw_response)


# ---------------------------------------------------------------------------
# Orquestador principal
# ---------------------------------------------------------------------------


def _extracto(texto: Optional[str], limite: int = 500) -> str:
    if not texto:
        return ""
    texto_limpio = str(texto).strip()
    if len(texto_limpio) <= limite:
        return texto_limpio
    return texto_limpio[:limite].rstrip() + "…"


def _to_documento(doc: Dict[str, Any]) -> DocumentoRecuperado:
    """Convierte el dict devuelto por buscar_hibrido() a DocumentoRecuperado.

    Es tolerante con claves faltantes: tema/resultado pueden venir como None.
    El extracto se computa desde ``texto_completo`` o ``extracto`` si vienen.
    """
    texto_base = doc.get("extracto") or doc.get("texto_completo") or doc.get("texto") or ""
    # `numero` en `resoluciones_urcdp` es VARCHAR con formato compuesto del
    # tipo "12/018/2018"; el schema `DocumentoRecuperado.numero` declara
    # `Optional[str]`. Castear a `int()` rompía silenciosamente esos casos y
    # el frontend terminaba mostrando "Resolución <anio>" sin número.
    numero_raw = doc.get("numero")
    numero_val: Optional[str] = (
        str(numero_raw) if numero_raw not in (None, "") else None
    )
    anio_raw = doc.get("anio")
    try:
        anio_val: Optional[int] = int(anio_raw) if anio_raw not in (None, "") else None
    except (TypeError, ValueError):
        anio_val = None
    return DocumentoRecuperado(
        id=str(doc.get("id", "")),
        numero=numero_val,
        anio=anio_val,
        tema=doc.get("tema"),
        resultado=doc.get("resultado"),
        score_rrf=float(doc.get("score_rrf") or doc.get("score") or 0.0),
        extracto=_extracto(texto_base, 500),
        texto_completo=texto_base,
    )


async def ejecutar_rag(
    consulta: str,
    db: Session,
    tipo: str = "informe",
    modelo: str = MODELO_GENERACION_DEFAULT,
) -> RespuestaRAG:
    """Orquesta el flujo RAG completo: retrieval + contexto + generación.

    Mide y loguea los tiempos parciales. Cualquier paso que falle se traduce a
    ``RAGError`` con un status HTTP apropiado para que el router lo serialice.

    Args:
        consulta: pregunta del usuario.
        db: sesión SQLAlchemy abierta.
        tipo: ``"informe"`` o ``"repregunta"``.
        modelo: id del modelo de generación (decide servidor).

    Returns:
        RespuestaRAG con respuesta del LLM, documentos citados y métricas.
    """
    if not consulta or not consulta.strip():
        raise RAGError("La consulta no puede estar vacía.", status_code=422)

    consulta = consulta.strip()
    logger.info("RAG inicio | tipo=%s modelo=%s consulta=%r", tipo, modelo, consulta[:120])

    # --- Retrieval -----------------------------------------------------------
    try:
        from app.services.urcdp_rag_service import buscar_hibrido, preparar_contexto
    except ImportError as exc:
        raise RAGError(
            "Servicio de retrieval URCDP no disponible (urcdp_rag_service).",
            status_code=503,
        ) from exc

    t0 = time.perf_counter()

    # Paso 1: clasificar la consulta. El clasificador (mistral-small) reformula la
    # pregunta del abogado en queries cortas optimizadas para FTS. Internamente
    # ya maneja timeout (10s) y errores devolviendo un default con queries=[consulta]
    # — aún así envolvemos la llamada por defensa para que ningún fallo del
    # clasificador interrumpa el pipeline principal.
    try:
        classification = await clasificar_consulta(consulta)
    except Exception as exc:
        logger.warning(
            "Clasificador lanzó excepción inesperada (%s); continuando con consulta original.",
            exc,
        )
        classification = {"queries": [consulta]}

    queries_raw = classification.get("queries") if isinstance(classification, dict) else None

    # Capa 1: tema_db del clasificador (campo nuevo, valores reales de la BD)
    tema_filtro = classification.get("tema_db") if isinstance(classification, dict) else None
    if tema_filtro and isinstance(tema_filtro, str) and tema_filtro.strip():
        tema_filtro = tema_filtro.strip().lower()
    else:
        tema_filtro = None

    # Capa 2: fallback a detección por keywords si el clasificador no devolvió tema_db
    if tema_filtro is None:
        tema_filtro = _detectar_tema_keywords(consulta)

    # Normalizar: "general", "otro" o vacío no filtran
    if tema_filtro in (None, "", "general", "otro"):
        tema_filtro = None

    queries: List[str] = [
        q.strip() for q in (queries_raw or []) if isinstance(q, str) and q.strip()
    ]
    logger.info("RAG tema_filtro: %s", tema_filtro)
    logger.info("RAG queries clasificadas: %s", queries or [consulta])

    # Si el clasificador no devolvió queries o devolvió solamente la consulta
    # literal (su default de fallback), usamos la pregunta original con el top_k
    # estándar. Si reformuló, hacemos búsqueda por cada sub-query y mergeamos
    # quedándonos con el mejor score_rrf por documento.
    es_fallback = (not queries) or queries == [consulta]
    try:
        if es_fallback:
            documentos_raw: List[Dict[str, Any]] = await buscar_hibrido(
                query=consulta, db=db, top_k=12, tema=tema_filtro
            )
        else:
            por_id: Dict[str, Dict[str, Any]] = {}
            for sub_query in queries:
                try:
                    parciales = await buscar_hibrido(
                        query=sub_query, db=db, top_k=8, tema=tema_filtro
                    )
                except Exception as exc:
                    logger.warning(
                        "buscar_hibrido falló para sub-query %r: %s",
                        sub_query[:80],
                        exc,
                    )
                    continue
                for doc in parciales:
                    doc_id = str(doc.get("id") or "")
                    if not doc_id:
                        continue
                    score = float(doc.get("score_rrf") or 0.0)
                    actual = por_id.get(doc_id)
                    if actual is None or score > float(actual.get("score_rrf") or 0.0):
                        por_id[doc_id] = doc
            documentos_raw = sorted(
                por_id.values(),
                key=lambda d: float(d.get("score_rrf") or 0.0),
                reverse=True,
            )[:15]
    except Exception as exc:
        logger.exception("Error en buscar_hibrido")
        raise RAGError(f"Falló la búsqueda de documentos: {exc}", status_code=500) from exc

    tiempo_busqueda_ms = int((time.perf_counter() - t0) * 1000)
    logger.info("RAG retrieval | docs=%d tiempo=%dms", len(documentos_raw), tiempo_busqueda_ms)

    if not documentos_raw:
        # Sin documentos no llamamos al LLM — gastaría tokens para responder
        # genéricamente. Avisamos al usuario con un 200 informativo.
        return RespuestaRAG(
            respuesta=(
                "No se encontraron documentos relevantes para esta consulta en el "
                "corpus disponible. Probá reformular la pregunta o usar términos "
                "más específicos."
            ),
            documentos=[],
            modelo_usado=modelo,
            tiempo_busqueda_ms=tiempo_busqueda_ms,
            tiempo_generacion_ms=0,
            tipo=tipo,
        )

    # --- Contexto ------------------------------------------------------------
    try:
        contexto = preparar_contexto(documentos_raw)
    except Exception as exc:
        logger.exception("Error en preparar_contexto")
        raise RAGError(f"Falló la preparación del contexto: {exc}", status_code=500) from exc

    # --- Generación ----------------------------------------------------------
    t0 = time.perf_counter()
    try:
        respuesta_texto = await generar_respuesta(
            consulta=consulta,
            contexto=contexto,
            tipo=tipo,
            modelo=modelo,
            corpus=["urcdp"],
        )
    except RAGError:
        raise
    except Exception as exc:
        logger.exception("Error en generar_respuesta")
        raise RAGError(f"Falló la generación: {exc}", status_code=500) from exc
    tiempo_generacion_ms = int((time.perf_counter() - t0) * 1000)
    logger.info(
        "RAG generación | modelo=%s tiempo=%dms tokens_aprox=%d",
        modelo,
        tiempo_generacion_ms,
        len(respuesta_texto.split()),
    )

    documentos = [_to_documento(d) for d in documentos_raw]

    return RespuestaRAG(
        respuesta=respuesta_texto,
        documentos=documentos,
        modelo_usado=modelo,
        tiempo_busqueda_ms=tiempo_busqueda_ms,
        tiempo_generacion_ms=tiempo_generacion_ms,
        tipo=tipo,
    )


# ---------------------------------------------------------------------------
# Health checks
# ---------------------------------------------------------------------------


async def _ping_openai_compat(base_url: str, api_key: str) -> bool:
    """Ping al endpoint /models. True si responde 2xx en <TIMEOUT_HEALTH_S."""
    url = f"{base_url}/models"
    headers = {"Authorization": f"Bearer {api_key}"}
    try:
        async with httpx.AsyncClient(timeout=TIMEOUT_HEALTH_S) as client:
            r = await client.get(url, headers=headers)
            return r.status_code < 500
    except Exception:
        return False


async def _prewarm_router() -> None:
    """Best-effort: dispara un request mínimo a ``MODELO_ROUTER``.

    Fuerza que Ollama cargue mistral-small en VRAM para que la primera consulta real
    no pague el cold start (15-30s). Cualquier fallo se loguea pero no se
    propaga — el health check no debe romperse si el modelo aún no está
    descargado o si el cold start excede ``TIMEOUT_PREWARM_S``.
    """
    try:
        await _chat_completions(
            base_url=OLLAMA_BASE_URL,
            api_key=OLLAMA_API_KEY,
            modelo=MODELO_ROUTER,
            messages=[{"role": "user", "content": "test"}],
            max_tokens=1,
            temperature=0.0,
            timeout_s=TIMEOUT_PREWARM_S,
        )
        logger.info("Pre-warm de %s completado.", MODELO_ROUTER)
    except Exception as exc:
        # Captura amplia a propósito: pre-warm no debe afectar al caller.
        logger.warning("Pre-warm de %s falló (no crítico): %s", MODELO_ROUTER, exc)


async def chequear_ollama() -> bool:
    """True si el servidor Ollama responde al endpoint /models.

    Además dispara un pre-warm de ``MODELO_ROUTER`` (max_tokens=1) para
    forzar la carga en VRAM. El pre-warm es best-effort: si falla, sólo se
    loguea — el booleano devuelto depende exclusivamente del ping a /models.
    """
    ok = await _ping_openai_compat(OLLAMA_BASE_URL, OLLAMA_API_KEY)
    if ok:
        await _prewarm_router()
    return ok


def chequear_bd(db: Session) -> bool:
    """True si la sesión SQLAlchemy puede ejecutar ``SELECT 1``."""
    from sqlalchemy import text

    try:
        db.execute(text("SELECT 1"))
        return True
    except Exception:
        logger.exception("Health BD falló")
        return False
