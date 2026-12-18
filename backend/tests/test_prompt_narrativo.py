"""
Los ejemplos del prompt narrativo son lo que el modelo más imita: tienen que
cumplir las mismas reglas que exigimos a sus respuestas.
"""
import re

import pytest

from app.core.cfo_narrative_prompt import CFO_NARRATIVE_SYSTEM_PROMPT
from app.services.fidelidad_cifras import verificar_respuesta

EJEMPLOS = re.findall(r'<ejemplo tipo="([^"]+)">(.*?)</ejemplo>', CFO_NARRATIVE_SYSTEM_PROMPT, re.S)
CORRECTOS = [(tipo, cuerpo) for tipo, cuerpo in EJEMPLOS if "<respuesta_correcta>" in cuerpo]
AREAS_REALES = {"Jurídica", "Notarial", "Contable", "Recuperación", "Otros Gastos", "Administración"}


def test_hay_ejemplos():
    assert len(CORRECTOS) >= 4


@pytest.mark.parametrize("tipo,cuerpo", CORRECTOS, ids=[t for t, _ in CORRECTOS])
def test_ejemplo_solo_usa_cifras_de_sus_datos(tipo, cuerpo):
    datos = re.search(r"<datos>(.*?)</datos>", cuerpo, re.S).group(1)
    respuesta = re.search(r"<respuesta_correcta>(.*?)</respuesta_correcta>", cuerpo, re.S).group(1)
    res = verificar_respuesta(respuesta, datos)
    assert res.fiel, f"{tipo}: cifras que no están en los datos del ejemplo: {[c.texto for c in res.no_encontradas]}"


@pytest.mark.parametrize("tipo,cuerpo", CORRECTOS, ids=[t for t, _ in CORRECTOS])
def test_ejemplo_usa_areas_reales(tipo, cuerpo):
    areas = set(re.findall(r'"area"\s*:\s*"([^"]+)"', cuerpo))
    assert areas <= AREAS_REALES, f"{tipo}: áreas que no existen: {areas - AREAS_REALES}"
