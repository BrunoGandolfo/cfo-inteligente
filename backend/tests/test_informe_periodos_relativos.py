"""
Informes con años relativos ("el año pasado", "este año"...). Antes "el año
pasado" contenía "el año" y se resolvía como ESTE año: un socio pedía 2025 y
recibía las cifras de 2026.
"""
from datetime import date

import pytest

from app.services.informe.detector import extraer_periodo_informe

HOY = date(2026, 12, 18)


def _desc(r):
    return (r["tipo"], r.get("descripcion") or [p["descripcion"] for p in r["periodos"]])


@pytest.mark.parametrize("pregunta,esperado", [
    ("Informe financiero del año pasado", ("periodo", "2025")),
    ("Informe del año anterior", ("periodo", "2025")),
    ("Informe del año antepasado", ("periodo", "2024")),
    ("Informe del primer trimestre del año pasado", ("periodo", "trimestre primer 2025")),
    ("Informe de este año", ("periodo", "2026")),
    ("Informe del año en curso", ("periodo", "2026")),
])
def test_anio_relativo(pregunta, esperado):
    assert _desc(extraer_periodo_informe(pregunta, HOY)) == esperado


@pytest.mark.parametrize("pregunta", [
    "Informe comparativo del año pasado contra este año",
    "Informe comparativo de este año",
    "Resumen financiero de este año vs el anterior",
    "Comparar el año 2026 con el anterior",
])
def test_comparativo_contra_el_anio_anterior(pregunta):
    assert _desc(extraer_periodo_informe(pregunta, HOY)) == ("comparativo", ["2025", "2026"])


@pytest.mark.parametrize("pregunta,esperado", [
    ("informe del 2025", ("periodo", "2025")),
    ("informe comparativo 2024 vs 2025", ("comparativo", ["2024", "2025"])),
    ("Informe de marzo", ("periodo", "marzo 2026")),
    ("informe del primer semestre 2024", ("periodo", "semestre primer 2024")),
])
def test_lo_que_ya_funcionaba_no_cambia(pregunta, esperado):
    assert _desc(extraer_periodo_informe(pregunta, HOY)) == esperado


def test_sin_anio_sigue_sin_periodo():
    assert extraer_periodo_informe("informe general", HOY) is None


def test_comparar_un_mes_no_se_convierte_en_anual():
    # con mes o trimestre no se inventa un comparativo anual
    r = extraer_periodo_informe("Informe de marzo de 2026 contra", HOY)
    assert _desc(r) == ("periodo", "marzo 2026")
