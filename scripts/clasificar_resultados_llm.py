#!/usr/bin/env python3
"""Reclasifica resultados de expedientes usando el LLM local de Atlas.

El reporte generado no incluye texto crudo extraído ni datos personales:
solo identificadores de expediente, clasificaciones, conteos y fundamentos breves
sanitizados.
"""

from __future__ import annotations

import concurrent.futures
import json
import logging
import re
import time
import unicodedata
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pdfplumber


logging.getLogger("pdfminer").setLevel(logging.ERROR)

ROOT = Path(__file__).resolve().parents[1]
PDF_DIR = ROOT / "expedientes_estudio"
OUT = ROOT / "docs" / "investigacion_defensa" / "10_resultados_llm.md"

BASE_URL = "http://100.71.155.25:11434"
CHAT_URL = f"{BASE_URL}/api/chat"
MODEL = "qwen3.6:27b"
API_KEY = "ollama"
MAX_WORKERS = 3
MAX_TAIL_CHARS = 12_000
VALID_RESULTS = {
    "archivo",
    "absolucion",
    "desestimacion",
    "sancion_apercibimiento",
    "sancion_multa",
    "observacion",
    "sin_resolucion",
    "otro",
}
FAVORABLES = {"archivo", "absolucion", "desestimacion"}

FULL_EXP_RE = re.compile(r"(?P<anio>(?:19|20)\d{2})[-.\s_]+(?P<ss>\d+)[-.\s_]+(?P<nn>\d+)[-.\s_]+(?P<num>\d{4,7})")
SHORT_EXP_RE = re.compile(r"(?<!\d)(?P<ss>2)[-.\s_]+(?P<nn>10)[-.\s_]+(?P<num>\d{4,7})(?!\d)")
CONTESTACION_RE = re.compile(r"\b(contesta|descargo|evacua\s+vista|evacuo\s+la\s+vista|formula\s+descargos)\b")

SYSTEM_PROMPT = (
    "Sos un asistente juridico. Lee el texto de un expediente de la URCDP "
    "(Uruguay) y determina el RESULTADO FINAL segun la parte dispositiva. "
    "Responde SOLO JSON, sin nombres de personas ni cedulas."
)


@dataclass(frozen=True)
class PdfText:
    nombre: str
    expediente_id: str
    chars: int
    text: str


@dataclass(frozen=True)
class LlmResult:
    expediente_id: str
    resultado: str
    favorable: bool
    tiene_contestacion: bool
    fundamento: str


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


def load_pdfs() -> list[PdfText]:
    rows: list[PdfText] = []
    for path in sorted(PDF_DIR.glob("*.pdf"), key=lambda item: item.name.lower()):
        text = extract_text(path)
        rows.append(
            PdfText(
                nombre=path.name,
                expediente_id=find_expediente_id(path, text),
                chars=len(text),
                text=text,
            )
        )
    return rows


def choose_variants(rows: list[PdfText]) -> list[PdfText]:
    grouped: dict[str, list[PdfText]] = defaultdict(list)
    for row in rows:
        grouped[row.expediente_id].append(row)

    selected: list[PdfText] = []
    for expediente_id, variants in grouped.items():
        selected.append(max(variants, key=lambda item: (item.chars, item.nombre)))
    return sorted(selected, key=lambda item: item.expediente_id)


def has_contestacion(text: str) -> bool:
    return bool(CONTESTACION_RE.search(normalize(text)))


def health_check() -> None:
    with urllib.request.urlopen(BASE_URL + "/", timeout=10) as response:
        body = response.read().decode("utf-8", errors="replace").strip()
    if body != "Ollama is running":
        raise RuntimeError(f"Atlas no respondió el health check esperado: {body!r}")


def chat_completion(prompt: str) -> str:
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt},
        ],
        "options": {
            "temperature": 0,
            "num_predict": 400,
        },
        "think": False,
        "stream": False,
    }
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        CHAT_URL,
        data=data,
        headers={
            "Content-Type": "application/json",
        },
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=240) as response:
        raw = response.read().decode("utf-8", errors="replace")
    parsed = json.loads(raw)
    return parsed["message"]["content"]


def with_retries(prompt: str) -> dict[str, Any]:
    delays = [0, 30, 60]
    last_error: Exception | None = None
    for delay in delays:
        if delay:
            time.sleep(delay)
        try:
            response = chat_completion(prompt)
            if not response.strip():
                raise ValueError("Atlas devolvio una respuesta vacia")
            return parse_json_response(response)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError, ValueError) as error:
            last_error = error
    raise RuntimeError(f"Fallo la llamada a Atlas tras reintentos: {last_error}")


