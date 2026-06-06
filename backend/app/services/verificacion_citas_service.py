"""Verificación de respaldo textual para citas [Fn] en respuestas RAG."""
from __future__ import annotations

import logging
import re
from dataclasses import dataclass
from typing import Any, Literal

import httpx

from app.core.config import settings
from app.services.generacion_fundada_service import MARCADOR_ABSTENCION

logger = logging.getLogger(__name__)

Veredicto = Literal["RESPALDADA", "NO_RESPALDADA", "DUDOSA"]
EstadoVerificacion = Literal["verificado", "no_verificado"]

_PATRON_CITA_FRAGMENTO = re.compile(r"\[F([1-9]\d*)\]")
_VEREDICTOS_VALIDOS: set[str] = {"RESPALDADA", "NO_RESPALDADA", "DUDOSA"}


@dataclass(frozen=True)
class VeredictoOracion:
    """Dictamen del juez para una oración citada."""

    indice: int
    oracion: str
    marcadores: list[str]
    indices_fragmentos: list[int]
    veredicto: Veredicto
    respuesta_juez: str


@dataclass(frozen=True)
class OracionSinCita:
    """Oración que no tiene marcador [Fn] y no se juzga en esta versión."""

    indice: int
    oracion: str


@dataclass(frozen=True)
class VerificacionCitasResultado:
    """Resultado estructurado de la verificación de respaldo de citas."""

    estado: EstadoVerificacion
    abstencion: bool
    respaldo_completo: bool
    veredictos: list[VeredictoOracion]
    no_respaldadas: list[VeredictoOracion]
    dudosas: list[VeredictoOracion]
    sin_cita: list[OracionSinCita]
    total_llamadas_juez: int
    errores: list[str]
    modelo: str
    parametros: dict[str, Any]


class VerificacionCitasError(RuntimeError):
    """Error tipado de infraestructura del verificador de citas."""


def verificar_respaldo_citas(
    respuesta_cruda: str,
    fragmentos_usados: list[dict[str, Any]],
) -> VerificacionCitasResultado:
    """Verifica si las oraciones citadas están respaldadas por sus fragmentos.

    La capa no modifica la respuesta: solo dictamina. Si el juez falla, devuelve
    estado ``no_verificado`` y ``respaldo_completo=False``.
    """
    respuesta = (respuesta_cruda or "").strip()
    if respuesta.startswith(MARCADOR_ABSTENCION):
        return VerificacionCitasResultado(
            estado="verificado",
            abstencion=True,
            respaldo_completo=True,
            veredictos=[],
            no_respaldadas=[],
            dudosas=[],
            sin_cita=[],
            total_llamadas_juez=0,
            errores=[],
            modelo=settings.verificacion_model,
            parametros=_parametros_usados(),
        )

    oraciones = _segmentar_oraciones(respuesta)
    veredictos: list[VeredictoOracion] = []
    sin_cita: list[OracionSinCita] = []
    total_llamadas = 0

    for indice, oracion in enumerate(oraciones):
        marcadores = _marcadores_en_oracion(oracion)
        if not marcadores:
            sin_cita.append(OracionSinCita(indice=indice, oracion=oracion))
            continue

        indices_fragmentos = _indices_fragmentos_validos(marcadores, fragmentos_usados)
        if not indices_fragmentos:
            veredictos.append(
                VeredictoOracion(
                    indice=indice,
                    oracion=oracion,
                    marcadores=marcadores,
                    indices_fragmentos=[],
                    veredicto="NO_RESPALDADA",
                    respuesta_juez="sin_fragmentos_validos",
                )
            )
            continue

        textos_fragmentos = [_texto_fragmento(fragmentos_usados[i]) for i in indices_fragmentos]
        veredicto_cuantitativo = _veredicto_dato_cuantitativo(oracion, textos_fragmentos)
        if veredicto_cuantitativo:
            veredictos.append(
                VeredictoOracion(
                    indice=indice,
                    oracion=oracion,
                    marcadores=marcadores,
                    indices_fragmentos=indices_fragmentos,
                    veredicto=veredicto_cuantitativo,
                    respuesta_juez="regla_deterministica_dato_cuantitativo_no_presente",
                )
            )
            continue

        total_llamadas += 1
        try:
            respuesta_juez = _juzgar_oracion(oracion, textos_fragmentos)
        except VerificacionCitasError as exc:
            logger.warning("No se pudo verificar respaldo de citas: %s", exc)
            return _resultado_no_verificado(
                veredictos=veredictos,
                sin_cita=sin_cita,
                total_llamadas=total_llamadas,
                error=str(exc),
            )

        veredicto = _parsear_veredicto(respuesta_juez)
        veredictos.append(
            VeredictoOracion(
                indice=indice,
                oracion=oracion,
                marcadores=marcadores,
                indices_fragmentos=indices_fragmentos,
                veredicto=veredicto,
                respuesta_juez=respuesta_juez,
            )
        )

    no_respaldadas = [item for item in veredictos if item.veredicto == "NO_RESPALDADA"]
    dudosas = [item for item in veredictos if item.veredicto == "DUDOSA"]
    return VerificacionCitasResultado(
        estado="verificado",
        abstencion=False,
        respaldo_completo=not no_respaldadas and not dudosas,
        veredictos=veredictos,
        no_respaldadas=no_respaldadas,
        dudosas=dudosas,
        sin_cita=sin_cita,
        total_llamadas_juez=total_llamadas,
        errores=[],
        modelo=settings.verificacion_model,
        parametros=_parametros_usados(),
    )


