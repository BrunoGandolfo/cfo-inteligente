#!/usr/bin/env python3
"""Contextualiza fragmentos normativos y regenera embeddings sobre ese contexto."""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path
from typing import Any

from sqlalchemy import text

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.core.database import SessionLocal  # noqa: E402
from app.services.embedding_service import generar_embedding, vector_literal  # noqa: E402


LOG_FORMAT = "%(asctime)s %(levelname)s %(message)s"
FUENTE = "NORMATIVA"

SQL_FRAGMENTOS = text(
    """
    SELECT
        id::text AS id,
        orden,
        texto,
        texto_contextualizado,
        metadata_cita
    FROM fragmentos_juridicos
    WHERE deleted_at IS NULL
      AND fuente = CAST(:fuente AS fragmento_juridico_fuente)
    ORDER BY documento_origen_id, orden
    """
)

SQL_UPDATE = text(
    """
    UPDATE fragmentos_juridicos
    SET texto_contextualizado = :texto_contextualizado,
        embedding = CAST(:embedding AS vector),
        updated_at = now()
    WHERE id = :id
      AND deleted_at IS NULL
      AND fuente = CAST(:fuente AS fragmento_juridico_fuente)
    """
)

SQL_COUNT = text(
    """
    SELECT
        count(*) AS total,
        count(*) FILTER (WHERE texto_contextualizado IS NOT NULL) AS con_contexto,
        count(*) FILTER (WHERE embedding IS NOT NULL) AS con_embedding
    FROM fragmentos_juridicos
    WHERE deleted_at IS NULL
      AND fuente = CAST(:fuente AS fragmento_juridico_fuente)
    """
)


def armar_texto_contextualizado(texto: str, metadata: dict[str, Any]) -> str:
    nombre = (metadata.get("nombre") or "Norma sin nombre").strip()
    tipo_norma = (metadata.get("tipo_norma") or "Norma").strip()
    numero = metadata.get("numero")
    anio = metadata.get("anio")
    numero_articulo = (metadata.get("numero_articulo") or "").strip()
    titulo = (metadata.get("titulo") or "Sin titulo").strip()

    identificador = tipo_norma
    if numero and anio:
        identificador = f"{tipo_norma} {numero}/{anio}"
    elif numero:
        identificador = f"{tipo_norma} {numero}"

    encabezado = f"[{nombre} ({identificador})], Art\u00edculo {numero_articulo} \u2014 {titulo}"
    return f"{encabezado}: {texto.strip()}"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Puebla texto_contextualizado y re-embebe fragmentos_juridicos NORMATIVA."
    )
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--force", action="store_true", help="Re-embebe aunque el contexto ya coincida.")
    return parser.parse_args()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format=LOG_FORMAT)
    args = parse_args()
    db = SessionLocal()
    procesados = 0
    actualizados = 0
    reembebidos = 0
    sin_cambios = 0

    try:
        filas = db.execute(SQL_FRAGMENTOS, {"fuente": FUENTE}).mappings().all()
        if args.limit is not None:
            filas = filas[: args.limit]

        logging.info("Fragmentos NORMATIVA seleccionados: %s", len(filas))

        for fila in filas:
            procesados += 1
            metadata = dict(fila.metadata_cita or {})
            nuevo_contexto = armar_texto_contextualizado(fila.texto, metadata)
            debe_reembeber = args.force or fila.texto_contextualizado != nuevo_contexto

            if not debe_reembeber:
                sin_cambios += 1
                continue

            embedding = generar_embedding(nuevo_contexto)
            db.execute(
                SQL_UPDATE,
                {
                    "id": fila.id,
                    "fuente": FUENTE,
                    "texto_contextualizado": nuevo_contexto,
                    "embedding": vector_literal(embedding),
                },
            )
            db.commit()
            actualizados += 1
            reembebidos += 1

            if reembebidos % 25 == 0:
                logging.info("Re-embebidos %s/%s fragmentos", reembebidos, len(filas))

        counts = db.execute(SQL_COUNT, {"fuente": FUENTE}).mappings().one()
        logging.info(
            "Finalizado: procesados=%s actualizados=%s reembebidos=%s sin_cambios=%s",
            procesados,
            actualizados,
            reembebidos,
            sin_cambios,
        )
        logging.info(
            "Estado NORMATIVA: total=%s con_contexto=%s con_embedding=%s",
            counts.total,
            counts.con_contexto,
            counts.con_embedding,
        )
    finally:
        db.close()


if __name__ == "__main__":
    main()
