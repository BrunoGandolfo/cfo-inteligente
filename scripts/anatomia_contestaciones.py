#!/usr/bin/env python3
"""Anatomía estructural de contestaciones URCDP del estudio.

El reporte no expone texto crudo ni datos personales. Solo emite estructura,
conteos y referencias legales/documentales permitidas.
"""

from __future__ import annotations

import re
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import pdfplumber


ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "expedientes_estudio"
OUT = ROOT / "docs" / "investigacion_defensa" / "07_anatomia_contestaciones.md"

EXP_RE = re.compile(r"Expediente(?:\.\d+)?-(?P<anio>\d{4})-2-10-(?P<numero>\d{7})")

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

SECTION_PATTERNS = [
    ("suma/sumario", [r"\bsuma\b", r"\bsumario\b"]),
    ("señor/director", [r"\bsenor\b", r"\bsr\.?\b", r"\bdirector\b", r"unidad\s+reguladora"]),
    ("hechos", [r"\bhechos\b", r"\bantecedentes\b", r"relacion\s+de\s+hechos"]),
    ("derecho/fundamentos", [r"\bderecho\b", r"\bfundamentos?\b", r"fundamentacion", r"fundamento\s+juridico"]),
    ("prueba", [r"\bprueba\b", r"\bmedios\s+probatorios\b", r"\bofrece\s+prueba\b"]),
    ("petitorio/solicito", [r"\bpetitorio\b", r"\bsolicito\b", r"\bpor\s+tanto\b", r"\bse\s+solicita\b"]),
]

ROMAN_RE = re.compile(r"(?:^|\n)\s*(?P<num>I|II|III|IV|V|VI|VII|VIII|IX|X)\s*[\.\)-]", re.IGNORECASE)
ARTICLE_RE = re.compile(r"\bart(?:iculo|iculos|\.?)\s*(?:n[roº°\.]*\s*)?(?P<num>\d{1,3})(?:\s*(?:,|y|e)\s*(?P<num2>\d{1,3}))*", re.IGNORECASE)
ARTICLE_ANY_RE = re.compile(r"\bart(?:iculo|iculos|\.?)\s*(?:n[roº°\.]*\s*)?([0-9]{1,3}(?:\s*(?:,|y|e)\s*[0-9]{1,3})*)", re.IGNORECASE)
LAW_REFS = [
    ("Ley 18.331", re.compile(r"\bley\s+(?:n[º°]?\s*)?18[\.\s]?331\b", re.IGNORECASE)),
    ("Decreto 414/009", re.compile(r"\bdecreto\s+(?:n[º°]?\s*)?414\s*/?\s*009\b|\bdecreto\s+414\b", re.IGNORECASE)),
    ("Decreto 64/020", re.compile(r"\bdecreto\s+(?:n[º°]?\s*)?64\s*/?\s*020\b", re.IGNORECASE)),
]
PRECEDENT_RE = re.compile(r"\b(?:resolucion|dictamen)\s+(?:n[º°]?\s*)?\d{1,4}\s*/\s*\d{2,4}\b", re.IGNORECASE)
DATE_RE = re.compile(
    r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{1,2}\s+de\s+[a-z]+\s+de\s+\d{4}|montevideo\s*,?)\b",
    re.IGNORECASE,
)
SIGNATURE_RE = re.compile(r"\b(?:firma|firmado|abogad[oa]|dr\.?|dra\.?|matricula|representante)\b", re.IGNORECASE)
CLIENT_RE = re.compile(r"\b(?:mi\s+representad[ao]|la\s+denunciada|el\s+denunciado|cliente|mandante|en\s+representacion\s+de)\b", re.IGNORECASE)


@dataclass(frozen=True)
class PdfText:
    path: Path
    anio: str
    numero: str
    chars: int
    text: str


@dataclass(frozen=True)
class Anatomy:
    expediente: str
    palabras: int
    secciones: tuple[str, ...]
    articulos: tuple[str, ...]
    citas_precedentes: bool
    tiene_firma: bool
    tiene_fecha: bool
    menciona_cliente: bool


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


def extract_text(path: Path) -> str:
    parts: list[str] = []
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""
            if text:
                parts.append(text)
    return "\n".join(parts)


def has_contestacion(text: str) -> bool:
    normalized = normalize(text)
    return any(re.search(pattern, normalized) for pattern in CONTESTACION_PATTERNS)


def choose_sources() -> list[PdfText]:
    grouped: dict[tuple[str, str], list[PdfText]] = defaultdict(list)
    for path in sorted(PDF_DIR.glob("*.pdf"), key=lambda p: p.name.lower()):
        anio, numero = parse_exp_filename(path)
        text = extract_text(path)
        if not anio or not numero or not has_contestacion(text):
            continue
        grouped[(anio, numero)].append(PdfText(path, anio, numero, len(text), text))

    chosen: list[PdfText] = []
    for key in sorted(grouped):
        variants = grouped[key]
        chosen.append(max(variants, key=lambda item: item.chars))
    return chosen


def isolate_contestacion(text: str) -> str:
    normalized = normalize(text)
    starts = [
        match.start()
        for pattern in CONTESTACION_PATTERNS
        for match in re.finditer(pattern, normalized)
    ]
    if not starts:
        return text
    start = min(starts)

    end_candidates: list[int] = []
    for pattern in END_PATTERNS:
        for match in re.finditer(pattern, normalized[start + 500 :]):
            end_candidates.append(start + 500 + match.start())
    end = min(end_candidates) if end_candidates else len(text)
    if end <= start:
        end = len(text)
    return text[start:end]


