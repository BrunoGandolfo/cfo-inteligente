"""
Tests unitarios para scripts/download_impo.py.

Cubren:
- Clasificación de resultados de download_norma()
- Persistencia de marcar_descarga_fallida()
- Coordinación de descargar_con_busqueda_anio()
"""

from unittest.mock import MagicMock, patch

import pytest
import requests

from app.models.norma import Norma
from scripts.download_impo import (
    DownloadOutcome,
    DownloadResult,
    MAX_RETRIES,
    descargar_con_busqueda_anio,
    download_norma,
    marcar_descarga_fallida,
)


def _build_response(
    *,
    status_code: int = 200,
    headers: dict | None = None,
    text: str = "",
    json_data: dict | None = None,
    json_side_effect: Exception | None = None,
):
    """Construye un Response mockeado para requests.get."""
    response = MagicMock()
    response.status_code = status_code
    response.headers = headers or {}
    response.text = text
    response.raise_for_status.return_value = None

    if json_side_effect is not None:
        response.json.side_effect = json_side_effect
    else:
        response.json.return_value = json_data

    return response


def _sample_norma_data():
    """Payload mínimo válido para persist_norma."""
    return {
        "nombreNorma": "Norma de prueba",
        "fechaPromulgacion": "01/01/2024",
        "fechaPublicacion": "02/01/2024",
        "indexacionNorma": "Indexación test",
        "vistos": "Vistos test",
        "referenciasNorma": "Referencias test",
        "articulos": [],
    }


class TestDownloadNorma:
    """Tests unitarios de clasificación para download_norma()."""

    @patch("scripts.download_impo.requests.get")
    def test_download_norma_retorna_ok_con_json_valido(self, mock_get):
        # Arrange
        payload = _sample_norma_data()
        mock_get.return_value = _build_response(
            status_code=200,
            headers={"Content-Type": "application/json"},
            text='{"nombreNorma":"Norma de prueba"}',
            json_data=payload,
        )

        # Act
        result = download_norma("LEY", 20000, 2024)

        # Assert
        assert result.outcome == DownloadOutcome.OK
        assert result.data == payload
        assert result.error_detail is None
        assert mock_get.call_count == 1

    @patch("scripts.download_impo.requests.get")
    def test_download_norma_retorna_not_found_con_404(self, mock_get):
        # Arrange
        mock_get.return_value = _build_response(status_code=404)

        # Act
        result = download_norma("LEY", 99999, 2024)

        # Assert
        assert result.outcome == DownloadOutcome.NOT_FOUND
        assert result.data is None
        assert result.error_detail is None
        assert mock_get.call_count == 1

    @patch("scripts.download_impo.requests.get")
    def test_download_norma_retorna_not_found_con_410(self, mock_get):
        # Arrange
        mock_get.return_value = _build_response(status_code=410)

        # Act
        result = download_norma("LEY", 99998, 2024)

        # Assert
        assert result.outcome == DownloadOutcome.NOT_FOUND
        assert result.data is None
        assert result.error_detail is None
        assert mock_get.call_count == 1

    @patch("scripts.download_impo.requests.get")
    def test_download_norma_retorna_failed_con_html_en_vez_de_json(self, mock_get):
        # Arrange
        mock_get.return_value = _build_response(
            status_code=200,
            headers={"Content-Type": "text/html"},
            text="<html><body>Servicio temporalmente no disponible</body></html>",
        )

        # Act
        result = download_norma("LEY", 20001, 2024)

        # Assert
        assert result.outcome == DownloadOutcome.FAILED
        assert result.data is None
        assert result.error_detail == "respuesta no-json"
        assert mock_get.call_count == 1

    @patch("scripts.download_impo.time.sleep", return_value=None)
    @patch("scripts.download_impo.requests.get")
    def test_download_norma_retorna_failed_con_json_malformado(self, mock_get, mock_sleep):
        # Arrange
        mock_get.return_value = _build_response(
            status_code=200,
            headers={"Content-Type": "application/json"},
            text='{"nombreNorma": invalid}',
            json_side_effect=ValueError("json inválido"),
        )

        # Act
        result = download_norma("LEY", 20002, 2024)

        # Assert
        assert result.outcome == DownloadOutcome.FAILED
        assert result.data is None
        assert result.error_detail == "json invalido"
        assert mock_get.call_count == MAX_RETRIES
        assert mock_sleep.call_count == MAX_RETRIES - 1

    @patch("scripts.download_impo.time.sleep", return_value=None)
    @patch("scripts.download_impo.requests.get")
    def test_download_norma_retorna_failed_con_timeout(self, mock_get, mock_sleep):
        # Arrange
        mock_get.side_effect = requests.exceptions.Timeout("timeout de prueba")

        # Act
        result = download_norma("LEY", 20003, 2024)

        # Assert
        assert result.outcome == DownloadOutcome.FAILED
        assert result.data is None
        assert result.error_detail == "timeout"
        assert mock_get.call_count == MAX_RETRIES
        assert mock_sleep.call_count == MAX_RETRIES - 1

    @patch("scripts.download_impo.time.sleep", return_value=None)
    @patch("scripts.download_impo.requests.get")
    def test_download_norma_retorna_failed_con_connection_error(self, mock_get, mock_sleep):
        # Arrange
        mock_get.side_effect = requests.exceptions.ConnectionError("sin red")

        # Act
        result = download_norma("LEY", 20004, 2024)

        # Assert
        assert result.outcome == DownloadOutcome.FAILED
        assert result.data is None
        assert result.error_detail == "error de red"
        assert mock_get.call_count == MAX_RETRIES
        assert mock_sleep.call_count == MAX_RETRIES - 1


