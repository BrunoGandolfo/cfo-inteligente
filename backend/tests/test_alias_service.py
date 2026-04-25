"""Tests del servicio de resolución de alias jurídicos."""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

import pytest
from sqlalchemy.exc import IntegrityError

from app.models.ley_alias import LeyAlias
from app.models.norma import Norma
from app.services.alias_service import listar_alias, normalizar_alias, resolver_alias


def _crear_norma(
    db_session,
    *,
    numero: int,
    anio: int,
    nombre: str,
    tipo_norma: str = "Ley",
) -> Norma:
    existente = (
        db_session.query(Norma)
        .filter(
            Norma.tipo_norma == tipo_norma,
            Norma.numero == numero,
            Norma.anio == anio,
        )
        .first()
    )
    if existente is not None:
        return existente

    norma = Norma(
        id=uuid4(),
        tipo_norma=tipo_norma,
        numero=numero,
        anio=anio,
        nombre=nombre,
    )
    db_session.add(norma)
    db_session.flush()
    return norma


def _crear_alias(db_session, *, alias: str, norma: Norma, deleted_at=None) -> LeyAlias:
    alias_normalizado = normalizar_alias(alias)
    existente = db_session.query(LeyAlias).filter(LeyAlias.alias == alias_normalizado).first()
    if existente is not None:
        existente.norma_id = norma.id
        existente.deleted_at = deleted_at
        db_session.flush()
        return existente

    ley_alias = LeyAlias(
        id=uuid4(),
        alias=alias,
        norma_id=norma.id,
        deleted_at=deleted_at,
    )
    db_session.add(ley_alias)
    db_session.flush()
    return ley_alias


class TestResolverAlias:
    def test_resuelve_alias_exacto(self, db_session):
        norma = _crear_norma(
            db_session,
            numero=19889,
            anio=2020,
            nombre="Ley de Urgente Consideración",
        )
        _crear_alias(db_session, alias="LUC", norma=norma)

        result = resolver_alias(db_session, "LUC")

        assert result is not None
        assert result.numero == 19889
        assert result.anio == 2020

    @pytest.mark.parametrize("consulta", ["luc", "LUC", "L.U.C.", "Luc"])
    def test_resuelve_case_insensitive_y_puntuacion(self, db_session, consulta):
        norma = _crear_norma(
            db_session,
            numero=19889,
            anio=2020,
            nombre="Ley de Urgente Consideración",
        )
        _crear_alias(db_session, alias="LUC", norma=norma)

        result = resolver_alias(db_session, consulta)

        assert result is not None
        assert result.numero == 19889
        assert result.anio == 2020

    def test_resuelve_tolerando_acentos_y_espacios(self, db_session):
        norma = _crear_norma(
            db_session,
            numero=15750,
            anio=1985,
            nombre="Ley Orgánica de la Judicatura y de Organización de los Tribunales",
        )
        _crear_alias(db_session, alias="Ley Orgánica de la Judicatura", norma=norma)

        result = resolver_alias(db_session, " ley organica   de la judicatura ")

        assert result is not None
        assert result.numero == 15750
        assert result.anio == 1985

    def test_alias_no_encontrado_retorna_none(self, db_session):
        result = resolver_alias(db_session, "alias inexistente")

        assert result is None

    def test_ignora_alias_soft_delete(self, db_session):
        norma = _crear_norma(
            db_session,
            numero=19574,
            anio=2017,
            nombre="Ley Integral contra el Lavado de Activos",
        )
        _crear_alias(
            db_session,
            alias="Ley Antilavado",
            norma=norma,
            deleted_at=datetime.now(timezone.utc),
        )

        result = resolver_alias(db_session, "ley antilavado")

        assert result is None


class TestListarAlias:
    def test_lista_alias_activos_ordenados(self, db_session):
        norma_luc = _crear_norma(
            db_session,
            numero=19889,
            anio=2020,
            nombre="Ley de Urgente Consideración",
        )
        norma_lavado = _crear_norma(
            db_session,
            numero=19574,
            anio=2017,
            nombre="Ley Integral contra el Lavado de Activos",
        )
        _crear_alias(db_session, alias="Ley Antilavado", norma=norma_lavado)
        _crear_alias(db_session, alias="LUC", norma=norma_luc)
        _crear_alias(
            db_session,
            alias="Alias Borrado",
            norma=norma_luc,
            deleted_at=datetime.now(timezone.utc),
        )

        aliases = listar_alias(db_session)
        aliases_relevantes = [alias for alias in aliases if alias.alias in {"LEYANTILAVADO", "LUC", "ALIASBORRADO"}]

        assert [alias.alias for alias in aliases_relevantes] == ["LEYANTILAVADO", "LUC"]
        assert [alias.norma.numero for alias in aliases_relevantes] == [19574, 19889]


class TestIntegridadReferencial:
    def test_no_permite_alias_sin_norma(self, db_session):
        alias = LeyAlias(
            id=uuid4(),
            alias="Sin Norma",
            norma_id=uuid4(),
        )
        db_session.add(alias)

        with pytest.raises(IntegrityError):
            db_session.commit()
        db_session.rollback()
