"""Generación jurídica fundada exclusivamente en fragmentos recuperados."""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import Any

import httpx

from app.core.config import settings

logger = logging.getLogger(__name__)

CONTEXTO_MAX_CHARS = 14000
CONTEXTO_TEXTO_POR_FRAGMENTO = 3000
MARCADOR_ABSTENCION = "SIN_BASE_SUFICIENTE"


@dataclass(frozen=True)
class GeneracionFundadaResultado:
    """Respuesta estructurada de la capa de generación fundada."""

    respuesta: str
    respuesta_renderizada: str
    abstencion: bool
    fragmentos_usados: list[dict[str, Any]]
    citas: list[dict[str, Any]]
    citas_invalidas: list[str]
    modelo: str
    parametros: dict[str, Any]


class GeneracionFundadaError(RuntimeError):
    """Error de generación que el caller debe manejar explícitamente."""


def _strip_thinking(text: str) -> str:
    """Elimina razonamiento visible de modelos Qwen cuando /no_think no alcanza."""
    if not text:
        return ""

    think_end = text.find("</think>")
    if think_end != -1:
        return text[think_end + len("</think>") :].strip()

    text_lower = text[:400].lower()
    thinking_markers = [
        "here's a thinking process",
        "thinking process:",
        "here's my thinking",
        "let me think",
        "my thinking:",
        "i need to",
        "i'll analyze",
        "i will analyze",
        "let me analyze",
        "step-by-step",
    ]
    if not any(marker in text_lower for marker in thinking_markers):
        return text.strip()

    abstencion_idx = text.find(MARCADOR_ABSTENCION)
    if abstencion_idx != -1:
        return text[abstencion_idx:].strip()

    patrones_respuesta = [
        r"(?:^|\n)\s*(?:Respuesta|Conclusión|Conclusiones|Análisis)\s*:",
        r"(?:^|\n)\s*(?:1[\.\)]\s*)",
    ]
    for patron in patrones_respuesta:
        matches = list(re.finditer(patron, text, flags=re.IGNORECASE))
        if matches:
            return text[matches[-1].start() :].strip()

    doble_nl = text.find("\n\n", 200)
    if doble_nl != -1 and doble_nl < len(text) - 80:
        return text[doble_nl:].strip()
    return text.strip()


def _cita_desde_metadata(metadata: dict[str, Any]) -> str:
    nombre = _normalizar_nombre_cita(metadata.get("nombre") or metadata.get("titulo_documento") or "Fuente jurídica")
    numero_articulo = metadata.get("numero_articulo")
    if numero_articulo:
        return f"{nombre}, art. {numero_articulo}"
    titulo = metadata.get("titulo")
    if titulo:
        return f"{nombre}, {titulo}"
    return str(nombre)


def _normalizar_nombre_cita(nombre: Any) -> str:
    texto = str(nombre).strip()
    texto_upper = texto.upper()
    if texto_upper.startswith("CODIGO PENAL") or texto_upper.startswith("CÓDIGO PENAL"):
        return "Código Penal"
    if texto_upper.startswith("CODIGO CIVIL") or texto_upper.startswith("CÓDIGO CIVIL"):
        return "Código Civil"
    return texto


_PATRON_CITA_FRAGMENTO = re.compile(r"\[F([1-9]\d*)\]")


def _procesar_citas_fragmentos(
    respuesta: str,
    fragmentos: list[dict[str, Any]],
    fragmentos_incluidos: int,
) -> tuple[str, list[dict[str, Any]], list[str]]:
    """Valida marcadores [Fn] y renderiza citas legibles desde metadata_cita."""
    if not respuesta:
        return "", [], []

    total_fragmentos = min(fragmentos_incluidos, len(fragmentos))
    citas_por_marcador: dict[str, dict[str, Any]] = {}
    citas_invalidas: list[str] = []

    def reemplazar(match: re.Match[str]) -> str:
        marcador = f"F{match.group(1)}"
        indice_contexto = int(match.group(1))
        if indice_contexto < 1 or indice_contexto > total_fragmentos:
            if marcador not in citas_invalidas:
                citas_invalidas.append(marcador)
            return ""

        fragmento = fragmentos[indice_contexto - 1]
        metadata = dict(fragmento.get("metadata_cita") or {})
        cita_legible = f"({_cita_desde_metadata(metadata)})"
        citas_por_marcador.setdefault(
            marcador,
            {
                "marcador": marcador,
                "indice_fragmento": indice_contexto - 1,
                "cita_legible": cita_legible,
                "metadata_cita": metadata,
            },
        )
        return cita_legible

    respuesta_renderizada = _PATRON_CITA_FRAGMENTO.sub(reemplazar, respuesta)
    respuesta_renderizada = re.sub(r"[ \t]+([,.;:])", r"\1", respuesta_renderizada)
    respuesta_renderizada = re.sub(r"[ \t]{2,}", " ", respuesta_renderizada).strip()

    if citas_invalidas:
        logger.warning("Cita inventada detectada en generación fundada: %s", citas_invalidas)

    return respuesta_renderizada, list(citas_por_marcador.values()), citas_invalidas