def detect_sections(contestacion: str) -> tuple[str, ...]:
    normalized = normalize(contestacion)
    hits: list[tuple[int, str]] = []
    for label, patterns in SECTION_PATTERNS:
        positions = [
            match.start()
            for pattern in patterns
            for match in re.finditer(pattern, normalized, flags=re.IGNORECASE)
        ]
        if positions:
            hits.append((min(positions), label))

    roman_hits = [(match.start(), f"romano {match.group('num').upper()}") for match in ROMAN_RE.finditer(contestacion)]
    hits.extend(roman_hits[:8])

    ordered: list[str] = []
    for _, label in sorted(hits, key=lambda item: item[0]):
        if label not in ordered:
            ordered.append(label)
    return tuple(ordered) if ordered else ("sin_secciones_detectadas",)


def extract_articles(contestacion: str) -> tuple[str, ...]:
    normalized = normalize(contestacion)
    article_nums: set[int] = set()
    for match in ARTICLE_ANY_RE.finditer(normalized):
        nums = re.findall(r"\d{1,3}", match.group(1))
        for num in nums:
            article_nums.add(int(num))

    refs = [f"art. {num}" for num in sorted(article_nums)]
    for label, pattern in LAW_REFS:
        if pattern.search(normalized):
            refs.append(label)
    return tuple(refs) if refs else ("sin_citas_detectadas",)


def approximate_word_count(contestacion: str) -> int:
    return len(re.findall(r"\b[\wáéíóúÁÉÍÓÚñÑüÜ]+\b", contestacion))


def analyze(source: PdfText) -> Anatomy:
    contestacion = isolate_contestacion(source.text)
    normalized = normalize(contestacion)
    expediente = f"{source.anio}-{source.numero}"
    return Anatomy(
        expediente=expediente,
        palabras=approximate_word_count(contestacion),
        secciones=detect_sections(contestacion),
        articulos=extract_articles(contestacion),
        citas_precedentes=bool(PRECEDENT_RE.search(normalized)),
        tiene_firma=bool(SIGNATURE_RE.search(normalized[-3000:])),
        tiene_fecha=bool(DATE_RE.search(normalized)),
        menciona_cliente=bool(CLIENT_RE.search(normalized)),
    )


def table(headers: list[str], rows: list[list[object]]) -> str:
    lines = [
        "| " + " | ".join(headers) + " |",
        "|" + "|".join(["---"] * len(headers)) + "|",
    ]
    for row in rows:
        lines.append("| " + " | ".join(md_escape(cell) for cell in row) + " |")
    return "\n".join(lines)


def modal_structure(analyses: list[Anatomy]) -> tuple[str, int]:
    structures = Counter(" > ".join(a.secciones) for a in analyses)
    if not structures:
        return "sin_datos", 0
    return structures.most_common(1)[0]


def build_report(analyses: list[Anatomy]) -> str:
    article_counter: Counter[str] = Counter()
    for anatomy in analyses:
        for ref in anatomy.articulos:
            if ref != "sin_citas_detectadas":
                article_counter[ref] += 1

    modal, modal_count = modal_structure(analyses)
    cited_precedents = sum(1 for anatomy in analyses if anatomy.citas_precedentes)

    lines = [
        "# Anatomía estructural de las contestaciones del estudio",
        "",
        "Alcance: una variante por expediente único con contestación, seleccionando el PDF con más caracteres extraíbles.",
        "",
        "Privacidad: este reporte no incluye nombres, cédulas, teléfonos ni texto crudo de los expedientes. Solo registra estructura, conteos, presencia/ausencia de rasgos y referencias legales o precedentes URCDP.",
        "",
        "## Tabla por expediente",
        "",
        table(
            [
                "expediente",
                "secciones_detectadas_en_orden",
                "palabras_aprox",
                "articulos_citados",
                "cita_precedentes_urcdp",
                "tiene_firma",
                "tiene_fecha",
                "menciona_cliente_defendido",
            ],
            [
                [
                    anatomy.expediente,
                    " > ".join(anatomy.secciones),
                    anatomy.palabras,
                    ", ".join(anatomy.articulos),
                    yes_no(anatomy.citas_precedentes),
                    yes_no(anatomy.tiene_firma),
                    yes_no(anatomy.tiene_fecha),
                    yes_no(anatomy.menciona_cliente),
                ]
                for anatomy in analyses
            ],
        ),
        "",
        "## Ranking de artículos y normas citadas",
        "",
        table(
            ["referencia", "contestaciones"],
            [[ref, count] for ref, count in article_counter.most_common()],
        )
        if article_counter
        else "_No se detectaron referencias legales._",
        "",
        "## Precedentes URCDP",
        "",
        table(
            ["métrica", "valor"],
            [
                ["contestaciones analizadas", len(analyses)],
                ["contestaciones que citan resoluciones/dictámenes URCDP", cited_precedents],
            ],
        ),
        "",
        "## Estructura modal",
        "",
        table(
            ["estructura", "frecuencia"],
            [[modal, modal_count]],
        ),
        "",
    ]
    return "\n".join(lines)


def main() -> None:
    sources = choose_sources()
    analyses = [analyze(source) for source in sources]
    if len(analyses) != 12:
        raise SystemExit(f"Se esperaban 12 expedientes con contestación; se detectaron {len(analyses)}.")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build_report(analyses), encoding="utf-8")
    print(f"Reporte generado: {OUT}")
    print(f"Contestaciones analizadas: {len(analyses)}")


if __name__ == "__main__":
    main()