class TestMarcarDescargaFallida:
    """Tests de persistencia para marcar_descarga_fallida()."""

    def test_marcar_descarga_fallida_crea_registro_nuevo(self, db_session):
        # Arrange
        assert db_session.query(Norma).count() == 0

        # Act
        marcar_descarga_fallida(db_session, "LEY", 21000, 2024, "timeout")

        # Assert
        norma = db_session.query(Norma).filter_by(tipo_norma="LEY", numero=21000, anio=2024).one()
        assert norma.descarga_estado == "descarga_fallida"
        assert norma.descarga_error == "timeout"

    def test_marcar_descarga_fallida_no_degrada_estado_ok(self, db_session):
        # Arrange
        norma = Norma(
            tipo_norma="LEY",
            numero=21001,
            anio=2024,
            descarga_estado="ok",
            descarga_error=None,
        )
        db_session.add(norma)
        db_session.flush()

        # Act
        marcar_descarga_fallida(db_session, "LEY", 21001, 2024, "timeout")

        # Assert
        actual = db_session.query(Norma).filter_by(tipo_norma="LEY", numero=21001, anio=2024).one()
        assert actual.descarga_estado == "ok"
        assert actual.descarga_error is None

    def test_marcar_descarga_fallida_actualiza_desde_not_found(self, db_session):
        # Arrange
        norma = Norma(
            tipo_norma="LEY",
            numero=21002,
            anio=2024,
            descarga_estado="not_found",
            descarga_error=None,
        )
        db_session.add(norma)
        db_session.flush()

        # Act
        marcar_descarga_fallida(db_session, "LEY", 21002, 2024, "json invalido")

        # Assert
        actual = db_session.query(Norma).filter_by(tipo_norma="LEY", numero=21002, anio=2024).one()
        assert actual.descarga_estado == "descarga_fallida"
        assert actual.descarga_error == "json invalido"

    def test_marcar_descarga_fallida_actualiza_error_detail_si_ya_existe(self, db_session):
        # Arrange
        norma = Norma(
            tipo_norma="LEY",
            numero=21003,
            anio=2024,
            descarga_estado="descarga_fallida",
            descarga_error="error viejo",
        )
        db_session.add(norma)
        db_session.flush()

        # Act
        marcar_descarga_fallida(db_session, "LEY", 21003, 2024, "error nuevo")

        # Assert
        actual = db_session.query(Norma).filter_by(tipo_norma="LEY", numero=21003, anio=2024).one()
        assert actual.descarga_estado == "descarga_fallida"
        assert actual.descarga_error == "error nuevo"


