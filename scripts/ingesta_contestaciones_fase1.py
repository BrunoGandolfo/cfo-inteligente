#!/usr/bin/env python3
"""Ingesta Fase 1 de contestaciones URCDP del estudio.

Privacidad: la salida del script no imprime texto crudo de expedientes ni datos
personales. Solo emite conteos técnicos y metadata no sensible.
"""

from __future__ import annotations

import os
import re
import logging
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import pdfplumber
import psycopg2


logging.getLogger("pdfminer").setLevel(logging.ERROR)

ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "expedientes_estudio"

DEFAULT_DATABASE_URL = "postgresql://cfo_user:cfo_pass@localhost:5433/cfo_inteligente"
DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)

EXP_RE = re.compile(
    r"Expediente(?:\.\d+)?-(?P<anio>\d{4})-(?P<organismo>\d+)-(?P<sede>\d+)-(?P<numero>\d{7})"
)

CONTESTACION_PATTERNS = [
    r"\bcontesta\b",
    r"\bdescargo\b",
    r"\bdescargos\b",
    r"evacua\s+vista",
    r"evacuo\s+la\s+vista",
    r"formula\s+descargos",
]

END_PATTERNS = [
    r"informe\s+juridico",
    r"informe\s+n[ro°º\. ]",
    r"\bresuelve\b",
    r"\bconsiderando\b",
]

INFORME_RE = re.compile(r"informe\s+juridico", re.IGNORECASE)
ARTICLE_ANY_RE = re.compile(
    r"\bart(?:iculo|iculos|\.?)\s*(?:n[roº°\.]*\s*)?([0-9]{1,3}(?:\s*(?:,|y|e)\s*[0-9]{1,3})*)",
    re.IGNORECASE,
)
LAW_REFS = [
    ("Ley 18.331", re.compile(r"\bley\s+(?:n[º°]?\s*)?18[\.\s]?331\b", re.IGNORECASE)),
    ("Decreto 414/009", re.compile(r"\bdecreto\s+(?:n[º°]?\s*)?414\s*/?\s*009\b|\bdecreto\s+414\b", re.IGNORECASE)),
]
PRECEDENT_RE = re.compile(
    r"\b(?P<tipo>resolucion|dictamen)\s+(?:n[º°]?\s*)?(?P<num>\d{1,4}\s*/\s*\d{2,4})\b",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class PdfText:
    path: Path
    anio: int
    sede: int
    numero: int
    chars: int
    text: str


@dataclass(frozen=True)
class SplitText:
    denuncia: str
    contestacion: str
    informe: str | None
    post_contestacion: str


@dataclass(frozen=True)
class IngestRow:
    source: PdfText
    split: SplitText
    articulos: list[str]
    precedentes: list[str]
    resultado: str | None


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text or "")
    without_accents = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return without_accents.lower()


def parse_exp_filename(path: Path) -> tuple[int, int, int] | None:
    match = EXP_RE.search(path.name)
    if not match:
        return None
    return int(match.group("anio")), int(match.group("sede")), int(match.group("numero"))


