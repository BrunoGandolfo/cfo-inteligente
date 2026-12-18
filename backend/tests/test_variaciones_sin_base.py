"""
Comparativos: sin base (período anterior en 0 o inexistente) no hay variación.
Antes se ponía 0 % y, en rentabilidad, una mejora de N puntos contra un año
sin datos: cifras falsas que la IA narraba como reales.
"""
from app.services.informe.comparators import _calcular_variaciones
from app.services.informe.formatters import _fmt_delta, _formatear_comparativo_para_narrativa

ANT = {
    "totales": {"ingresos": {"uyu": 100000}, "gastos": {"uyu": 60000}, "retiros": {"uyu": 0},
                "distribuciones": {"uyu": 0}, "resultado_neto": {"rentabilidad": 40.0}},
    "por_area": [{"area": "Jurídica", "ingresos_uyu": 100000, "gastos_uyu": 60000, "rentabilidad": 40.0}],
    "por_localidad": [{"localidad": "MONTEVIDEO", "ingresos_uyu": 100000, "rentabilidad": 40.0}],
    "distribuciones_por_socio": [],
    "evolucion_trimestral": [{"trimestre": 1, "ingresos_uyu": 100000, "rentabilidad": 40.0}],
}
ACT = {
    "totales": {"ingresos": {"uyu": 150000}, "gastos": {"uyu": 80000}, "retiros": {"uyu": 0},
                "distribuciones": {"uyu": 20000}, "resultado_neto": {"rentabilidad": 46.7}},
    "por_area": [{"area": "Jurídica", "ingresos_uyu": 110000, "gastos_uyu": 60000, "rentabilidad": 45.5},
                 {"area": "Contable", "ingresos_uyu": 40000, "gastos_uyu": 20000, "rentabilidad": 50.0}],
    "por_localidad": [{"localidad": "MONTEVIDEO", "ingresos_uyu": 110000, "rentabilidad": 45.5},
                      {"localidad": "MERCEDES", "ingresos_uyu": 40000, "rentabilidad": 50.0}],
    "distribuciones_por_socio": [{"socio": "Bruno", "total_pesificado": 20000}],
    "evolucion_trimestral": [{"trimestre": 1, "ingresos_uyu": 90000, "rentabilidad": 44.0},
                             {"trimestre": 2, "ingresos_uyu": 60000, "rentabilidad": 50.0}],
}


def test_area_nueva_no_tiene_variacion_ni_mejora_de_rentabilidad():
    v = _calcular_variaciones(ANT, ACT)["por_area"]["Contable"]
    assert v["ingresos_absoluta"] == 40000
    assert v["ingresos_porcentual"] is None
    assert v["rentabilidad_pp"] is None  # antes: +50,0 pp contra un año sin datos


def test_area_con_base_sigue_igual():
    v = _calcular_variaciones(ANT, ACT)["por_area"]["Jurídica"]
    assert v["ingresos_porcentual"] == 10.0
    assert v["rentabilidad_pp"] == 5.5


def test_oficina_socio_y_trimestre_sin_base():
    v = _calcular_variaciones(ANT, ACT)
    assert v["por_localidad"]["MERCEDES"]["ingresos_porcentual"] is None
    assert v["por_localidad"]["MERCEDES"]["rentabilidad_pp"] is None
    assert v["por_localidad"]["MONTEVIDEO"]["ingresos_porcentual"] == 10.0
    assert v["por_socio"]["Bruno"]["porcentual"] is None
    assert v["por_trimestre"]["Q2"]["ingresos_porcentual"] is None
    assert v["por_trimestre"]["Q2"]["solo_en_act"] is True
    assert v["distribuciones_uyu"]["porcentual"] is None
    assert v["ingresos_uyu"]["porcentual"] == 50.0
    assert v["rentabilidad_pp"] == 6.7


def test_formato_dice_sin_base_y_no_un_numero():
    assert _fmt_delta(None, es_porcentaje=True) == "sin base de comparación"
    assert _fmt_delta(None) == "sin base de comparación"
    assert _fmt_delta(10.0, es_porcentaje=True) == "▲ 10,0%"
    assert _fmt_delta(0.0, es_porcentaje=True) == "▲ 0,0%"  # un 0 real sigue siendo 0


def test_texto_para_la_ia_no_inventa_variaciones():
    informe = {"tipo": "informe_comparativo", "periodos": [
        {"periodo": {"descripcion": "2025"}, **ANT}, {"periodo": {"descripcion": "2026"}, **ACT}],
        "variaciones": _calcular_variaciones(ANT, ACT)}
    texto = _formatear_comparativo_para_narrativa(informe)
    linea_contable = next(l for l in texto.splitlines() if "Contable" in l)
    assert "sin base de comparación" in linea_contable
    assert "Rent 2025: sin ingresos" in linea_contable  # antes: "Rent 2025: 0,0%"
    assert "▲ 0,0%" not in linea_contable and "50,0pp" not in linea_contable


def test_rentabilidad_global_y_cruce_area_oficina_sin_base():
    ant = {**ANT, "totales": {**ANT["totales"], "ingresos": {"uyu": 0}, "resultado_neto": {"rentabilidad": 0}},
           "matriz_area_localidad": []}
    act = {**ACT, "matriz_area_localidad": [
        {"area": "Contable", "localidad": "MERCEDES", "ingresos_uyu": 40000, "rentabilidad": 87.7}]}
    informe = {"tipo": "informe_comparativo", "periodos": [
        {"periodo": {"descripcion": "2025"}, **ant}, {"periodo": {"descripcion": "2026"}, **act}],
        "variaciones": _calcular_variaciones(ant, act)}
    lineas = _formatear_comparativo_para_narrativa(informe).splitlines()
    rent = next(l for l in lineas if l.strip().startswith("Rentabilidad"))
    assert "2025: sin ingresos" in rent and "sin base de comparación" in rent
    mercedes = next(l for l in lineas if "MERCEDES" in l and "2026: 87,7%" in l)
    assert "2025: sin ingresos" in mercedes
    assert "87,7pp" not in mercedes  # antes: "D: ▲ 87,7pp" contra un año sin datos


def test_sin_base_tambien_cuando_falta_el_periodo_actual():
    """Si el período sin ingresos es el ACTUAL, el texto lo muestra en esa columna."""
    act = {**ACT, "por_area": [{"area": "Jurídica", "ingresos_uyu": 0, "gastos_uyu": 5000, "rentabilidad": 0}]}
    v = _calcular_variaciones(ANT, act)["por_area"]["Jurídica"]
    assert v["ingresos_porcentual"] == -100.0  # con base: cayó 100 %
    assert v["rentabilidad_pp"] is None         # sin ingresos en 2026 no hay rentabilidad
    informe = {"tipo": "informe_comparativo", "periodos": [
        {"periodo": {"descripcion": "2025"}, **ANT}, {"periodo": {"descripcion": "2026"}, **act}],
        "variaciones": _calcular_variaciones(ANT, act)}
    linea = next(l for l in _formatear_comparativo_para_narrativa(informe).splitlines() if "Jurídica" in l and "Rent" in l)
    assert "Rent 2025: 40,0%" in linea and "Rent 2026: sin ingresos" in linea


def test_regla_del_prompt_no_asume_que_falta_el_periodo_anterior():
    from app.core.cfo_narrative_prompt import CFO_NARRATIVE_SYSTEM_PROMPT
    regla = next(l for l in CFO_NARRATIVE_SYSTEM_PROMPT.splitlines() if l.startswith("REGLA 6B"))
    assert "uno de los dos períodos" in regla and "Mirá en los datos cuál" in regla
