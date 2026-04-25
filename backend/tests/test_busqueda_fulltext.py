"""Tests de búsqueda full-text PostgreSQL sobre normas_articulos."""

from time import perf_counter
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, text

from app.core.config import settings
from app.services.busqueda_fulltext_service import (
    buscar_articulos,
    buscar_articulos_en_norma,
)


_VECTOR_EXPR = """
    setweight(to_tsvector('spanish', coalesce(%(prefix)stitulo, '')), 'A') ||
    setweight(to_tsvector('spanish', coalesce(%(prefix)stexto, '')), 'B') ||
    setweight(to_tsvector('spanish', coalesce(%(prefix)snotas, '')), 'C') ||
    setweight(to_tsvector('spanish', coalesce(%(prefix)sindexacion, '')), 'C') ||
    setweight(to_tsvector('spanish', coalesce(%(prefix)sreferencias, '')), 'D')
"""


@pytest.fixture(scope="session", autouse=True)
def preparar_fulltext_normas_articulos(crear_tablas):
    """Replica la infraestructura full-text en la BD de test."""
    engine = create_engine(settings.test_database_url)
    with engine.begin() as conn:
        conn.execute(
            text(
                """
                ALTER TABLE normas_articulos
                ADD COLUMN IF NOT EXISTS documento_tsv tsvector
                """
            )
        )
        conn.execute(
            text(
                f"""
                CREATE OR REPLACE FUNCTION actualizar_normas_articulos_documento_tsv()
                RETURNS trigger
                LANGUAGE plpgsql
                AS $$
                BEGIN
                    NEW.documento_tsv := {_VECTOR_EXPR % {"prefix": "NEW."}};
                    RETURN NEW;
                END;
                $$;
                """
            )
        )
        conn.execute(
            text(
                """
                DROP TRIGGER IF EXISTS trg_normas_articulos_documento_tsv_update
                ON normas_articulos
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE TRIGGER trg_normas_articulos_documento_tsv_update
                BEFORE INSERT OR UPDATE OF titulo, texto, notas, indexacion, referencias
                ON normas_articulos
                FOR EACH ROW
                EXECUTE FUNCTION actualizar_normas_articulos_documento_tsv()
                """
            )
        )
        conn.execute(
            text(
                f"""
                UPDATE normas_articulos
                SET documento_tsv = {_VECTOR_EXPR % {"prefix": ""}}
                """
            )
        )
        conn.execute(
            text(
                """
                CREATE INDEX IF NOT EXISTS ix_normas_articulos_documento_tsv_gin
                ON normas_articulos
                USING GIN (documento_tsv)
                """
            )
        )
    engine.dispose()


def _insert_norma(db_session, *, tipo_norma: str, numero: int, anio: int, nombre: str) -> str:
    norma_id = str(uuid4())
    db_session.execute(
        text(
            """
            INSERT INTO normas (id, tipo_norma, numero, anio, nombre, descarga_estado)
            VALUES (:id, :tipo_norma, :numero, :anio, :nombre, 'ok')
            """
        ),
        {
            "id": norma_id,
            "tipo_norma": tipo_norma,
            "numero": numero,
            "anio": anio,
            "nombre": nombre,
        },
    )
    db_session.flush()
    return norma_id


def _insert_articulo(
    db_session,
    *,
    norma_id: str,
    numero_articulo: str,
    titulo: str = "",
    texto_articulo: str = "",
    notas: str = "",
    referencias: str = "",
    indexacion: str = "",
) -> str:
    articulo_id = str(uuid4())
    db_session.execute(
        text(
            """
            INSERT INTO normas_articulos (
                id, norma_id, numero_articulo, titulo, texto, notas, referencias, indexacion
            ) VALUES (
                :id, :norma_id, :numero_articulo, :titulo, :texto, :notas, :referencias, :indexacion
            )
            """
        ),
        {
            "id": articulo_id,
            "norma_id": norma_id,
            "numero_articulo": numero_articulo,
            "titulo": titulo,
            "texto": texto_articulo,
            "notas": notas,
            "referencias": referencias,
            "indexacion": indexacion,
        },
    )
    db_session.flush()
    return articulo_id


