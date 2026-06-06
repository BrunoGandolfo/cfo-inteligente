"""Tests del orquestador puro del motor jurídico."""
from __future__ import annotations

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.services import motor_juridico_orchestrator as svc
from app.services.generacion_fundada_service import GeneracionFundadaError


def _generacion(*, abstencion: bool = False):
    return SimpleNamespace(
        respuesta="El delito requiere previsión legal [F1].",
        respuesta_renderizada="El delito requiere previsión legal (Código Penal, art. 1).",
        abstencion=abstencion,
        fragmentos_usados=[{"id": "f1", "texto": "Es delito toda acción prevista por la ley penal."}],
        citas=[{"marcador": "F1"}],
        citas_invalidas=[],
    )


def _verificacion(*, estado: str = "verificado", respaldo_completo: bool = True):
    return SimpleNamespace(
        estado=estado,
        respaldo_completo=respaldo_completo,
        errores=[] if estado == "verificado" else ["timeout"],
        no_respaldadas=[],
        dudosas=[],
        sin_cita=[],
        total_llamadas_juez=1,
    )


def test_encadena_servicios_en_orden_y_argumentos(monkeypatch):
    llamadas = []
    fragmentos = [{"id": "f1"}]
    generacion = _generacion()
    verificacion = _verificacion()

    def fake_buscar(query, db, *, fuente):
        llamadas.append("busqueda")
        assert query == "qué es el delito"
        assert db == "db"
        assert fuente == "NORMATIVA"
        return fragmentos

    def fake_generar(query, frags):
        llamadas.append("generacion")
        assert query == "qué es el delito"
        assert frags is fragmentos
        return generacion

    def fake_verificar(respuesta, fragmentos_usados):
        llamadas.append("verificacion")
        assert respuesta == generacion.respuesta
        assert fragmentos_usados is generacion.fragmentos_usados
        return verificacion

    monkeypatch.setattr(svc, "buscar_hibrido_fragmentos", fake_buscar)
    monkeypatch.setattr(svc, "generar_respuesta_fundada", fake_generar)
    monkeypatch.setattr(svc, "verificar_respaldo_citas", fake_verificar)

    resultado = svc.consultar_motor_juridico("qué es el delito", "db")

    assert llamadas == ["busqueda", "generacion", "verificacion"]
    assert resultado.estado == "ok"
    assert resultado.query == "qué es el delito"
    assert resultado.cantidad_fragmentos == 1
    assert resultado.respuesta_cruda == generacion.respuesta
    assert resultado.respuesta_renderizada == generacion.respuesta_renderizada
    assert resultado.verificacion is verificacion
    assert resultado.latencias.busqueda_s > 0
    assert resultado.latencias.generacion_s > 0
    assert resultado.latencias.verificacion_s > 0
    assert resultado.latencias.total_s > 0


def test_abstencion_fluye_a_estado_abstencion(monkeypatch):
    monkeypatch.setattr(svc, "buscar_hibrido_fragmentos", Mock(return_value=[{"id": "f1"}]))
    monkeypatch.setattr(svc, "generar_respuesta_fundada", Mock(return_value=_generacion(abstencion=True)))
    monkeypatch.setattr(svc, "verificar_respaldo_citas", Mock(return_value=_verificacion()))

    resultado = svc.consultar_motor_juridico("consulta fuera del corpus", "db")

    assert resultado.estado == "abstencion"
    assert resultado.abstencion is True


def test_verificacion_caida_devuelve_ok_sin_verificar(monkeypatch):
    monkeypatch.setattr(svc, "buscar_hibrido_fragmentos", Mock(return_value=[{"id": "f1"}]))
    monkeypatch.setattr(svc, "generar_respuesta_fundada", Mock(return_value=_generacion()))
    monkeypatch.setattr(
        svc,
        "verificar_respaldo_citas",
        Mock(return_value=_verificacion(estado="no_verificado", respaldo_completo=False)),
    )

    resultado = svc.consultar_motor_juridico("qué es el delito", "db")

    assert resultado.estado == "ok_sin_verificar"
    assert resultado.respuesta_cruda
    assert resultado.verificacion.estado == "no_verificado"


def test_generacion_caida_lanza_error_tipado_con_latencias(monkeypatch):
    monkeypatch.setattr(svc, "buscar_hibrido_fragmentos", Mock(return_value=[{"id": "f1"}]))
    monkeypatch.setattr(
        svc,
        "generar_respuesta_fundada",
        Mock(side_effect=GeneracionFundadaError("ollama caído")),
    )
    verificar = Mock()
    monkeypatch.setattr(svc, "verificar_respaldo_citas", verificar)

    with pytest.raises(svc.MotorJuridicoError) as excinfo:
        svc.consultar_motor_juridico("qué es el delito", "db")

    assert "ollama caído" in str(excinfo.value)
    assert excinfo.value.query == "qué es el delito"
    assert excinfo.value.latencias.busqueda_s >= 0
    assert excinfo.value.latencias.generacion_s >= 0
    assert excinfo.value.latencias.verificacion_s == 0.0
    assert excinfo.value.latencias.total_s >= 0
    assert verificar.call_count == 0
