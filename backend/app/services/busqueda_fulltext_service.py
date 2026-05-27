"""Servicio de búsqueda full-text sobre artículos normativos usando PostgreSQL."""

from dataclasses import dataclass
from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session


@dataclass(frozen=True)
class ResultadoBusquedaArticulo:
    articulo_id: str
    norma_id: str
    tipo_norma: str
    numero_norma: int
    anio_norma: int
    nombre_norma: str | None
    numero_articulo: str
    titulo: str | None
    texto: str | None
    rank: float


_SQL_BUSQUEDA = text(
    """
    WITH terminos_normalizados AS (
        SELECT tsvector_to_array(to_tsvector('spanish', trim(:terminos))) AS lexemas
    ),
    consulta AS (
        SELECT CASE
            WHEN coalesce(array_length(lexemas, 1), 0) = 0 THEN NULL
            ELSE to_tsquery(
                'spanish',
                array_to_string(
                    ARRAY(
                        SELECT lexema || ':*'
                        FROM unnest(lexemas) AS lexema
                    ),
                    ' | '
                )
            )
        END AS q_any,
        CASE
            WHEN coalesce(array_length(lexemas, 1), 0) = 0 THEN NULL
            ELSE to_tsquery(
                'spanish',
                array_to_string(
                    ARRAY(
                        SELECT lexema || ':*'
                        FROM unnest(lexemas) AS lexema
                    ),
                    ' & '
                )
            )
        END AS q_all
        FROM terminos_normalizados
    )
    SELECT
        na.id::text AS articulo_id,
        na.norma_id::text AS norma_id,
        n.tipo_norma AS tipo_norma,
        n.numero AS numero_norma,
        n.anio AS anio_norma,
        n.nombre AS nombre_norma,
        na.numero_articulo AS numero_articulo,
        na.titulo AS titulo,
        na.texto AS texto,
        (
            ts_rank_cd(
                na.documento_tsv,
                coalesce(consulta.q_all, consulta.q_any),
                32
            ) * 10
            + ts_rank_cd(na.documento_tsv, consulta.q_any, 32)
            -- Boost por match en el nombre de la norma: peso alto (50) para
            -- que un nombre que coincide con el query (ej. "ley de sociedades
            -- comerciales" matcheando la Ley 16.060) domine sobre matches
            -- dispersos en artículos de leyes voluminosas (LUC, etc.).
            + ts_rank_cd(
                to_tsvector('spanish', coalesce(n.nombre, '')),
                coalesce(consulta.q_all, consulta.q_any),
                32
            ) * 50
        ) AS rank
    FROM normas_articulos na
    JOIN normas n ON n.id = na.norma_id
    CROSS JOIN consulta
    WHERE n.deleted_at IS NULL
      AND consulta.q_any IS NOT NULL
      AND na.documento_tsv @@ consulta.q_any
      AND (:tipo_norma IS NULL OR n.tipo_norma = :tipo_norma)
      AND (:numero_norma IS NULL OR n.numero = :numero_norma)
      AND (:anio_norma IS NULL OR n.anio = :anio_norma)
      AND (
            ts_rank_cd(
                na.documento_tsv,
                coalesce(consulta.q_all, consulta.q_any),
                32
            ) * 10
            + ts_rank_cd(na.documento_tsv, consulta.q_any, 32)
            + ts_rank_cd(
                to_tsvector('spanish', coalesce(n.nombre, '')),
                coalesce(consulta.q_all, consulta.q_any),
                32
            ) * 50
          ) >= :min_rank
    ORDER BY rank DESC, n.anio DESC, n.numero DESC, na.numero_articulo
    LIMIT :limit
    """
)


def _mapear_resultado(row: Any) -> ResultadoBusquedaArticulo:
    return ResultadoBusquedaArticulo(
        articulo_id=row["articulo_id"],
        norma_id=row["norma_id"],
        tipo_norma=row["tipo_norma"],
        numero_norma=row["numero_norma"],
        anio_norma=row["anio_norma"],
        nombre_norma=row["nombre_norma"],
        numero_articulo=row["numero_articulo"],
        titulo=row["titulo"],
        texto=row["texto"],
        rank=float(row["rank"]),
    )


def buscar_articulos(
    db: Session,
    terminos: str,
    *,
    tipo_norma: str | None = None,
    numero_norma: int | None = None,
    anio_norma: int | None = None,
    limit: int = 20,
    min_rank: float = 0.0,
) -> list[ResultadoBusquedaArticulo]:
    """Busca artículos usando full-text PostgreSQL con diccionario español."""
    consulta = terminos.strip()
    if not consulta:
        return []

    if limit <= 0:
        raise ValueError("limit debe ser mayor a 0")

    rows = (
        db.execute(
            _SQL_BUSQUEDA,
            {
                "terminos": consulta,
                "tipo_norma": tipo_norma,
                "numero_norma": numero_norma,
                "anio_norma": anio_norma,
                "limit": limit,
                "min_rank": min_rank,
            },
        )
        .mappings()
        .all()
    )
    return [_mapear_resultado(row) for row in rows]


def buscar_articulos_en_norma(
    db: Session,
    terminos: str,
    *,
    tipo_norma: str,
    numero_norma: int,
    anio_norma: int | None = None,
    limit: int = 20,
    min_rank: float = 0.0,
) -> list[ResultadoBusquedaArticulo]:
    """Atajo para búsqueda full-text dentro de una norma concreta."""
    return buscar_articulos(
        db,
        terminos,
        tipo_norma=tipo_norma,
        numero_norma=numero_norma,
        anio_norma=anio_norma,
        limit=limit,
        min_rank=min_rank,
    )
