#!/usr/bin/env python3
"""Clasifica resultados de expedientes por bloque dispositivo.

El reporte generado no incluye texto crudo extraído ni datos personales:
solo nombres de archivo, identificadores de expediente, clasificaciones y conteos.
"""

from __future__ import annotations

import re
import sys
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
import logging
from pathlib import Path

import pdfplumber


logging.getLogger("pdfminer").setLevel(logging.ERROR)

ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "expedientes_estudio"
OUT = ROOT / "docs" / "investigacion_defensa" / "09_clasificacion_resultados.md"

FULL_EXP_RE = re.compile(r"(?P<anio>(?:19|20)\d{2})[-.\s_]+(?P<ss>\d+)[-.\s_]+(?P<nn>\d+)[-.\s_]+(?P<num>\d{4,7})")
SHORT_EXP_RE = re.compile(r"(?<!\d)(?P<ss>2)[-.\s_]+(?P<nn>10)[-.\s_]+(?P<num>\d{4,7})(?!\d)")

RESOLUTION_MARKER_RE = re.compile(r"\b(?:se\s+resuelve|resuelve)\b")
REPORT_MARKER_RE = re.compile(r"\b(?:conclusion|se\s+recomienda|se\s+aconseja)\b")

RESULT_PATTERNS: list[tuple[str, list[re.Pattern[str]]]] = [
    (
        "archivo",
        [
            re.compile(r"\barchivese\b"),
            re.compile(r"\bdisponer\s+el\s+archivo\b"),
            re.compile(r"\barchivar\s+las\s+actuaciones\b"),
            re.compile(r"\bse\s+archiva\b"),
        ],
    ),
    (
        "absolucion",
        [
            re.compile(r"\babsolver\b"),
            re.compile(r"\babsuelvase\b"),
            re.compile(r"\bse\s+absuelve\b"),
        ],
    ),
    (
        "desestimacion",
        [
            re.compile(r"\bdesestimar\b"),
            re.compile(r"\bno\s+ha\s+lugar\b"),
            re.compile(r"\brechazar\s+la\s+denuncia\b"),
        ],
    ),
    (
        "sancion_apercibimiento",
        [
            re.compile(r"\bapercibimiento\b"),
            re.compile(r"\bapercibase\b"),
        ],
    ),
    (
        "sancion_multa",
        [
            re.compile(r"\bmulta\b"),
            re.compile(r"\bimponer\b.{0,250}\bmulta\b", flags=re.DOTALL),
        ],
    ),
    (
        "observacion",
        [
            re.compile(r"\bobservar\b"),
            re.compile(r"\bobservese\b"),
            re.compile(r"\bformular\s+observacion\b"),
        ],
    ),
]

FAVORABLES = {"archivo", "absolucion", "desestimacion"}
RESULT_PRIORITY = {
    "sancion_multa": 0,
    "sancion_apercibimiento": 1,
    "observacion": 2,
    "archivo": 3,
    "absolucion": 4,
    "desestimacion": 5,
    "otro": 6,
    "sin_dispositivo": 7,
}


@dataclass(frozen=True)
class FileResult:
    nombre: str
    expediente_id: str
    dispositivo_tipo: str
    dispositivo_encontrado: bool
    resultado: str


@dataclass(frozen=True)
class ConsolidatedResult:
    expediente_id: str
    n_variantes: int
    resultado_consolidado: str
    favorable: bool


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text or "")
    without_accents = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return without_accents.lower()


def compact_id(match: re.Match[str], include_year: bool) -> str:
    ss = match.group("ss")
    nn = match.group("nn")
    num = match.group("num").zfill(7)
    if include_year:
        return f"{match.group('anio')}-{ss}-{nn}-{num}"
    return f"{ss}-{nn}-{num}"


def find_expediente_id(path: Path, text: str) -> str:
    name_match = FULL_EXP_RE.search(normalize(path.stem))
    if name_match:
        return compact_id(name_match, include_year=True)

    normalized_text = normalize(text)
    text_match = FULL_EXP_RE.search(normalized_text)
    if text_match:
        return compact_id(text_match, include_year=True)

    short_match = SHORT_EXP_RE.search(normalized_text)
    if short_match:
        return compact_id(short_match, include_year=False)

    return "sin_id"