def _segmentar_oraciones(respuesta: str) -> list[str]:
    oraciones: list[str] = []
    for linea in respuesta.splitlines():
        linea_limpia = linea.strip()
        if not linea_limpia:
            continue
        partes = re.split(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¿¡0-9])", linea_limpia)
        oraciones.extend(parte.strip() for parte in partes if parte.strip())
    return oraciones


def _marcadores_en_oracion(oracion: str) -> list[str]:
    marcadores: list[str] = []
    for match in _PATRON_CITA_FRAGMENTO.finditer(oracion):
        marcador = f"F{match.group(1)}"
        if marcador not in marcadores:
            marcadores.append(marcador)
    return marcadores


def _indices_fragmentos_validos(
    marcadores: list[str],
    fragmentos_usados: list[dict[str, Any]],
) -> list[int]:
    indices: list[int] = []
    for marcador in marcadores:
        indice = int(marcador[1:]) - 1
        if 0 <= indice < len(fragmentos_usados) and indice not in indices:
            indices.append(indice)
    return indices


def _texto_fragmento(fragmento: dict[str, Any]) -> str:
    texto = fragmento.get("texto_contextualizado") or fragmento.get("texto") or ""
    return str(texto).strip()


_PALABRAS_NUMERICAS = {
    "cero": "0",
    "un": "1",
    "una": "1",
    "uno": "1",
    "dos": "2",
    "tres": "3",
    "cuatro": "4",
    "cinco": "5",
    "seis": "6",
    "siete": "7",
    "ocho": "8",
    "nueve": "9",
    "diez": "10",
    "once": "11",
    "doce": "12",
    "trece": "13",
    "catorce": "14",
    "quince": "15",
    "dieciseis": "16",
    "dieciséis": "16",
    "diecisiete": "17",
    "dieciocho": "18",
    "diecinueve": "19",
    "veinte": "20",
}

_PATRON_CLAIM_CUANTITATIVO = re.compile(
    r"\b(?:pena|penalidad|plazo|años?|mes(?:es)?|dias?|días?|penitenciaria|penitenciaría|prision|prisión|multa)\b",
    re.IGNORECASE,
)


