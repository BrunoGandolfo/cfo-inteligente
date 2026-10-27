#!/usr/bin/env python3
"""Fragmenta PDFs OCR de doctrina y pobla doctrina_fragmentos."""

from __future__ import annotations

import argparse
import logging
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader
from sqlalchemy import func

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal
from app.models.doctrina_obra import DoctrinaFragmento, DoctrinaObra


LOGGER_NAME = "fragmentar_doctrina_obras"
DEFAULT_CORPUS_DIR = Path(__file__).resolve().parents[2] / "corpus_doctrina_ocr"
CHUNK_TARGET_CHARS = 3000
CHUNK_OVERLAP_CHARS = 300
MIN_CHUNK_CHARS = 600


@dataclass(frozen=True)
class SegmentoPagina:
    texto: str
    pagina: int


@dataclass(frozen=True)
class FragmentoTexto:
    texto: str
    pagina_inicio: int
    pagina_fin: int


def setup_logging() -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    return logging.getLogger(LOGGER_NAME)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Fragmenta PDFs OCR y crea filas en doctrina_fragmentos."
    )
    parser.add_argument(
        "--corpus-dir",
        type=Path,
        default=DEFAULT_CORPUS_DIR,
        help=f"Directorio raiz de PDFs OCR (default: {DEFAULT_CORPUS_DIR}).",
    )
    parser.add_argument(
        "--pdf",
        type=str,
        default=None,
        help="Ruta relativa a corpus-dir de un unico PDF a fragmentar.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=1,
        help="Cantidad maxima de obras nuevas a fragmentar (default: 1).",
    )
    return parser.parse_args()


def normalizar_texto_pagina(texto: str) -> str:
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


def extraer_paginas(pdf_path: Path) -> list[SegmentoPagina]:
    reader = PdfReader(str(pdf_path))
    paginas: list[SegmentoPagina] = []
    for index, page in enumerate(reader.pages, start=1):
        texto = normalizar_texto_pagina(page.extract_text() or "")
        if texto:
            paginas.append(SegmentoPagina(texto=texto, pagina=index))
    return paginas


def aplanar_paginas(paginas: list[SegmentoPagina]) -> tuple[str, list[int]]:
    partes: list[str] = []
    paginas_por_char: list[int] = []

    for pagina in paginas:
        separador = "\n\n" if partes else ""
        if separador:
            partes.append(separador)
            paginas_por_char.extend([pagina.pagina] * len(separador))
        partes.append(pagina.texto)
        paginas_por_char.extend([pagina.pagina] * len(pagina.texto))

    return "".join(partes), paginas_por_char


def buscar_corte_natural(texto: str, inicio: int, objetivo: int) -> int:
    objetivo = min(objetivo, len(texto))
    if objetivo >= len(texto):
        return len(texto)

    minimo = min(len(texto), max(inicio + MIN_CHUNK_CHARS, objetivo - 900))
    ventana = texto[minimo:objetivo]

    for patron in (r"\n\n+", r"(?<=[.!?])\s+"):
        matches = list(re.finditer(patron, ventana))
        if matches:
            return minimo + matches[-1].end()

    while objetivo < len(texto) and not texto[objetivo].isspace():
        objetivo += 1
    return objetivo


def buscar_inicio_overlap(texto: str, inicio_actual: int, corte: int) -> int:
    siguiente = max(inicio_actual + 1, corte - CHUNK_OVERLAP_CHARS)
    if siguiente >= corte:
        return corte

    ventana = texto[siguiente:corte]
    matches = list(re.finditer(r"\n\n+|(?<=[.!?])\s+", ventana))
    if matches:
        return siguiente + matches[0].end()

    while siguiente < corte and not texto[siguiente].isspace():
        siguiente += 1
    while siguiente < corte and texto[siguiente].isspace():
        siguiente += 1
    return siguiente


def paginas_fragmento(paginas_por_char: list[int], inicio: int, fin: int) -> tuple[int | None, int | None]:
    paginas = paginas_por_char[inicio:fin]
    if not paginas:
        return None, None
    return min(paginas), max(paginas)