def extract_text(path: Path) -> str:
    parts: list[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            if text:
                parts.append(text)
    return "\n".join(parts)


def last_marker(text: str) -> tuple[int, str] | None:
    resolution_matches = list(RESOLUTION_MARKER_RE.finditer(text))
    if resolution_matches:
        return resolution_matches[-1].end(), "resolucion"

    report_matches = list(REPORT_MARKER_RE.finditer(text))
    if report_matches:
        return report_matches[-1].end(), "informe"

    return None


def dispositivo(text: str) -> tuple[str | None, str]:
    normalized = normalize(text)
    marker = last_marker(normalized)
    if marker is None:
        return None, "sin_dispositivo"
    marker_end, marker_type = marker
    return normalized[marker_end:], marker_type


def classify_block(block: str | None) -> str:
    if block is None:
        return "sin_dispositivo"

    for result, patterns in RESULT_PATTERNS:
        if any(pattern.search(block) for pattern in patterns):
            return result

    return "otro"


def md_escape(value: object) -> str:
    return str(value).replace("|", "/").replace("\n", " ").strip()


def yes_no(value: bool) -> str:
    return "sí" if value else "no"


def table(headers: list[str], rows: list[list[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "|" + "|".join(["---"] * len(headers)) + "|",
    ]
    for row in rows:
        lines.append("| " + " | ".join(md_escape(cell) for cell in row) + " |")
    return "\n".join(lines)


def classify_files() -> list[FileResult]:
    results: list[FileResult] = []
    for path in sorted(PDF_DIR.glob("*.pdf"), key=lambda item: item.name.lower()):
        text = extract_text(path)
        block, marker_type = dispositivo(text)
        result = classify_block(block)
        results.append(
            FileResult(
                nombre=path.name,
                expediente_id=find_expediente_id(path, text),
                dispositivo_tipo=marker_type,
                dispositivo_encontrado=block is not None,
                resultado=result,
            )
        )
    return results


def consolidate(results: list[FileResult]) -> list[ConsolidatedResult]:
    grouped: dict[str, list[FileResult]] = defaultdict(list)
    for result in results:
        grouped[result.expediente_id].append(result)

    consolidated: list[ConsolidatedResult] = []
    for expediente_id, variants in sorted(grouped.items(), key=lambda item: item[0]):
        resolution_variants = [variant for variant in variants if variant.dispositivo_tipo == "resolucion"]
        report_variants = [variant for variant in variants if variant.dispositivo_tipo == "informe"]
        selected_variants = resolution_variants or report_variants or variants
        counts = Counter(variant.resultado for variant in selected_variants)
        best = sorted(counts, key=lambda result: (RESULT_PRIORITY.get(result, 99), result))[0]
        consolidated.append(
            ConsolidatedResult(
                expediente_id=expediente_id,
                n_variantes=len(variants),
                resultado_consolidado=best,
                favorable=best in FAVORABLES,
            )
        )
    return consolidated


def build_report(results: list[FileResult], consolidated: list[ConsolidatedResult]) -> str:
    file_rows = [
        [
            result.nombre,
            result.expediente_id,
            yes_no(result.dispositivo_encontrado),
            result.resultado,
        ]
        for result in sorted(results, key=lambda item: item.nombre.lower())
    ]
    consolidated_rows = [
        [
            result.expediente_id,
            result.n_variantes,
            result.resultado_consolidado,
            yes_no(result.favorable),
        ]
        for result in consolidated
    ]

    by_result = Counter(result.resultado_consolidado for result in consolidated)
    summary_rows: list[list[object]] = [
        ["archivos físicos", len(results)],
        ["expedientes únicos", len(consolidated)],
        ["expedientes favorables", sum(1 for result in consolidated if result.favorable)],
        ["favorables archivo", by_result["archivo"]],
        ["favorables absolucion", by_result["absolucion"]],
        ["favorables desestimacion", by_result["desestimacion"]],
        ["expedientes sin_dispositivo", by_result["sin_dispositivo"]],
        ["archivos sin_dispositivo", sum(1 for result in results if result.resultado == "sin_dispositivo")],
        ["expedientes sin_id", sum(1 for result in consolidated if result.expediente_id == "sin_id")],
        ["archivos sin_id", sum(1 for result in results if result.expediente_id == "sin_id")],
    ]
    for result_name in sorted(by_result):
        summary_rows.append([f"resultado {result_name}", by_result[result_name]])

    return "\n".join(
        [
            "# Clasificación de resultados por parte dispositiva",
            "",
            "Alcance: PDFs ubicados en `expedientes_estudio/`.",
            "",
            "Privacidad: este reporte no incluye texto crudo extraído ni datos personales; solo nombres de archivo, identificadores de expediente, clasificaciones y conteos.",
            "",
            "Criterio: cada PDF se clasifica únicamente por el bloque posterior a la última aparición de `resuelve`/`se resuelve`; si no existe, por la última aparición de `conclusion`/`se recomienda`/`se aconseja`.",
            "",
            "Consolidación: para expedientes con varias variantes, se prioriza el resultado detectado en resoluciones sobre informes; si quedan varios resultados del mismo nivel, se toma el más gravoso en el orden `sancion_multa`, `sancion_apercibimiento`, `observacion`, `archivo`, `absolucion`, `desestimacion`, `otro`, `sin_dispositivo`.",
            "",
            "## Tabla A — Por archivo",
            "",
            table(["nombre", "expediente_id", "dispositivo_encontrado", "resultado"], file_rows),
            "",
            "## Tabla B — Por expediente único",
            "",
            table(["expediente_id", "n_variantes", "resultado_consolidado", "favorable"], consolidated_rows),
            "",
            "## Resumen",
            "",
            table(["métrica", "valor"], summary_rows),
            "",
        ]
    )


def main() -> int:
    if not PDF_DIR.exists():
        print(f"No existe {PDF_DIR}", file=sys.stderr)
        return 1

    results = classify_files()
    consolidated = consolidate(results)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build_report(results, consolidated), encoding="utf-8")
    print(f"Reporte generado: {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
