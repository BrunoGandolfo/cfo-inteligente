"""
Constantes del Sistema - CFO Inteligente

Centraliza constantes de configuración usadas por servicios y routers.

Autor: Sistema CFO Inteligente
Fecha: Octubre 2025
"""

from datetime import datetime

# ══════════════════════════════════════════════════════════════
# CONFIGURACIÓN DE MODELOS IA
# ══════════════════════════════════════════════════════════════

# Sonnet 4.5 (claude-sonnet-4-5-20250929) fue retirado por Anthropic el
# 30/11/2026: desde ese día toda llamada devolvía 404 y el chat, ALA,
# soporte y contratos quedaron sin IA.
CLAUDE_MODEL = "claude-sonnet-5-5"
HAIKU_CLASSIFIER_MODEL = "claude-haiku-4-5-20251001"
CLAUDE_MAX_TOKENS = 4000
CLAUDE_MAX_TOKENS_INFORME = 12000

# Cómo piensa Claude Sonnet 5.5 antes de responder.
# "between_tools" = sin razonamiento extendido: responde directo, igual que
# lo hacía Sonnet 4.5 (misma latencia, y el razonamiento no consume
# max_tokens). Solo Sonnet 5.5 acepta este valor: si se cambia CLAUDE_MODEL,
# revisar esto también. Ver app/services/claude_parametros.py.
CLAUDE_THINKING = {"type": "between_tools"}
# Nivel de esfuerzo (low | medium | high). Con "between_tools" el máximo
# permitido es "high", que es también el valor por defecto de la API.
CLAUDE_EFFORT = "high"

# ══════════════════════════════════════════════════════════════
# KEYWORDS TEMPORALES (Chain-of-Thought)
# ══════════════════════════════════════════════════════════════

KEYWORDS_TEMPORALES = [
    'proyección', 'proyeccion', 'proyectar',
    'últimos', 'ultimos', 'últimas', 'ultimas',
    'tendencia', 'evolución', 'evolucion',
    'promedio', 'media',
    'basado en', 'en base a',
    'fin de año', 'fin del año', 'cierre',
    'vs anterior', 'versus',
    'crecimiento', 'variación', 'variacion',
    'estimar', 'estimación', 'estimacion'
]

# ══════════════════════════════════════════════════════════════
# CONFIGURACIÓN DE NEGOCIO
# ══════════════════════════════════════════════════════════════

# Socios
SOCIOS = ['Agustina', 'Viviana', 'Gonzalo', 'Pancho', 'Bruno']

# Año actual del sistema
ANIO_ACTUAL = datetime.now().year

# ══════════════════════════════════════════════════════════════
# COTIZACIÓN USD — FALLBACK
# ══════════════════════════════════════════════════════════════

# Valores de emergencia cuando DolarApi no responde.
# Fuente única para tipo_cambio_service e indicadores_service.
FALLBACK_COTIZACION_USD = {
    "compra": 43.50,
    "venta": 44.50,
    "promedio": 44.00,
}
