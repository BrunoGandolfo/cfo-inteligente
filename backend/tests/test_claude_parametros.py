"""Tests de app.services.claude_parametros (modelo y lectura de respuestas)."""
from types import SimpleNamespace

from app.services.claude_parametros import parametros_claude, texto_de_respuesta


def _bloque(tipo, **campos):
    return SimpleNamespace(type=tipo, **campos)


class TestParametrosClaude:
    def test_usa_sonnet_vigente_sin_parametros_de_muestreo(self):
        params = parametros_claude()
        assert params["model"] == "claude-sonnet-5-5"
        assert params["thinking"] == {"type": "between_tools"}
        assert params["output_config"] == {"effort": "high"}
        for prohibido in ("temperature", "top_p", "top_k", "extra_body"):
            assert prohibido not in params

    def test_devuelve_copias_independientes(self):
        """Modificar el dict de una llamada no contamina la siguiente."""
        primero = parametros_claude()
        primero["thinking"]["type"] = "adaptive"
        assert parametros_claude()["thinking"] == {"type": "between_tools"}


class TestTextoDeRespuesta:
    def test_ignora_bloques_que_no_son_texto(self):
        respuesta = SimpleNamespace(content=[
            _bloque("thinking", thinking=""),
            _bloque("text", text="Hola "),
            _bloque("text", text="Bruno"),
        ])
        assert texto_de_respuesta(respuesta) == "Hola Bruno"

    def test_rechazo_sin_contenido_devuelve_vacio(self):
        respuesta = SimpleNamespace(content=[], stop_reason="refusal")
        assert texto_de_respuesta(respuesta) == ""

    def test_content_none_devuelve_vacio(self):
        assert texto_de_respuesta(SimpleNamespace(content=None)) == ""