def parse_json_response(content: str) -> dict[str, Any]:
    cleaned = content.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    if not match:
        raise ValueError(f"La respuesta no contiene JSON: {cleaned[:120]!r}")
    parsed = json.loads(match.group(0))
    if not isinstance(parsed, dict):
        raise ValueError("La respuesta JSON no es un objeto")
    return parsed


def sanitize_foundation(value: object) -> str:
    text = str(value or "")
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[email]", text)
    text = re.sub(r"\b\d[\d ./-]{5,}\d\b", "[dato]", text)
    text = re.sub(r"\b(?:Sr\.?|Sra\.?|Dr\.?|Dra\.?)\s+[A-ZÁÉÍÓÚÑ][^\s,;.]{1,30}(?:\s+[A-ZÁÉÍÓÚÑ][^\s,;.]{1,30}){0,3}", "[persona]", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = text.replace("|", "/")
    if not text:
        return "Sin fundamento utilizable."
    return text[:240]


def classify(row: PdfText) -> LlmResult:
    tail = row.text[-MAX_TAIL_CHARS:] if len(row.text) > MAX_TAIL_CHARS else row.text
    prompt = (
        f"Texto de la zona resolutiva del expediente:\n\n{tail}\n\n"
        'Devolve JSON: {"resultado": uno de [archivo, absolucion, desestimacion, '
        'sancion_apercibimiento, sancion_multa, observacion, sin_resolucion, otro], '
        '"fundamento": frase breve SIN datos personales que justifique la clasificacion}.'
    )
    parsed = with_retries(prompt)
    result = normalize(str(parsed.get("resultado", ""))).strip().replace(" ", "_")
    if result not in VALID_RESULTS:
        result = "otro"
    return LlmResult(
        expediente_id=row.expediente_id,
        resultado=result,
        favorable=result in FAVORABLES,
        tiene_contestacion=has_contestacion(row.text),
        fundamento=sanitize_foundation(parsed.get("fundamento", "")),
    )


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


def build_report(results: list[LlmResult]) -> str:
    results = sorted(results, key=lambda item: item.expediente_id)
    counts = Counter(result.resultado for result in results)
    rows = [
        [
            result.expediente_id,
            result.resultado,
            yes_no(result.favorable),
            yes_no(result.tiene_contestacion),
            result.fundamento,
        ]
        for result in results
    ]
    summary_rows: list[list[object]] = [
        ["expedientes únicos", len(results)],
        ["favorables", sum(1 for result in results if result.favorable)],
        [
            "favorables con contestación",
            sum(1 for result in results if result.favorable and result.tiene_contestacion),
        ],
        ["sin_resolucion", counts["sin_resolucion"]],
    ]
    for result_name in sorted(VALID_RESULTS):
        summary_rows.append([f"resultado {result_name}", counts[result_name]])

    return "\n".join(
        [
            "# Resultados por dispositivo con LLM local",
            "",
            "Alcance: una variante por expediente único de `expedientes_estudio/`, seleccionada por mayor cantidad de texto extraíble.",
            "",
            "Privacidad: la clasificación se hizo con el modelo local de Atlas/Ollama. Este reporte no incluye texto crudo extraído ni datos personales.",
            "",
            "Criterio: se envió al modelo local la zona resolutiva aproximada, definida como los últimos 12.000 caracteres del documento o el documento completo si era más corto.",
            "",
            "## Tabla — Expedientes únicos",
            "",
            table(["expediente_id", "resultado", "favorable", "tiene_contestacion", "fundamento"], rows),
            "",
            "## Resumen",
            "",
            table(["métrica", "valor"], summary_rows),
            "",
        ]
    )


def main() -> int:
    health_check()
    rows = load_pdfs()
    selected = choose_variants(rows)
    print(f"variantes seleccionadas: {len(selected)}", flush=True)
    results: list[LlmResult] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(classify, row): row for row in selected}
        for future in concurrent.futures.as_completed(futures):
            row = futures[future]
            try:
                results.append(future.result())
                print(f"clasificado {row.expediente_id}", flush=True)
            except Exception as error:
                raise RuntimeError(f"No se pudo clasificar {row.expediente_id} ({row.nombre}): {error}") from error

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build_report(results), encoding="utf-8")
    print(f"Reporte generado: {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
