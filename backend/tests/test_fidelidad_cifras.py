"""Control mecánico: toda cifra de una respuesta del CFO AI está en sus datos."""
from app.services.fidelidad_cifras import extraer_cifras, verificar_respuesta


class TestExtraer:
    def test_montos_porcentajes_y_formatos(self):
        textos = [c.texto for c in extraer_cifras(
            "Facturamos $ 12.200.000 y US$ 850.000; Jurídica 39,5 % y Notarial 25,8%.")]
        assert textos == ["12.200.000", "850.000", "39,5", "25,8"]

    def test_ignora_anios_fechas_y_enteros_chicos(self):
        cifras = extraer_cifras("En 2025, el 18/12 y en el Q1, los 3 primeros de 5 socios.")
        assert cifras == []

    def test_cuenta_enteros_grandes_sin_simbolo(self):
        assert [c.valor for c in extraer_cifras("Se registraron 32 operaciones.")] == [32.0]


class TestVerificar:
    def test_cifras_exactas_y_redondeo_legitimo(self):
        datos = [{"total": 462276334.4, "rentabilidad": 33.04}]
        res = verificar_respuesta("Ingresos $462.276.334 con 33,0% de rentabilidad.", datos)
        assert res.fiel

    def test_redondeo_excesivo_no_coincide(self):
        datos = [{"total": 462276334.4}]
        res = verificar_respuesta("Ingresos por $462M.", datos)
        assert not res.fiel
        assert [c.texto for c in res.no_encontradas] == ["462"]

    def test_suma_hecha_por_la_ia_se_detecta(self):
        # 44,1 + 28,4 = 72,5: la IA lo sumó, no estaba en los datos
        datos = [{"area": "Jurídica", "pct": 44.1}, {"area": "Contable", "pct": 28.4}]
        res = verificar_respuesta("Jurídica (44,1%) y Contable (28,4%) concentran el 72,5%.", datos)
        assert [c.texto for c in res.no_encontradas] == ["72,5"]

    def test_signo_expresado_en_palabras(self):
        datos = [{"variacion_uyu": -2200000}]
        assert verificar_respuesta("Una caída de $2.200.000.", datos).fiel

    def test_datos_ya_formateados_como_texto(self):
        datos_texto = "Jurídica: $4.820.000 (39,5%) | Total: $12.200.000"
        assert verificar_respuesta("Jurídica facturó $ 4.820.000, el 39,5 %.", datos_texto).fiel

    def test_varias_fuentes(self):
        res = verificar_respuesta("Total $ 12.200.000 en 32 operaciones.",
                                  "Total: 12200000", {"sumas": {"cantidad": 32}})
        assert res.fiel
