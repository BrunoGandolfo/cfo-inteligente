#!/usr/bin/env python3
"""Inventario forense de PDFs de expedientes URCDP del estudio.

El reporte generado no incluye texto crudo del expediente ni datos personales:
solo nombres de archivo, conteos técnicos y tipos documentales detectados.
"""

from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import pdfplumber


ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "expedientes_estudio"
OUT = ROOT / "docs" / "investigacion_defensa" / "06_inventario_expedientes.md"

EXP_RE = re.compile(r"Expediente(?:\.\d+)?-(?P<anio>\d{4})-2-10-(?P<numero>\d{7})")

TYPE_PATTERNS: dict[str, list[str]] = {
    "denuncia": [
        r"\bdenuncia\b",
        r"\bdenunciante\b",
        r"vengo\s+a\s+denunciar",
    ],
    "contestacion": [
        r"\bcontesta\b",
        r"\bdescargo\b",
        r"\bdescargos\b",
        r"evacua\s+vista",
        r"evacuo\s+la\s+vista",
        r"formula\s+descargos",
    ],
    "informe_juridico": [
        r"informe\s+juridico",
        r"informe\s+n\b",
    ],
    "resolucion": [
        r"\bresuelve\b",
        r"\bconsiderando\b",
        r"\bvisto\b",
    ],
}


@dataclass(frozen=True)
class PdfInfo:
    nombre: str
    mb: float
    anio: str
    numero: str
    paginas: int
    chars: int
    escaneado: bool
    tipos: tuple[str, ...]


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFD", text or "")
    without_accents = "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")
    return without_accents.lower()


def md_escape(value: object) -> str:
    return str(value).replace("|", "/").replace("\n", " ").strip()


def yes_no(value: bool) -> str:
    return "sí" if value else "no"


def parse_exp_filename(path: Path) -> tuple[str, str]:
    match = EXP_RE.search(path.name)
    if not match:
        return "", ""
    return match.group("anio"), match.group("numero")


def extract_pdf(path: Path) -> tuple[int, int, str]:
    text_parts: list[str] = []
    with pdfplumber.open(path) as pdf:
        pages = len(pdf.pages)
        for page in pdf.pages:
            extracted = page.extract_text() or ""
            if extracted:
                text_parts.append(extracted)
    text = "\n".join(text_parts)
    return pages, len(text), text


def detect_types(text: str) -> tuple[str, ...]:
    normalized = normalize(text)
    found: list[str] = []
    for doc_type, patterns in TYPE_PATTERNS.items():
        if any(re.search(pattern, normalized, flags=re.IGNORECASE) for pattern in patterns):
            found.append(doc_type)
    return tuple(found) if found else ("sin_tipo_detectado",)


def table(headers: list[str], rows: list[list[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "|" + "|".join(["---"] * len(headers)) + "|",
    ]
    for row in rows:
        lines.append("| " + " | ".join(md_escape(cell) for cell in row) + " |")
    return "\n".join(lines)


def build_inventory() -> list[PdfInfo]:
    infos: list[PdfInfo] = []
    for path in sorted(PDF_DIR.glob("*.pdf"), key=lambda p: p.name.lower()):
        anio, numero = parse_exp_filename(path)
        pages, chars, text = extract_pdf(path)
        infos.append(
            PdfInfo(
                nombre=path.name,
                mb=round(path.stat().st_size / (1024 * 1024), 2),
                anio=anio,
                numero=numero,
                paginas=pages,
                chars=chars,
                escaneado=chars == 0,
                tipos=detect_types(text),
            )
        )
    return infos


def build_report(infos: list[PdfInfo]) -> str:
    grouped: dict[tuple[str, str], list[PdfInfo]] = defaultdict(list)
    for info in infos:
        grouped[(info.anio, info.numero)].append(info)

    physical_rows = [
        [
            info.nombre,
            f"{info.mb:.2f}",
            info.paginas,
            info.chars,
            yes_no(info.escaneado),
            ", ".join(info.tipos),
        ]
        for info in infos
    ]

    unique_rows: list[list[object]] = []
    summary = {
        "con_contestacion": 0,
        "con_informe_juridico": 0,
        "algun_escaneado": 0,
        "solo_denuncia": 0,
    }

    for (anio, numero), variants in sorted(grouped.items(), key=lambda item: (item[0][0], item[0][1])):
        all_types = {doc_type for info in variants for doc_type in info.tipos}
        has_contestacion = "contestacion" in all_types
        has_informe = "informe_juridico" in all_types
        has_scanned = any(info.escaneado for info in variants)
        only_denuncia = all_types == {"denuncia"}

        summary["con_contestacion"] += int(has_contestacion)
        summary["con_informe_juridico"] += int(has_informe)
        summary["algun_escaneado"] += int(has_scanned)
        summary["solo_denuncia"] += int(only_denuncia)

        unique_rows.append(
            [
                f"{anio}-{numero}" if anio and numero else "sin_parsear",
                len(variants),
                yes_no(has_contestacion),
                yes_no(has_informe),
                yes_no(has_scanned),
            ]
        )

    lines = [
        "# Inventario forense de expedientes URCDP del estudio",
        "",
        "Alcance: PDFs ubicados en `expedientes_estudio/`.",
        "",
        "Privacidad: este inventario no incluye nombres, cédulas, teléfonos ni texto crudo extraído de los expedientes. Solo registra estructura, conteos técnicos y tipos documentales detectados por keywords.",
        "",
        "## Tabla A — Archivos físicos",
        "",
        table(
            ["nombre", "MB", "páginas", "chars_extraíbles", "escaneado", "tipos_detectados"],
            physical_rows,
        ),
        "",
        "## Tabla B — Expedientes únicos",
        "",
        table(
            [
                "expediente",
                "cantidad_variantes",
                "tiene_contestacion",
                "tiene_informe_juridico",
                "algun_escaneado",
            ],
            unique_rows,
        ),
        "",
        "## Resumen",
        "",
        table(
            ["métrica", "valor"],
            [
                ["archivos físicos", len(infos)],
                ["expedientes únicos", len(grouped)],
                ["expedientes con contestación", summary["con_contestacion"]],
                ["expedientes con informe jurídico", summary["con_informe_juridico"]],
                ["expedientes con algún PDF escaneado", summary["algun_escaneado"]],
                ["expedientes solo-denuncia", summary["solo_denuncia"]],
            ],
        ),
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    infos = build_inventory()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build_report(infos), encoding="utf-8")
    print(f"Inventario generado: {OUT}")
    print(f"Archivos físicos: {len(infos)}")


if __name__ == "__main__":
    main()
