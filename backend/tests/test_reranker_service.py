"""Tests del cliente de reranking sin llamadas de red reales."""
from __future__ import annotations

from unittest.mock import Mock, patch

import httpx
import pytest

from app.services import reranker_service as svc


class FakeClient:
    def __init__(self, *args, **kwargs):
        self.timeout = kwargs.get("timeout")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return None

    def post(self, url, json):
        response = Mock()
        response.raise_for_status = Mock()
        textos = json["text_2"]
        if isinstance(textos, list):
            response.json.return_value = {
                "data": [
                    {"index": 0, "object": "score", "score": 0.10},
                    {"index": 1, "object": "score", "score": 0.95},
                    {"index": 2, "object": "score", "score": 0.40},
                ]
            }
        else:
            score = 0.90 if "relevante" in textos else 0.05
            response.json.return_value = {"data": [{"index": 0, "object": "score", "score": score}]}
        return response


def test_rerankear_batch_ordena_por_score(monkeypatch):
    monkeypatch.setattr(svc.settings, "reranker_enabled", True)
    monkeypatch.setattr(svc.settings, "reranker_timeout_seconds", 60)

    with patch.object(svc.httpx, "Client", FakeClient):
        resultado = svc.rerankear("consulta", ["a", "b", "c"])

    assert resultado.aplicado is True
    assert [(score.index, score.score) for score in resultado.scores] == [
        (1, pytest.approx(0.95)),
        (2, pytest.approx(0.40)),
        (0, pytest.approx(0.10)),
    ]


def test_rerankear_fallo_degrada(monkeypatch, caplog):
    monkeypatch.setattr(svc.settings, "reranker_enabled", True)

    def client_falla(*args, **kwargs):
        raise httpx.ConnectError("sin conexión")

    with patch.object(svc.httpx, "Client", client_falla):
        resultado = svc.rerankear("consulta", ["doc"])

    assert resultado.aplicado is False
    assert resultado.scores == []
    assert resultado.motivo == "error"
    assert "se conserva orden híbrido original" in caplog.text


def test_rerankear_disabled_saltea(monkeypatch):
    monkeypatch.setattr(svc.settings, "reranker_enabled", False)

    with patch.object(svc.httpx, "Client") as client_mock:
        resultado = svc.rerankear("consulta", ["doc"])

    assert resultado.aplicado is False
    assert resultado.motivo == "disabled"
    client_mock.assert_not_called()


def test_rerankear_batch_falla_y_usa_individual(monkeypatch):
    monkeypatch.setattr(svc.settings, "reranker_enabled", True)
    llamadas = {"n": 0}

    class BatchFallaIndividualOk(FakeClient):
        def post(self, url, json):
            if isinstance(json["text_2"], list):
                raise svc.RerankerError("batch no soportado")
            llamadas["n"] += 1
            return super().post(url, json)

    with patch.object(svc.httpx, "Client", BatchFallaIndividualOk):
        resultado = svc.rerankear("consulta", ["ajeno", "relevante"])

    assert resultado.aplicado is True
    assert llamadas["n"] == 2
    assert [(score.index, score.score) for score in resultado.scores] == [
        (1, pytest.approx(0.90)),
        (0, pytest.approx(0.05)),
    ]
