"""
Parámetros comunes de Claude y lectura de sus respuestas.

Único lugar que decide cómo se le pide algo a Claude (modelo, razonamiento,
esfuerzo) y cómo se lee lo que devuelve. Todos los servicios que llaman a
la API usan estas dos funciones, así un cambio de modelo se hace en un solo
lugar (app/core/constants.py) y no en siete archivos.

Notas sobre Claude Sonnet 5.5 (vs. Sonnet 4.5):
- Ya no acepta temperature/top_p/top_k con valores distintos al de fábrica
  (devuelve 400). Por eso ninguna llamada los envía.
- La respuesta puede traer bloques que no son texto (por ejemplo
  "thinking"), así que se lee por tipo de bloque, nunca por posición.
"""

from typing import Any

from app.core.constants import CLAUDE_EFFORT, CLAUDE_MODEL, CLAUDE_THINKING


def parametros_claude() -> dict[str, Any]:
    """Argumentos comunes para client.messages.create / .stream con Sonnet."""
    return {
        "model": CLAUDE_MODEL,
        "thinking": dict(CLAUDE_THINKING),
        "output_config": {"effort": CLAUDE_EFFORT},
    }


def texto_de_respuesta(response: Any) -> str:
    """Concatena solo los bloques de texto de una respuesta de Claude.

    Devuelve "" si no hay texto (por ejemplo, si Claude rechazó la consulta
    con stop_reason "refusal").
    """
    bloques = getattr(response, "content", None) or []
    return "".join(
        getattr(bloque, "text", "")
        for bloque in bloques
        if getattr(bloque, "type", None) == "text"
    )
