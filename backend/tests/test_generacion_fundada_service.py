"""Tests de generación fundada sin llamadas de red reales."""
from __future__ import annotations

from unittest.mock import Mock, patch

import httpx
import pytest

from app.services import generacion_fundada_service as svc


class FakeClient:
    respuesta = "El delito es una acción u omisión prevista por la ley penal [F1]."
    status_error = False
    timeout = False
    ultimo_payload = None

    def __init__(self, *args, **kwargs):
        self.timeout_value = kwargs.get("timeout")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return None

    def post(self, url, json, headers):
        FakeClient.ultimo_payload = json
        if FakeClient.timeout:
            raise httpx.TimeoutException("timeout")

        response = Mock()
        if FakeClient.status_error:
            response.status_code = 500
            response.text = "error"
            response.raise_for_status = Mock(side_effect=httpx.HTTPStatusError("error", request=Mock(), response=response))
        else:
            response.raise_for_status = Mock()
        response.json.return_value = {
            "choices": [
                {
                    "message": {
                        "content": FakeClient.respuesta,
                    }
                }
            ]
        }
        return response


def _fragmento(texto: str = "Es delito toda acción u omisión expresamente prevista por la ley penal."):
    return {
        "id": "f1",
        "texto": texto,
        "texto_contextualizado": f"[CODIGO PENAL. APROBACION], Artículo 1 — Concepto del delito: {texto}",
        "metadata_cita": {
            "nombre": "Código Penal",
            "numero_articulo": "1",
            "titulo": "Concepto del delito",
        },
    }


def setup_function():
    FakeClient.respuesta = "El delito es una acción u omisión prevista por la ley penal [F1]."
    FakeClient.status_error = False
    FakeClient.timeout = False
    FakeClient.ultimo_payload = None


def test_generar_respuesta_normal_con_citas_por_indice(monkeypatch):
    monkeypatch.setattr(svc.settings, "rag_generacion_model", "qwen3.6:27b")

    with patch.object(svc.httpx, "Client", FakeClient):
        resultado = svc.generar_respuesta_fundada("qué es el delito", [_fragmento()])

    assert resultado.abstencion is False
    assert resultado.respuesta == "El delito es una acción u omisión prevista por la ley penal [F1]."
    assert resultado.respuesta_renderizada == "El delito es una acción u omisión prevista por la ley penal (Código Penal, art. 1)."
    assert resultado.citas == [
        {
            "marcador": "F1",
            "indice_fragmento": 0,
            "cita_legible": "(Código Penal, art. 1)",
            "metadata_cita": {
                "nombre": "Código Penal",
                "numero_articulo": "1",
                "titulo": "Concepto del delito",
            },
        }
    ]
    assert resultado.citas_invalidas == []
    assert resultado.fragmentos_usados[0]["metadata_cita"]["numero_articulo"] == "1"
    assert resultado.modelo == "qwen3.6:27b"
    assert FakeClient.ultimo_payload["messages"][1]["content"].endswith("/no_think")
    assert "No escribas citas humanas" in FakeClient.ultimo_payload["messages"][1]["content"]


def test_cita_inventada_se_remueve_y_se_lista(caplog):
    FakeClient.respuesta = "El delito exige previsión legal [F1]. También aplica una regla inexistente [F99]."

    with patch.object(svc.httpx, "Client", FakeClient):
        resultado = svc.generar_respuesta_fundada("qué es el delito", [_fragmento()])

    assert resultado.respuesta == "El delito exige previsión legal [F1]. También aplica una regla inexistente [F99]."
    assert resultado.respuesta_renderizada == (
        "El delito exige previsión legal (Código Penal, art. 1). También aplica una regla inexistente."
    )
    assert resultado.citas_invalidas == ["F99"]
    assert resultado.citas[0]["marcador"] == "F1"
    assert "Cita inventada detectada" in caplog.text


def test_cita_fuera_de_fragmentos_incluidos_se_remueve(caplog):
    texto_largo = "x" * 5000
    fragmentos = [_fragmento(texto_largo) for _ in range(20)]
    _, fragmentos_incluidos = svc.preparar_contexto_fragmentos(fragmentos)
    marcador_no_incluido = fragmentos_incluidos + 1
    assert marcador_no_incluido <= len(fragmentos)

    FakeClient.respuesta = f"El modelo no vio este fragmento [F{marcador_no_incluido}]."

    with patch.object(svc.httpx, "Client", FakeClient):
        resultado = svc.generar_respuesta_fundada("qué es el delito", fragmentos)

    assert resultado.citas_invalidas == [f"F{marcador_no_incluido}"]
    assert resultado.citas == []
    assert resultado.respuesta_renderizada == "El modelo no vio este fragmento."
    assert "Cita inventada detectada" in caplog.text


def test_detecta_abstencion_por_marcador():
    FakeClient.respuesta = (
        "SIN_BASE_SUFICIENTE Los fragmentos consultados tratan sobre delitos, "
        "pero no contienen plazos de despido rural."
    )

    with patch.object(svc.httpx, "Client", FakeClient):
        resultado = svc.generar_respuesta_fundada("consulta fuera del corpus", [_fragmento()])

    assert resultado.abstencion is True
    assert resultado.respuesta.startswith("SIN_BASE_SUFICIENTE")
    assert resultado.respuesta_renderizada == resultado.respuesta
    assert resultado.citas == []
    assert resultado.citas_invalidas == []


def test_error_ollama_lanza_excepcion_tipada():
    FakeClient.timeout = True

    with patch.object(svc.httpx, "Client", FakeClient):
        with pytest.raises(svc.GeneracionFundadaError):
            svc.generar_respuesta_fundada("qué es el delito", [_fragmento()])


def test_contexto_respeta_capeo_por_fragmento_y_total():
    texto_largo = "x" * 5000
    fragmentos = [_fragmento(texto_largo) for _ in range(20)]

    contexto, fragmentos_incluidos = svc.preparar_contexto_fragmentos(fragmentos)

    assert len(contexto) <= svc.CONTEXTO_MAX_CHARS
    assert "x" * (svc.CONTEXTO_TEXTO_POR_FRAGMENTO + 1) not in contexto
    assert "..." in contexto
    assert fragmentos_incluidos < 20
    assert contexto.count("[F") == fragmentos_incluidos