class TestDescargarConBusquedaAnio:
    """Tests de coordinación para descargar_con_busqueda_anio()."""

    @patch("scripts.download_impo.time.sleep", return_value=None)
    @patch("scripts.download_impo.download_norma")
    def test_descargar_con_busqueda_anio_retorna_true_en_primer_ok(self, mock_download, mock_sleep, db_session):
        # Arrange
        payload = _sample_norma_data()
        mock_download.return_value = DownloadResult(
            outcome=DownloadOutcome.OK,
            data=payload,
        )

        # Act
        ok = descargar_con_busqueda_anio(db_session, "LEY", 22000, [2022, 2023, 2024])

        # Assert
        assert ok is True
        assert mock_download.call_count == 1
        mock_download.assert_called_once_with("LEY", 22000, 2022)

        norma = db_session.query(Norma).filter_by(tipo_norma="LEY", numero=22000, anio=2022).one()
        assert norma.descarga_estado == "ok"
        assert norma.nombre == "Norma de prueba"

    @patch("scripts.download_impo.time.sleep", return_value=None)
    @patch("scripts.download_impo.download_norma")
    def test_descargar_con_busqueda_anio_prueba_siguiente_si_not_found(self, mock_download, mock_sleep, db_session):
        # Arrange
        payload = _sample_norma_data()
        mock_download.side_effect = [
            DownloadResult(outcome=DownloadOutcome.NOT_FOUND),
            DownloadResult(outcome=DownloadOutcome.OK, data=payload),
        ]

        # Act
        ok = descargar_con_busqueda_anio(db_session, "LEY", 22001, [2022, 2023])

        # Assert
        assert ok is True
        assert mock_download.call_count == 2
        assert mock_download.call_args_list[0].args == ("LEY", 22001, 2022)
        assert mock_download.call_args_list[1].args == ("LEY", 22001, 2023)

        norma = db_session.query(Norma).filter_by(tipo_norma="LEY", numero=22001, anio=2023).one()
        assert norma.descarga_estado == "ok"

    @patch("scripts.download_impo.time.sleep", return_value=None)
    @patch("scripts.download_impo.download_norma")
    def test_descargar_con_busqueda_anio_marca_not_found_si_todos_devuelven_404(self, mock_download, mock_sleep, db_session):
        # Arrange
        mock_download.side_effect = [
            DownloadResult(outcome=DownloadOutcome.NOT_FOUND),
            DownloadResult(outcome=DownloadOutcome.NOT_FOUND),
            DownloadResult(outcome=DownloadOutcome.NOT_FOUND),
        ]

        # Act
        ok = descargar_con_busqueda_anio(db_session, "LEY", 22002, [2020, 2021, 2022])

        # Assert
        assert ok is False
        assert mock_download.call_count == 3

        norma = db_session.query(Norma).filter_by(tipo_norma="LEY", numero=22002, anio=2020).one()
        assert norma.descarga_estado == "not_found"
        assert norma.descarga_error is None

    @patch("scripts.download_impo.time.sleep", return_value=None)
    @patch("scripts.download_impo.download_norma")
    def test_descargar_con_busqueda_anio_marca_descarga_fallida_si_al_menos_un_failed(self, mock_download, mock_sleep, db_session):
        # Arrange
        mock_download.side_effect = [
            DownloadResult(outcome=DownloadOutcome.NOT_FOUND),
            DownloadResult(outcome=DownloadOutcome.NOT_FOUND),
            DownloadResult(outcome=DownloadOutcome.FAILED, error_detail="timeout"),
        ]

        # Act
        ok = descargar_con_busqueda_anio(db_session, "LEY", 22003, [2020, 2021, 2022])

        # Assert
        assert ok is False
        assert mock_download.call_count == 3

        norma = db_session.query(Norma).filter_by(tipo_norma="LEY", numero=22003, anio=2020).one()
        assert norma.descarga_estado == "descarga_fallida"
        assert norma.descarga_error == "2022: timeout"