def extract_text(path: Path) -> str:
    parts: list[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            if text:
                parts.append(text)
    return "\n".join(parts).replace("\x00", "")


def has_contestacion(text: str) -> bool:
    normalized = normalize(text)
    return any(re.search(pattern, normalized) for pattern in CONTESTACION_PATTERNS)


def choose_sources() -> list[PdfText]:
    grouped: dict[tuple[int, int, int], list[PdfText]] = defaultdict(list)
    for path in sorted(PDF_DIR.glob("*.pdf"), key=lambda p: p.name.lower()):
        parsed = parse_exp_filename(path)
        if not parsed:
            continue
        anio, sede, numero = parsed
        text = extract_text(path)
        if not has_contestacion(text):
            continue
        grouped[(anio, sede, numero)].append(PdfText(path, anio, sede, numero, len(text), text))

    chosen: list[PdfText] = []
    for key in sorted(grouped):
        chosen.append(max(grouped[key], key=lambda item: item.chars))
    return chosen


def first_match_position(normalized: str, patterns: Iterable[str], start_at: int = 0) -> int | None:
    positions = [
        match.start()
        for pattern in patterns
        for match in re.finditer(pattern, normalized[start_at:], flags=re.IGNORECASE)
    ]
    if not positions:
        return None
    return start_at + min(positions)


def split_sections(text: str) -> SplitText:
    normalized = normalize(text)
    contestacion_start = first_match_position(normalized, CONTESTACION_PATTERNS)
    if contestacion_start is None:
        return SplitText(text.strip(), "", None, "")

    search_from = min(contestacion_start + 500, len(normalized))
    contestacion_end = first_match_position(normalized, END_PATTERNS, search_from) or len(text)
    if contestacion_end <= contestacion_start:
        contestacion_end = len(text)

    informe_start = first_match_position(normalized, [INFORME_RE.pattern], search_from)

    denuncia = text[:contestacion_start].strip()
    contestacion = text[contestacion_start:contestacion_end].strip()
    informe = text[informe_start:].strip() if informe_start is not None else None
    post_contestacion = text[contestacion_end:].strip()
    return SplitText(denuncia, contestacion, informe, post_contestacion)


def unique_ordered(values: Iterable[str]) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for value in values:
        normalized_value = re.sub(r"\s+", " ", value).strip()
        if normalized_value and normalized_value not in seen:
            seen.add(normalized_value)
            result.append(normalized_value)
    return result


def extract_articles(contestacion: str) -> list[str]:
    normalized = normalize(contestacion)
    refs: list[str] = []
    article_nums: set[int] = set()
    for match in ARTICLE_ANY_RE.finditer(normalized):
        for num in re.findall(r"\d{1,3}", match.group(1)):
            article_nums.add(int(num))
    refs.extend(f"art. {num}" for num in sorted(article_nums))
    for label, pattern in LAW_REFS:
        if pattern.search(normalized):
            refs.append(label)
    return unique_ordered(refs)


def extract_precedents(text: str) -> list[str]:
    normalized = normalize(text)
    refs = [
        f"{match.group('tipo').capitalize()} {re.sub(r'\\s+', '', match.group('num'))}"
        for match in PRECEDENT_RE.finditer(normalized)
    ]
    return unique_ordered(refs)


def detect_resultado(split: SplitText) -> str | None:
    search_text = normalize(" ".join(part for part in [split.informe, split.post_contestacion] if part))
    if not search_text:
        return None

    if re.search(r"sancionar\s+a.*multa|multa", search_text):
        return "sancion_multa"
    if re.search(r"apercibimiento", search_text):
        return "sancion_apercibimiento"
    if re.search(r"\bobservar\s+a\b|con\s+observacion|observacion", search_text):
        return "observacion"
    if re.search(r"no\s+surge\s+acreditada\s+vulneracion|no\s+ha\s+existido.*conducta\s+violatoria|absol", search_text):
        return "absolucion"
    if re.search(r"proceder\s+al\s+archivo|procede\s+el\s+archivo|archivar|archivense|archive?se", search_text):
        return "archivo"
    return None


def build_rows(sources: list[PdfText]) -> list[IngestRow]:
    rows: list[IngestRow] = []
    for source in sources:
        split = split_sections(source.text)
        rows.append(
            IngestRow(
                source=source,
                split=split,
                articulos=extract_articles(split.contestacion),
                precedentes=extract_precedents(split.contestacion),
                resultado=detect_resultado(split),
            )
        )
    return rows


def upsert_rows(rows: list[IngestRow]) -> None:
    sql = """
        INSERT INTO contestaciones_estudio (
            expediente_anio,
            expediente_sede,
            expediente_numero,
            pdf_path,
            denuncia_texto,
            contestacion_texto,
            informe_juridico_texto,
            resultado_obtenido,
            tipo_caso,
            articulos_invocados,
            precedentes_citados,
            cliente_defendido,
            abogado_firmante,
            fecha_contestacion
        )
        VALUES (
            %s, %s, %s, %s, %s, %s, %s, %s,
            NULL, %s, %s, NULL, NULL, NULL
        )
        ON CONFLICT (expediente_anio, expediente_sede, expediente_numero)
        DO UPDATE SET
            pdf_path = EXCLUDED.pdf_path,
            denuncia_texto = EXCLUDED.denuncia_texto,
            contestacion_texto = EXCLUDED.contestacion_texto,
            informe_juridico_texto = EXCLUDED.informe_juridico_texto,
            resultado_obtenido = EXCLUDED.resultado_obtenido,
            articulos_invocados = EXCLUDED.articulos_invocados,
            precedentes_citados = EXCLUDED.precedentes_citados,
            updated_at = now()
    """
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            for row in rows:
                cur.execute(
                    sql,
                    (
                        row.source.anio,
                        row.source.sede,
                        row.source.numero,
                        str(row.source.path.relative_to(ROOT)),
                        row.split.denuncia or None,
                        row.split.contestacion or None,
                        row.split.informe or None,
                        row.resultado,
                        row.articulos,
                        row.precedentes,
                    ),
                )


def fetch_counts() -> tuple[int, int]:
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM contestaciones_estudio")
            total = int(cur.fetchone()[0])
            cur.execute(
                """
                SELECT count(*)
                FROM contestaciones_estudio
                WHERE contestacion_texto IS NULL OR btrim(contestacion_texto) = ''
                """
            )
            empty = int(cur.fetchone()[0])
    return total, empty


def print_qa(rows: list[IngestRow], total: int, empty: int) -> None:
    print("| anio-numero | chars_denuncia | chars_contestacion | chars_informe | n_articulos | resultado_detectado | n_precedentes |")
    print("|---|---:|---:|---:|---:|---|---:|")
    for row in rows:
        expediente = f"{row.source.anio}-{row.source.numero:07d}"
        chars_informe = len(row.split.informe or "")
        resultado = row.resultado or "NULL"
        print(
            f"| {expediente} | {len(row.split.denuncia)} | {len(row.split.contestacion)} | "
            f"{chars_informe} | {len(row.articulos)} | {resultado} | {len(row.precedentes)} |"
        )
    print("")
    print(f"Total filas en contestaciones_estudio: {total}")
    print(f"Filas con contestacion_texto vacío o NULL: {empty}")


def main() -> None:
    sources = choose_sources()
    if len(sources) != 12:
        raise SystemExit(f"Se esperaban 12 expedientes con contestación; se detectaron {len(sources)}.")

    rows = build_rows(sources)
    upsert_rows(rows)
    total, empty = fetch_counts()
    print_qa(rows, total, empty)


if __name__ == "__main__":
    main()