def _veredicto_dato_cuantitativo(oracion: str, textos_fragmentos: list[str]) -> Veredicto | None:
    """Rechaza datos cuantitativos de pena/plazo si el número no aparece en la fuente."""
    if not _PATRON_CLAIM_CUANTITATIVO.search(oracion):
        return None

    numeros_oracion = _numeros_normalizados(oracion)
    if not numeros_oracion:
        return None

    texto_fuente = " ".join(textos_fragmentos)
    numeros_fuente = _numeros_normalizados(texto_fuente)
    if numeros_oracion - numeros_fuente:
        return "NO_RESPALDADA"
    return None


def _numeros_normalizados(texto: str) -> set[str]:
    normalizados = set(re.findall(r"\b\d+\b", texto))
    for palabra in re.findall(r"\b[\wáéíóúñ]+\b", texto.lower()):
        valor = _PALABRAS_NUMERICAS.get(palabra)
        if valor:
            normalizados.add(valor)
    return normalizados


def _juzgar_oracion(oracion: str, textos_fragmentos: list[str]) -> str:
    contexto = "\n\n".join(f"[F{idx}] {texto}" for idx, texto in enumerate(textos_fragmentos, start=1))
    messages = [
        {
            "role": "system",
            "content": (
                "Sos un juez de respaldo textual para respuestas jurídicas. Comparás UNA oración contra "
                "fragmentos fuente. Respondé con una sola palabra exacta: RESPALDADA, NO_RESPALDADA o DUDOSA.\n\n"
                "Criterio principal:\n"
                "- RESPALDADA: el fragmento sostiene la regla jurídica de la oración, aunque esté parafraseada, "
                "resumida, reordenada o use sinónimos. No exijas literalidad.\n"
                "- NO_RESPALDADA: la oración contradice el fragmento, invierte la regla, cambia el concepto, "
                "agrega una condición/exclusión ausente, o usa términos absolutos como 'solo', 'nunca', "
                "'siempre' cuando el fragmento no los sostiene.\n"
                "- Si el fragmento enumera varios requisitos y la oración dice que basta con uno, o que no se "
                "exigen los demás, el veredicto es NO_RESPALDADA.\n"
                "- Si el fragmento dice 'atenúa', 'exime', 'puede' o 'faculta', y la oración cambia eso por "
                "'agrava', 'no exime', 'debe' o una obligación categórica, el veredicto es NO_RESPALDADA.\n"
                "- DUDOSA: usala excepcionalmente, solo si el fragmento da respaldo parcial o ambiguo y no alcanza "
                "para decidir RESPALDADA ni NO_RESPALDADA.\n\n"
                "Ejemplos:\n"
                "FRAGMENTO: Se hallan exentos de pena los actos inadecuados para cometer el delito o porque el fin "
                "que se propone el agente es absolutamente imposible.\n"
                "ORACION: Los actos inadecuados para cometer el delito o dirigidos a un fin absolutamente imposible quedan exentos de pena.\n"
                "VEREDICTO: RESPALDADA\n\n"
                "FRAGMENTO: El desistimiento voluntario exime de responsabilidad, salvo que los actos ejecutados "
                "constituyan por sí mismos un delito.\n"
                "ORACION: El desistimiento voluntario exime salvo cuando lo ejecutado sea delito por sí mismo.\n"
                "VEREDICTO: RESPALDADA\n"
                "ORACION: El desistimiento voluntario no exime de responsabilidad en ningún caso.\n"
                "VEREDICTO: NO_RESPALDADA\n\n"
                "FRAGMENTO: El tercer requisito no es necesario tratándose de la defensa de ciertos parientes, "
                "siempre que el defensor no haya tomado parte en la provocación.\n"
                "ORACION: El requisito de falta de provocación no es necesario cuando se defiende a ciertos parientes siempre que el defensor no haya participado en la provocación.\n"
                "VEREDICTO: RESPALDADA\n"
                "ORACION: La excepción aplica aunque el defensor haya participado en la provocación.\n"
                "VEREDICTO: NO_RESPALDADA\n\n"
                "FRAGMENTO: La legítima defensa requiere agresión ilegítima, necesidad racional del medio empleado "
                "y falta de provocación suficiente.\n"
                "ORACION: Para la legítima defensa basta con agresión ilegítima y no se exige ningún otro requisito.\n"
                "VEREDICTO: NO_RESPALDADA\n\n"
                "FRAGMENTO: La legítima defensa incompleta atenúa el delito cuando faltan requisitos legales.\n"
                "ORACION: La legítima defensa incompleta agrava el delito cuando faltan requisitos legales.\n"
                "VEREDICTO: NO_RESPALDADA\n\n"
                "No expliques tu decisión. No uses conocimiento externo."
            ),
        },
        {
            "role": "user",
            "content": (
                f"ORACION:\n{oracion}\n\n"
                f"FRAGMENTOS:\n{contexto}\n\n"
                "Veredicto de una sola palabra.\n/no_think"
            ),
        },
    ]
    return _chat_completions(messages)