class TestBusquedaFulltext:
    def test_busqueda_fulltext_ignora_stopwords_espanol(self, db_session):
        # Arrange
        norma_id = _insert_norma(
            db_session,
            tipo_norma="LEY",
            numero=18083,
            anio=2006,
            nombre="Reforma tributaria",
        )
        _insert_articulo(
            db_session,
            norma_id=norma_id,
            numero_articulo="1",
            titulo="Rentas de fuente uruguaya",
            texto_articulo="Las rentas de fuente uruguaya quedarán gravadas según la presente ley.",
        )

        # Act
        solo_stopwords = buscar_articulos(db_session, "de la y el", limit=10)
        con_stopwords = buscar_articulos_en_norma(
            db_session,
            "rentas de la fuente uruguaya",
            tipo_norma="LEY",
            numero_norma=18083,
            anio_norma=2006,
            limit=10,
        )

        # Assert
        assert solo_stopwords == []
        assert len(con_stopwords) == 1
        assert con_stopwords[0].numero_articulo == "1"

    def test_busqueda_fulltext_aplica_stemming_espanol(self, db_session):
        # Arrange
        norma_id = _insert_norma(
            db_session,
            tipo_norma="LEY",
            numero=18100,
            anio=2007,
            nombre="Sociedades comerciales",
        )
        _insert_articulo(
            db_session,
            norma_id=norma_id,
            numero_articulo="7",
            titulo="Sociedades anónimas",
            texto_articulo="Las sociedades anónimas y demás sociedades comerciales deberán inscribirse.",
        )

        # Act
        resultados = buscar_articulos(db_session, "sociedad", limit=10)

        # Assert
        assert len(resultados) == 1
        assert resultados[0].numero_norma == 18100
        assert resultados[0].numero_articulo == "7"

    def test_busqueda_fulltext_ordena_por_rank_descendente(self, db_session):
        # Arrange
        norma_id = _insert_norma(
            db_session,
            tipo_norma="LEY",
            numero=18101,
            anio=2007,
            nombre="Norma de ranking",
        )
        _insert_articulo(
            db_session,
            norma_id=norma_id,
            numero_articulo="1",
            titulo="Rentas de fuente uruguaya",
            texto_articulo=(
                "Las rentas de fuente uruguaya comprenden rentas empresariales y otras "
                "rentas de fuente uruguaya para personas físicas y jurídicas."
            ),
        )
        _insert_articulo(
            db_session,
            norma_id=norma_id,
            numero_articulo="2",
            titulo="Fuente uruguaya",
            texto_articulo="Las rentas se considerarán de fuente uruguaya en determinados casos.",
        )

        # Act
        resultados = buscar_articulos(
            db_session,
            "rentas fuente uruguaya",
            tipo_norma="LEY",
            numero_norma=18101,
            anio_norma=2007,
            limit=10,
        )

        # Assert
        assert len(resultados) == 2
        assert resultados[0].numero_articulo == "1"
        assert resultados[0].rank > resultados[1].rank

    def test_busqueda_fulltext_filtra_por_norma_y_devuelve_multiples_hits(self, db_session):
        # Arrange
        ley_tributaria_id = _insert_norma(
            db_session,
            tipo_norma="LEY",
            numero=18083,
            anio=2006,
            nombre="Reforma tributaria",
        )
        ley_otra_id = _insert_norma(
            db_session,
            tipo_norma="LEY",
            numero=19574,
            anio=2018,
            nombre="Lavado de activos",
        )

        for numero_articulo in range(1, 7):
            _insert_articulo(
                db_session,
                norma_id=ley_tributaria_id,
                numero_articulo=str(numero_articulo),
                titulo=f"Rentas de fuente uruguaya {numero_articulo}",
                texto_articulo=(
                    "Las rentas de fuente uruguaya comprenderán actividades desarrolladas "
                    "en territorio nacional y otras rentas de fuente uruguaya."
                ),
            )

        _insert_articulo(
            db_session,
            norma_id=ley_otra_id,
            numero_articulo="20",
            titulo="Sujetos obligados",
            texto_articulo="Las personas políticamente expuestas tendrán controles reforzados.",
        )

        # Act
        resultados = buscar_articulos_en_norma(
            db_session,
            "rentas fuente uruguaya",
            tipo_norma="LEY",
            numero_norma=18083,
            anio_norma=2006,
            limit=10,
        )

        # Assert
        assert len(resultados) > 5
        assert all(resultado.numero_norma == 18083 for resultado in resultados)

    def test_busqueda_fulltext_consulta_tipica_responde_menos_200ms(self, db_session):
        # Arrange
        norma_id = _insert_norma(
            db_session,
            tipo_norma="LEY",
            numero=19574,
            anio=2018,
            nombre="Lavado de activos",
        )
        for numero_articulo in range(1, 501):
            texto_articulo = (
                "Artículo genérico sobre obligaciones de debida diligencia y prevención."
            )
            if numero_articulo in {5, 18, 33}:
                texto_articulo = (
                    "Las personas políticamente expuestas deberán ser sometidas a "
                    "medidas reforzadas de debida diligencia."
                )
            _insert_articulo(
                db_session,
                norma_id=norma_id,
                numero_articulo=str(numero_articulo),
                titulo=f"Artículo {numero_articulo}",
                texto_articulo=texto_articulo,
            )

        db_session.execute(text("ANALYZE normas_articulos"))
        db_session.flush()

        # Act
        inicio = perf_counter()
        resultados = buscar_articulos_en_norma(
            db_session,
            "personas políticamente expuestas",
            tipo_norma="LEY",
            numero_norma=19574,
            anio_norma=2018,
            limit=20,
        )
        elapsed = perf_counter() - inicio

        # Assert
        assert len(resultados) >= 3
        assert elapsed < 0.2