def fragmentar_paginas(paginas: list[SegmentoPagina]) -> list[FragmentoTexto]:
    texto, paginas_por_char = aplanar_paginas(paginas)
    if not texto.strip():
        return []

    fragmentos: list[FragmentoTexto] = []
    inicio = 0
    while inicio < len(texto):
        while inicio < len(texto) and texto[inicio].isspace():
            inicio += 1
        if inicio >= len(texto):
            break

        corte = buscar_corte_natural(texto, inicio, inicio + CHUNK_TARGET_CHARS)
        chunk = texto[inicio:corte].strip()
        if chunk:
            pagina_inicio, pagina_fin = paginas_fragmento(paginas_por_char, inicio, corte)
            fragmentos.append(
                FragmentoTexto(
                    texto=chunk,
                    pagina_inicio=pagina_inicio or 1,
                    pagina_fin=pagina_fin or pagina_inicio or 1,
                )
            )

        if corte >= len(texto):
            break
        siguiente = buscar_inicio_overlap(texto, inicio, corte)
        if siguiente <= inicio:
            siguiente = corte
        inicio = siguiente

    return fragmentos


def obtener_obras(db, pdf_relativo: str | None, limit: int | None) -> list[DoctrinaObra]:
    query = (
        db.query(DoctrinaObra)
        .filter(DoctrinaObra.deleted_at.is_(None))
        .filter(DoctrinaObra.pdf_path.isnot(None))
        .order_by(DoctrinaObra.created_at, DoctrinaObra.id)
    )
    if pdf_relativo:
        query = query.filter(DoctrinaObra.pdf_path == pdf_relativo)
    if limit is not None:
        query = query.limit(limit)
    return list(query.all())


def obra_tiene_fragmentos(db, obra_id) -> bool:
    count = (
        db.query(func.count(DoctrinaFragmento.id))
        .filter(DoctrinaFragmento.obra_id == obra_id)
        .filter(DoctrinaFragmento.deleted_at.is_(None))
        .scalar()
    )
    return bool(count)


def insertar_fragmentos(db, obra: DoctrinaObra, fragmentos: list[FragmentoTexto]) -> None:
    for orden, fragmento in enumerate(fragmentos):
        db.add(
            DoctrinaFragmento(
                obra_id=obra.id,
                texto=fragmento.texto,
                pagina_inicio=fragmento.pagina_inicio,
                pagina_fin=fragmento.pagina_fin,
                orden=orden,
                materias=obra.materias,
            )
        )
    db.commit()


def procesar_obra(db, corpus_dir: Path, obra: DoctrinaObra, logger: logging.Logger) -> int | None:
    if obra_tiene_fragmentos(db, obra.id):
        logger.info("SKIP con fragmentos existentes: %s", obra.pdf_path)
        return None

    pdf_path = corpus_dir / str(obra.pdf_path)
    if not pdf_path.is_file():
        logger.warning("PDF OCR no encontrado para obra %s: %s", obra.id, pdf_path)
        return None

    paginas = extraer_paginas(pdf_path)
    fragmentos = fragmentar_paginas(paginas)
    if not fragmentos:
        logger.warning("Sin texto extraible para obra %s: %s", obra.id, obra.pdf_path)
        return None

    insertar_fragmentos(db, obra, fragmentos)
    logger.info(
        "Fragmentos creados: obra_id=%s pdf=%s total=%s paginas=%s-%s",
        obra.id,
        obra.pdf_path,
        len(fragmentos),
        fragmentos[0].pagina_inicio,
        fragmentos[-1].pagina_fin,
    )
    return len(fragmentos)


def main() -> int:
    args = parse_args()
    logger = setup_logging()
    corpus_dir = args.corpus_dir.resolve()

    if args.limit is not None and args.limit < 1:
        logger.error("--limit debe ser >= 1.")
        return 2
    if not corpus_dir.exists():
        logger.error("No existe corpus-dir: %s", corpus_dir)
        return 2

    db = SessionLocal()
    obras_procesadas = 0
    fragmentos_creados = 0
    try:
        obras = obtener_obras(db, args.pdf, args.limit)
        logger.info("Obras candidatas: %s | limit=%s | pdf=%s", len(obras), args.limit, args.pdf)

        for obra in obras:
            try:
                total = procesar_obra(db, corpus_dir, obra, logger)
            except Exception:
                db.rollback()
                logger.exception("ERROR fragmentando obra_id=%s pdf=%s", obra.id, obra.pdf_path)
                continue
            if total is not None:
                obras_procesadas += 1
                fragmentos_creados += total
    finally:
        db.close()

    logger.info(
        "Resumen: obras procesadas=%s | fragmentos creados=%s",
        obras_procesadas,
        fragmentos_creados,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
