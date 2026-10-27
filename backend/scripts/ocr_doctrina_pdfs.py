#!/usr/bin/env python3
"""Genera copias OCR de PDFs de doctrina sin modificar los originales."""

from __future__ import annotations

import argparse
import logging
import shutil
import subprocess
import time
from pathlib import Path


DEFAULT_INPUT_DIR = Path(__file__).resolve().parents[2] / "corpus_doctrina"
DEFAULT_OUTPUT_DIR = Path(__file__).resolve().parents[2] / "corpus_doctrina_ocr"
OCR_TIMEOUT_SECONDS = 60 * 60


def setup_logging() -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    return logging.getLogger("ocr_doctrina_pdfs")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Crea PDFs OCR en corpus_doctrina_ocr manteniendo el arbol original."
    )
    parser.add_argument(
        "--input-dir",
        type=Path,
        default=DEFAULT_INPUT_DIR,
        help=f"Directorio origen de PDFs (default: {DEFAULT_INPUT_DIR}).",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help=f"Directorio destino de PDFs OCR (default: {DEFAULT_OUTPUT_DIR}).",
    )
    parser.add_argument(
        "--pdf",
        type=str,
        default=None,
        help="Ruta relativa a input-dir de un unico PDF a procesar.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=1,
        help="Cantidad maxima de PDFs nuevos a OCRizar (default: 1).",
    )
    return parser.parse_args()


def verificar_dependencias() -> None:
    faltantes: list[str] = []
    if shutil.which("ocrmypdf") is None:
        faltantes.append("ocrmypdf")
    if shutil.which("tesseract") is None:
        faltantes.append("tesseract")

    if faltantes:
        raise RuntimeError(
            "Faltan dependencias del sistema: "
            + ", ".join(faltantes)
            + ". Instalar con: sudo apt-get update && "
            + "sudo apt-get install -y ocrmypdf tesseract-ocr-spa"
        )

    result = subprocess.run(
        ["tesseract", "--list-langs"],
        check=True,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    langs = {line.strip() for line in result.stdout.splitlines()}
    if "spa" not in langs:
        raise RuntimeError(
            "Tesseract no tiene idioma 'spa'. Instalar con: "
            "sudo apt-get update && sudo apt-get install -y tesseract-ocr-spa"
        )


def listar_pdfs(input_dir: Path, pdf_relativo: str | None) -> list[Path]:
    if pdf_relativo:
        pdf_path = (input_dir / pdf_relativo).resolve()
        if not pdf_path.is_relative_to(input_dir):
            raise ValueError(f"--pdf debe estar dentro de input-dir: {pdf_relativo}")
        if not pdf_path.is_file():
            raise FileNotFoundError(f"No existe el PDF: {pdf_relativo}")
        return [pdf_path]
    return sorted(p for p in input_dir.rglob("*.pdf") if p.is_file())


def ocr_pdf(input_dir: Path, output_dir: Path, pdf_path: Path, logger: logging.Logger) -> bool:
    relative_path = pdf_path.relative_to(input_dir)
    output_path = output_dir / relative_path

    if output_path.exists():
        logger.info("SKIP existente: %s", output_path)
        return False

    output_path.parent.mkdir(parents=True, exist_ok=True)
    start = time.perf_counter()
    logger.info("OCR inicio: %s -> %s", relative_path.as_posix(), output_path)

    try:
        subprocess.run(
            [
                "ocrmypdf",
                "-l",
                "spa",
                "--skip-text",
                "--optimize",
                "0",
                str(pdf_path),
                str(output_path),
            ],
            check=True,
            timeout=OCR_TIMEOUT_SECONDS,
        )
    except Exception:
        if output_path.exists():
            output_path.unlink()
        raise

    elapsed = time.perf_counter() - start
    logger.info("OCR OK: %s | %.1fs", relative_path.as_posix(), elapsed)
    return True


def main() -> int:
    args = parse_args()
    logger = setup_logging()
    input_dir = args.input_dir.resolve()
    output_dir = args.output_dir.resolve()

    if args.limit is not None and args.limit < 1:
        logger.error("--limit debe ser >= 1.")
        return 2
    if not input_dir.exists():
        logger.error("No existe input-dir: %s", input_dir)
        return 2

    try:
        verificar_dependencias()
        pdfs = listar_pdfs(input_dir, args.pdf)
    except Exception as exc:
        logger.error("%s", exc)
        return 2

    logger.info("PDFs candidatos: %s | limit=%s", len(pdfs), args.limit)
    procesados = 0
    intentados = 0

    for pdf_path in pdfs:
        if args.limit is not None and intentados >= args.limit:
            break

        output_path = output_dir / pdf_path.relative_to(input_dir)
        if output_path.exists():
            logger.info("SKIP existente: %s", output_path)
            continue

        intentados += 1
        try:
            if ocr_pdf(input_dir, output_dir, pdf_path, logger):
                procesados += 1
        except Exception:
            logger.exception("ERROR OCR: %s", pdf_path)

    logger.info("Intentados nuevos: %s | OCR generados: %s", intentados, procesados)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