def preparar_contexto_fragmentos(fragmentos: list[dict[str, Any]]) -> tuple[str, int]:
    """Construye contexto capeado y devuelve cuántos fragmentos entraron."""
    bloques: list[str] = []
    total = 0
    fragmentos_incluidos = 0

    for indice, fragmento in enumerate(fragmentos, start=1):
        metadata = dict(fragmento.get("metadata_cita") or {})
        cita = _cita_desde_metadata(metadata)
        texto = (fragmento.get("texto_contextualizado") or fragmento.get("texto") or "").strip()
        if len(texto) > CONTEXTO_TEXTO_POR_FRAGMENTO:
            texto = texto[:CONTEXTO_TEXTO_POR_FRAGMENTO].rstrip() + "..."

        bloque = (
            f"[F{indice}] {cita}\n"
            f"metadata_cita: {metadata}\n"
            f"texto: {texto}\n"
            "---"
        )
        if total + len(bloque) + 1 > CONTEXTO_MAX_CHARS:
            break
        bloques.append(bloque)
        total += len(bloque) + 1
        fragmentos_incluidos += 1

    return "\n".join(bloques), fragmentos_incluidos


def _system_prompt(contexto: str) -> str:
    return (
        "<rol>\n"
        "Sos un asistente jurídico uruguayo. Respondés en el mismo idioma que la pregunta del usuario.\n"
        "</rol>\n\n"
        "<fuentes>\n"
        "Usá únicamente los fragmentos etiquetados [F1], [F2], etc. que siguen. Esos marcadores son las únicas citas permitidas.\n"
        f"{contexto}\n"
        "</fuentes>\n\n"
        "<reglas_de_grounding>\n"
        "- Respondé EXCLUSIVAMENTE desde los fragmentos provistos.\n"
        "- Está prohibido usar conocimiento externo, memoria del modelo o reglas jurídicas no presentes en los fragmentos.\n"
        "- Está prohibido mencionar normas, artículos, plazos, excepciones o doctrinas ausentes de los fragmentos.\n"
        "- Si hacés una inferencia, marcala explícitamente con \"De los fragmentos se desprende que...\" y citá los fragmentos que la sostienen.\n"
        "- No incluyas razonamiento interno, pasos ocultos ni análisis sobre cómo construiste la respuesta.\n"
        "</reglas_de_grounding>\n\n"
        "<reglas_de_citacion>\n"
        "- Cada oración que contenga una afirmación jurídica derivada de fragmentos debe terminar con su(s) marcador(es), por ejemplo [F3] o [F1][F4].\n"
        "- Usá como máximo 3 marcadores por oración, solo los más pertinentes.\n"
        "- Prohibido escribir nombres de normas, números de artículo o citas humanas entre paréntesis como cita. La cita debe ser solo el marcador [Fn].\n"
        "- Prohibido agregar una sección final de referencias, fuentes o bibliografía.\n"
        "- Prohibidas las citas huérfanas: no escribas un [Fn] aislado sin una oración jurídica que lo sostenga.\n"
        "- Prohibido citar marcadores que no estén en los fragmentos provistos.\n"
        "- Respondé directo, sin meta-lenguaje como \"según los fragmentos provistos\".\n"
        "</reglas_de_citacion>\n\n"
        "<ejemplos>\n"
        "CORRECTO: La legítima defensa exige agresión ilegítima [F2].\n"
        "INCORRECTO: La legítima defensa exige agresión ilegítima (Código Penal, art. 26).\n"
        "INCORRECTO: La legítima defensa exige agresión ilegítima.\n"
        f"ABSTENCION_CORRECTA: {MARCADOR_ABSTENCION} Los fragmentos consultados tratan sobre delitos contra la personalidad física, pero no contienen reglas sobre despido laboral rural.\n"
        "</ejemplos>\n\n"
        "<abstencion>\n"
        f"Si los fragmentos no permiten fundar la respuesta, empezá exactamente con {MARCADOR_ABSTENCION}.\n"
        "Después escribí una sola frase con este patrón: \"Los fragmentos consultados tratan sobre X, pero no contienen Y\".\n"
        "No agregues citas en la abstención salvo que sea necesario para identificar X desde los fragmentos.\n"
        "</abstencion>\n\n"
        "<formato_salida>\n"
        "Respuesta breve y directa. Sin encabezados obligatorios. Sin bibliografía final. Sin razonamiento interno.\n"
        "</formato_salida>"
    )