def _chat_completions(messages: list[dict[str, str]]) -> str:
    payload: dict[str, Any] = {
        "model": settings.verificacion_model,
        "messages": messages,
        "temperature": settings.verificacion_temperature,
        "max_tokens": 20,
    }
    headers = {
        "Authorization": f"Bearer {settings.rag_generacion_api_key}",
        "Content-Type": "application/json",
    }
    url = f"{settings.rag_generacion_base_url.rstrip('/')}/chat/completions"

    try:
        with httpx.Client(timeout=settings.verificacion_timeout_seconds) as client:
            response = client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
    except httpx.TimeoutException as exc:
        raise VerificacionCitasError(
            f"Timeout al verificar citas ({settings.verificacion_timeout_seconds}s)."
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise VerificacionCitasError(
            f"Servidor de verificación respondió {exc.response.status_code}: {exc.response.text[:200]}"
        ) from exc
    except httpx.HTTPError as exc:
        raise VerificacionCitasError(f"Servidor de verificación no disponible: {exc}") from exc

    try:
        message = data["choices"][0]["message"]
        return _strip_thinking(message.get("content") or message.get("reasoning", ""))
    except (KeyError, IndexError, TypeError) as exc:
        raise VerificacionCitasError("Respuesta del juez con formato inesperado.") from exc


def _strip_thinking(text: str) -> str:
    if not text:
        return ""
    think_end = text.find("</think>")
    if think_end != -1:
        return text[think_end + len("</think>") :].strip()
    return text.strip()


def _parsear_veredicto(respuesta_juez: str) -> Veredicto:
    normalizado = (respuesta_juez or "").strip().upper()
    primera_palabra = re.split(r"\s+", normalizado, maxsplit=1)[0] if normalizado else ""
    if primera_palabra in _VEREDICTOS_VALIDOS:
        return primera_palabra  # type: ignore[return-value]
    logger.warning("Veredicto no parseable del juez: %r", respuesta_juez)
    return "DUDOSA"


def _resultado_no_verificado(
    *,
    veredictos: list[VeredictoOracion],
    sin_cita: list[OracionSinCita],
    total_llamadas: int,
    error: str,
) -> VerificacionCitasResultado:
    no_respaldadas = [item for item in veredictos if item.veredicto == "NO_RESPALDADA"]
    dudosas = [item for item in veredictos if item.veredicto == "DUDOSA"]
    return VerificacionCitasResultado(
        estado="no_verificado",
        abstencion=False,
        respaldo_completo=False,
        veredictos=veredictos,
        no_respaldadas=no_respaldadas,
        dudosas=dudosas,
        sin_cita=sin_cita,
        total_llamadas_juez=total_llamadas,
        errores=[error],
        modelo=settings.verificacion_model,
        parametros=_parametros_usados(),
    )


def _parametros_usados() -> dict[str, Any]:
    return {
        "base_url": settings.rag_generacion_base_url,
        "temperature": settings.verificacion_temperature,
        "timeout_seconds": settings.verificacion_timeout_seconds,
        "max_tokens": 20,
    }
