#!/usr/bin/env python3
"""Ingesta piloto de artículos normativos a fragmentos_juridicos."""
from __future__ import annotations

import argparse
import hashlib
import logging
import re
import sys
from pathlib import Path
from uuid import UUID, uuid4

from sqlalchemy import bindparam, text
from sqlalchemy.dialects.postgresql import JSONB

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.database import SessionLocal  # noqa: E402
from app.services.embedding_service import generar_embedding, vector_literal  # noqa: E402


LOG_FORMAT = "%(asctime)s %(levelname)s %(message)s"
DEFAULT_TIPO_NORMA = "LEY"
DEFAULT_NUMERO = 9155
DEFAULT_ANIO = 1933
FUENTE = "NORMATIVA"

SQL_NORMA = text(
    """
    SELECT id::text AS id, tipo_norma, numero, anio, nombre
    FROM normas
    WHERE deleted_at IS NULL
      AND tipo_norma = :tipo_norma
      AND numero = :numero
      AND anio = :anio
    LIMIT 1
    """
)

SQL_ARTICULOS = text(
    """
    SELECT
        na.id::text AS id,
        na.norma_id::text AS norma_id,
        na.numero_articulo,
        na.titulo,
        na.texto,
        n.tipo_norma,
        n.numero,
        n.anio,
        n.nombre
    FROM normas_articulos na
    JOIN normas n ON n.id = na.norma_id
    WHERE n.deleted_at IS NULL
      AND na.norma_id = :norma_id
      AND na.texto IS NOT NULL
      AND length(trim(na.texto)) > 0
    """
)

SQL_EXISTENTE = text(
    """
    SELECT id::text AS id, embedding IS NOT NULL AS tiene_embedding
    FROM fragmentos_juridicos
    WHERE hash_fragmento = :hash_fragmento
    LIMIT 1
    """
)

SQL_INSERT = text(
    """
    INSERT INTO fragmentos_juridicos (
        id,
        fuente,
        documento_origen_id,
        orden,
        texto,
        texto_contextualizado,
        metadata_cita,
        hash_fragmento
    )
    VALUES (
        :id,
        CAST(:fuente AS fragmento_juridico_fuente),
        :documento_origen_id,
        :orden,
        :texto,
        :texto_contextualizado,
        :metadata_cita,
        :hash_fragmento
    )
    RETURNING id::text AS id
    """
).bindparams(bindparam("metadata_cita", type_=JSONB))

SQL_UPDATE_EMBEDDING = text(
    """
    UPDATE fragmentos_juridicos
    SET embedding = CAST(:embedding AS vector),
        updated_at = now(),
        deleted_at = NULL
    WHERE id = :id
    """
)

SQL_COUNTS = text(
    """
    SELECT
        count(*) AS total,
        count(*) FILTER (WHERE embedding IS NOT NULL) AS con_embedding
    FROM fragmentos_juridicos
    WHERE fuente = CAST(:fuente AS fragmento_juridico_fuente)
      AND documento_origen_id = :documento_origen_id
      AND deleted_at IS NULL
    """
)


def natural_key(numero_articulo: str | None) -> tuple[int, int, str]:
    valor = (numero_articulo or "").strip()
    match = re.search(r"\d+", valor)
    if not match:
        return (1, 0, valor)
    return (0, int(match.group()), valor)


def hash_fragmento(*, articulo_id: str, norma_id: str, texto_articulo: str) -> str:
    base = f"{FUENTE}|{norma_id}|{articulo_id}|{texto_articulo.strip()}"
    return hashlib.sha256(base.encode("utf-8")).hexdigest()


def texto_contextualizado(row) -> str:
    titulo = f" - {row.titulo}" if row.titulo else ""
    return (
        f"{row.tipo_norma} {row.numero}/{row.anio} - {row.nombre or 'Norma sin nombre'}\n"
        f"Artículo {row.numero_articulo}{titulo}\n\n"
        f"{row.texto}"
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Ingesta piloto de normas_articulos a fragmentos_juridicos con embeddings."
    )
    parser.add_argument("--tipo-norma", default=DEFAULT_TIPO_NORMA)
    parser.add_argument("--numero", type=int, default=DEFAULT_NUMERO)
    parser.add_argument("--anio", type=int, default=DEFAULT_ANIO)
    parser.add_argument("--norma-id", type=UUID, default=None)
    parser.add_argument("--limit", type=int, default=None)
    return parser.parse_args()


