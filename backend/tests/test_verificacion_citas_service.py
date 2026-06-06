"""Tests de verificación de respaldo de citas sin llamadas reales de red."""
from __future__ import annotations

from unittest.mock import Mock, patch

import httpx

from app.services import verificacion_citas_service as svc
from app.services.generacion_fundada_service import MARCADOR_ABSTENCION


class FakeClient:
    respuestas = ["RESPALDADA"]
    timeout = False
    llamadas = 0
    payloads = []

    def __init__(self, *args, **kwargs):
        self.timeout_value = kwargs.get("timeout")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return None

    def post(self, url, json, headers):
        FakeClient.llamadas += 1
        FakeClient.payloads.append(json)
        if FakeClient.timeout:
            raise httpx.TimeoutException("timeout")

        respuesta = FakeClient.respuestas.pop(0) if FakeClient.respuestas else "RESPALDADA"
        response = Mock()
        response.raise_for_status = Mock()
        response.json.return_value = {
            "choices": [
                {
                    "message": {
                        "content": respuesta,
                    }
                }
            ]
        }
        return response


def _fragmento(texto: str = "Es delito toda acción u omisión expresamente prevista por la ley penal."):
    return {
        "id": "f1",
        "texto": texto,
        "texto_contextualizado": texto,
        "metadata_cita": {"numero_articulo": "1"},
    }


def setup_function():
    FakeClient.respuestas = ["RESPALDADA"]
    FakeClient.timeout = False
    FakeClient.llamadas = 0
    FakeClient.payloads = []


def test_oracion_respaldada():
    with patch.object(svc.httpx, "Client", FakeClient):
        resultado = svc.verificar_respaldo_citas(
            "El delito es una acción u omisión prevista por la ley penal [F1].",
            [_fragmento()],
        )

    assert resultado.estado == "verificado"
    assert resultado.respaldo_completo is True
    assert resultado.total_llamadas_juez == 1
    assert resultado.veredictos[0].veredicto == "RESPALDADA"
    assert resultado.veredictos[0].marcadores == ["F1"]
    assert FakeClient.payloads[0]["temperature"] == 0.0


def test_oracion_no_respaldada():
    FakeClient.respuestas = ["NO_RESPALDADA"]

    with patch.object(svc.httpx, "Client", FakeClient):
        resultado = svc.verificar_respaldo_citas(
            "La pena por la tentativa es de veinte años de penitenciaría [F1].",
            [_fragmento("La tentativa se castiga con una tercera parte de la pena del delito consumado.")],
        )

    assert resultado.respaldo_completo is False
    assert resultado.no_respaldadas[0].oracion.startswith("La pena por la tentativa")
    assert resultado.dudosas == []


def test_dato_cuantitativo_de_pena_no_presente_es_no_respaldada_sin_juez():
    FakeClient.respuestas = ["RESPALDADA"]

    with patch.object(svc.httpx, "Client", FakeClient):
        resultado = svc.verificar_respaldo_citas(
            "La pena por la tentativa es de veinte años de penitenciaría [F1].",
            [_fragmento("La tentativa se castiga con una tercera parte de la pena del delito consumado.")],
        )

    assert resultado.respaldo_completo is False
    assert resultado.no_respaldadas[0].veredicto == "NO_RESPALDADA"
    assert resultado.no_respaldadas[0].respuesta_juez == "regla_deterministica_dato_cuantitativo_no_presente"
    assert resultado.total_llamadas_juez == 0
    assert FakeClient.llamadas == 0


def test_oracion_dudosa():
    FakeClient.respuestas = ["DUDOSA"]

    with patch.object(svc.httpx, "Client", FakeClient):
        resultado = svc.verificar_respaldo_citas("De los fragmentos se desprende una regla general [F1].", [_fragmento()])

    assert resultado.respaldo_completo is False
    assert resultado.no_respaldadas == []
    assert resultado.dudosas[0].veredicto == "DUDOSA"


def test_respuesta_juez_no_parseable_queda_dudosa(caplog):
    FakeClient.respuestas = ["No puedo determinarlo"]

    with patch.object(svc.httpx, "Client", FakeClient):
        resultado = svc.verificar_respaldo_citas("El delito requiere previsión legal [F1].", [_fragmento()])

    assert resultado.respaldo_completo is False
    assert resultado.dudosas[0].respuesta_juez == "No puedo determinarlo"
    assert "Veredicto no parseable" in caplog.text


def test_abstencion_no_llama_al_juez():
    with patch.object(svc.httpx, "Client", FakeClient):
        resultado = svc.verificar_respaldo_citas(
            f"{MARCADOR_ABSTENCION} Los fragmentos consultados tratan sobre delitos, pero no contienen derecho laboral.",
            [_fragmento()],
        )

    assert resultado.abstencion is True
    assert resultado.respaldo_completo is True
    assert resultado.total_llamadas_juez == 0
    assert FakeClient.llamadas == 0


def test_oracion_sin_cita_se_lista_y_no_se_juzga():
    with patch.object(svc.httpx, "Client", FakeClient):
        resultado = svc.verificar_respaldo_citas(
            "La primera oración no tiene cita. El delito requiere previsión legal [F1].",
            [_fragmento()],
        )

    assert [item.oracion for item in resultado.sin_cita] == ["La primera oración no tiene cita."]
    assert resultado.total_llamadas_juez == 1
    assert resultado.respaldo_completo is True


def test_fallo_ollama_no_devuelve_respaldo_completo():
    FakeClient.timeout = True

    with patch.object(svc.httpx, "Client", FakeClient):
        resultado = svc.verificar_respaldo_citas("El delito requiere previsión legal [F1].", [_fragmento()])

    assert resultado.estado == "no_verificado"
    assert resultado.respaldo_completo is False
    assert resultado.total_llamadas_juez == 1
    assert resultado.errores


def test_marcador_sin_fragmento_valido_es_no_respaldada_sin_llamar_juez():
    with patch.object(svc.httpx, "Client", FakeClient):
        resultado = svc.verificar_respaldo_citas("Regla citada contra un fragmento inexistente [F2].", [_fragmento()])

    assert resultado.respaldo_completo is False
    assert resultado.no_respaldadas[0].respuesta_juez == "sin_fragmentos_validos"
    assert resultado.total_llamadas_juez == 0
    assert FakeClient.llamadas == 0