def _chat_completions(messages: list[dict[str, str]]) -> str:
    payload: dict[str, Any] = {
        "model": settings.rag_generacion_model,
        "messages": messages,
        "temperature": settings.rag_generacion_temperature,
        "max_tokens": settings.rag_generacion_max_tokens,
    }
    headers = {
        "Authorization": f"Bearer {settings.rag_generacion_api_key}",
        "Content-Type": "application/json",
    }
    url = f"{settings.rag_generacion_base_url.rstrip('/')}/chat/completions"

    try:
        with httpx.Client(timeout=settings.rag_generacion_timeout_seconds) as client:
            response = client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
    except httpx.TimeoutException as exc:
        raise GeneracionFundadaError(
            f"Timeout al generar respuesta fundada ({settings.rag_generacion_timeout_seconds}s)."
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise GeneracionFundadaError(
            f"Servidor de generación respondió {exc.response.status_code}: {exc.response.text[:200]}"
        ) from exc
    except httpx.HTTPError as exc:
        raise GeneracionFundadaError(f"Servidor de generación no disponible: {exc}") from exc

    try:
        message = data["choices"][0]["message"]
        return message.get("content") or message.get("reasoning", "")
    except (KeyError, IndexError, TypeError) as exc:
        raise GeneracionFundadaError("Respuesta del LLM con formato inesperado.") from exc


def generar_respuesta_fundada(query: str, fragmentos: list[dict[str, Any]]) -> GeneracionFundadaResultado:
    """Genera una respuesta jurídica fundada solo en los fragmentos recibidos."""
    query_limpia = (query or "").strip()
    if not query_limpia:
        raise ValueError("query vacía")

    fragmentos_usados = [dict(fragmento) for fragmento in fragmentos]
    contexto, fragmentos_incluidos = preparar_contexto_fragmentos(fragmentos_usados)
    if not contexto:
        respuesta = f"{MARCADOR_ABSTENCION} No hay base suficiente en el corpus consultado."
        return GeneracionFundadaResultado(
            respuesta=respuesta,
            respuesta_renderizada=respuesta,
            abstencion=True,
            fragmentos_usados=fragmentos_usados,
            citas=[],
            citas_invalidas=[],
            modelo=settings.rag_generacion_model,
            parametros=_parametros_usados(),
        )

    messages = [
        {"role": "system", "content": _system_prompt(contexto)},
        {
            "role": "user",
            "content": (
                f"Pregunta del usuario: {query_limpia}\n\n"
                "Respondé con marcadores [Fn] al final de cada oración jurídica. "
                "No escribas citas humanas. Si no hay base suficiente, usá el marcador obligatorio.\n/no_think"
            ),
        },
    ]
    raw = _chat_completions(messages)
    respuesta = _strip_thinking(raw)
    abstencion = respuesta.lstrip().startswith(MARCADOR_ABSTENCION)
    respuesta_renderizada, citas, citas_invalidas = _procesar_citas_fragmentos(
        respuesta,
        fragmentos_usados,
        fragmentos_incluidos,
    )

    return GeneracionFundadaResultado(
        respuesta=respuesta,
        respuesta_renderizada=respuesta_renderizada,
        abstencion=abstencion,
        fragmentos_usados=fragmentos_usados,
        citas=citas,
        citas_invalidas=citas_invalidas,
        modelo=settings.rag_generacion_model,
        parametros=_parametros_usados(),
    )


def _parametros_usados() -> dict[str, Any]:
    return {
        "base_url": settings.rag_generacion_base_url,
        "temperature": settings.rag_generacion_temperature,
        "max_tokens": settings.rag_generacion_max_tokens,
        "timeout_seconds": settings.rag_generacion_timeout_seconds,
        "contexto_max_chars": CONTEXTO_MAX_CHARS,
        "contexto_texto_por_fragmento": CONTEXTO_TEXTO_POR_FRAGMENTO,
        "marcador_abstencion": MARCADOR_ABSTENCION,
    }