def obtener_norma(db, args: argparse.Namespace):
    if args.norma_id:
        row = db.execute(
            text(
                """
                SELECT id::text AS id, tipo_norma, numero, anio, nombre
                FROM normas
                WHERE deleted_at IS NULL AND id = :norma_id
                LIMIT 1
                """
            ),
            {"norma_id": str(args.norma_id)},
        ).mappings().first()
    else:
        row = db.execute(
            SQL_NORMA,
            {
                "tipo_norma": args.tipo_norma,
                "numero": args.numero,
                "anio": args.anio,
            },
        ).mappings().first()
    if row is None:
        raise SystemExit("No se encontró la norma seleccionada con texto cargado.")
    return row


def main() -> None:
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    args = parse_args()
    db = SessionLocal()
    insertados = 0
    existentes = 0
    embeddings_generados = 0
    embeddings_existentes = 0

    try:
        norma = obtener_norma(db, args)
        articulos = (
            db.execute(SQL_ARTICULOS, {"norma_id": norma.id})
            .mappings()
            .all()
        )
        articulos = sorted(articulos, key=lambda row: natural_key(row.numero_articulo))
        if args.limit is not None:
            articulos = articulos[: args.limit]

        logging.info(
            "Norma seleccionada: %s %s/%s - %s (%s artículos)",
            norma.tipo_norma,
            norma.numero,
            norma.anio,
            norma.nombre,
            len(articulos),
        )

        for orden, articulo in enumerate(articulos):
            texto_articulo = articulo.texto.strip()
            metadata = {
                "tipo_norma": articulo.tipo_norma,
                "numero": articulo.numero,
                "anio": articulo.anio,
                "nombre": articulo.nombre,
                "numero_articulo": articulo.numero_articulo,
                "titulo": articulo.titulo,
            }
            digest = hash_fragmento(
                articulo_id=articulo.id,
                norma_id=articulo.norma_id,
                texto_articulo=texto_articulo,
            )

            existente = db.execute(
                SQL_EXISTENTE,
                {"hash_fragmento": digest},
            ).mappings().first()
            if existente:
                fragmento_id = existente.id
                existentes += 1
                tiene_embedding = bool(existente.tiene_embedding)
            else:
                fragmento_id = db.execute(
                    SQL_INSERT,
                    {
                        "id": str(uuid4()),
                        "fuente": FUENTE,
                        "documento_origen_id": articulo.norma_id,
                        "orden": orden,
                        "texto": texto_articulo,
                        "texto_contextualizado": texto_contextualizado(articulo),
                        "metadata_cita": metadata,
                        "hash_fragmento": digest,
                    },
                ).scalar_one()
                db.commit()
                insertados += 1
                tiene_embedding = False

            if tiene_embedding:
                embeddings_existentes += 1
                continue

            embedding = generar_embedding(texto_contextualizado(articulo))
            db.execute(
                SQL_UPDATE_EMBEDDING,
                {"id": fragmento_id, "embedding": vector_literal(embedding)},
            )
            db.commit()
            embeddings_generados += 1

            if embeddings_generados % 25 == 0:
                logging.info("Embeddings generados: %s/%s", embeddings_generados, len(articulos))

        counts = db.execute(
            SQL_COUNTS,
            {"fuente": FUENTE, "documento_origen_id": norma.id},
        ).mappings().one()
        logging.info(
            "Resultado: insertados=%s existentes=%s embeddings_generados=%s embeddings_existentes=%s total=%s con_embedding=%s",
            insertados,
            existentes,
            embeddings_generados,
            embeddings_existentes,
            counts.total,
            counts.con_embedding,
        )
    finally:
        db.close()


if __name__ == "__main__":
    main()
