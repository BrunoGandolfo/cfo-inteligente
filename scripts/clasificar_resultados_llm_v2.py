#!/usr/bin/env python3
"""Clasifica todas las variantes de expedientes con el LLM local de Atlas.

El reporte generado no incluye texto crudo extraído ni datos personales:
solo nombres de archivo, identificadores de expediente, clasificaciones,
conteos, fundamentos breves sanitizados e identificadores auxiliares no PII.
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
OUT = ROOT / "docs" / "investigacion_defensa" / "11_resultados_llm_v2.md"

BASE_URL = "http://100.71.155.25:11434"
CHAT_URL = f"{BASE_URL}/api/chat"
MODEL = "qwen3.6:27b"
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
FINAL_PRIORITY = {
    "sancion_multa": 0,
    "sancion_apercibimiento": 1,
    "observacion": 2,
    "archivo": 3,
    "absolucion": 4,
    "desestimacion": 5,
    "otro": 6,
}

FULL_EXP_RE = re.compile(r"(?P<anio>(?:19|20)\d{2})[-.\s_]+(?P<ss>\d+)[-.\s_]+(?P<nn>\d+)[-.\s_]+(?P<num>\d{4,7})")
SHORT_EXP_RE = re.compile(r"(?<!\d)(?P<ss>2)[-.\s_]+(?P<nn>10)[-.\s_]+(?P<num>\d{4,7})(?!\d)")
CONTESTACION_RE = re.compile(r"\b(contesta|descargo|evacua\s+vista|evacuo\s+la\s+vista|formula\s+descargos)\b")
RESOLUTION_NO_RE = re.compile(r"\b(?:resolucion|resolucion\s+n|res\.?)\s*(?:n(?:o|º|°)?\.?\s*)?\d{1,6}(?:/\d{2,4})?\b")
GENERIC_REF_RE = re.compile(r"\b(?:expediente|exp\.?|iue|informe|auditoria|procedimiento)\s*[:nroº°.\s-]*[a-z0-9./ -]{3,40}")
TRIPLE_REF_RE = re.compile(r"(?<!\d)\d{1,5}[-/]\d{1,5}[-/](?:19|20)\d{2}(?!\d)")

SYSTEM_PROMPT = (
    "Sos un asistente juridico. Lee el texto de un expediente de la URCDP "
    "(Uruguay) y determina el RESULTADO FINAL segun la parte dispositiva. "
    "Responde SOLO JSON, sin nombres de personas, empresas, cedulas ni telefonos."
)


@dataclass(frozen=True)
class PdfVariant:
    nombre: str
    expediente_id: str
    chars: int
    text: str
    tiene_contestacion: bool
    identificadores: tuple[str, ...]


@dataclass(frozen=True)
class FileResult:
    nombre: str
    expediente_id: str
    resultado: str
    fundamento: str
    tiene_contestacion: bool
    identificadores: tuple[str, ...]


@dataclass(frozen=True)
class ConsolidatedResult:
    expediente_id: str
    n_variantes: int
    resultado_consolidado: str
    favorable: bool
    tiene_contestacion: bool
    conflicto: bool
    variante_que_aporto_resolucion: str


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


def has_contestacion(text: str) -> bool:
    return bool(CONTESTACION_RE.search(normalize(text)))


def sanitize_identifier(value: str) -> str:
    text = normalize(value)
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}", "[email]", text)
    text = re.sub(r"\b\d[\d ./-]{5,}\d\b", lambda m: m.group(0) if "-" in m.group(0) or "/" in m.group(0) else "[dato]", text)
    text = re.sub(r"\s+", " ", text).strip(" .:-")
    return text[:80]


def is_date_like(value: str) -> bool:
    match = re.fullmatch(r"(\d{1,2})[-/](\d{1,2})[-/]((?:19|20)\d{2})", value.strip())
    if not match:
        return False
    day = int(match.group(1))
    month = int(match.group(2))
    return 1 <= day <= 31 and 1 <= month <= 12


def filename_identifiers(path: Path) -> list[str]:
    normalized = normalize(path.stem)
    identifiers: list[str] = []
    if "auditoria" in normalized:
        identifiers.append("tipo: informe auditoria")
    if "informe bimestral" in normalized:
        identifiers.append("tipo: informe bimestral")
    if "resolucion final" in normalized:
        identifiers.append("tipo: resolucion final")
    if "vista" in normalized:
        identifiers.append("tipo: vista")
    return identifiers


def find_aux_identifiers(path: Path, text: str) -> tuple[str, ...]:
    source = f"{path.stem}\n{text[-MAX_TAIL_CHARS:]}"
    normalized = normalize(source)
    found: list[str] = filename_identifiers(path)
    for regex in (FULL_EXP_RE, SHORT_EXP_RE, RESOLUTION_NO_RE, TRIPLE_REF_RE):
        for match in regex.finditer(normalized):
            if regex is TRIPLE_REF_RE and is_date_like(match.group(0)):
                continue
            value = sanitize_identifier(match.group(0))
            if value and value not in found:
                found.append(value)
            if len(found) >= 5:
                return tuple(found)
    if not found:
        for match in GENERIC_REF_RE.finditer(normalized):
            value = sanitize_identifier(match.group(0))
            if value and "[dato]" not in value and value not in found:
                found.append(value)
            if len(found) >= 5:
                return tuple(found)
    return tuple(found)


def load_variants() -> list[PdfVariant]:
    rows: list[PdfVariant] = []
    for path in sorted(PDF_DIR.glob("*.pdf"), key=lambda item: item.name.lower()):
        text = extract_text(path)
        rows.append(
            PdfVariant(
                nombre=path.name,
                expediente_id=find_expediente_id(path, text),
                chars=len(text),
                text=text,
                tiene_contestacion=has_contestacion(text),
                identificadores=find_aux_identifiers(path, text),
            )
        )
    return rows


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
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=240) as response:
        raw = response.read().decode("utf-8", errors="replace")
    parsed = json.loads(raw)
    return parsed["message"]["content"]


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


def with_retries(prompt: str) -> dict[str, Any]:
    delays = [0, 30, 60]
    last_error: Exception | None = None
    for delay in delays:
        if delay:
            time.sleep(delay)
        try:
            response = chat_completion(prompt)
            if not response.strip():
                raise ValueError("Atlas devolvió una respuesta vacía")
            return parse_json_response(response)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError, ValueError) as error:
            last_error = error
    raise RuntimeError(f"Falló la llamada a Atlas tras reintentos: {last_error}")


def sanitize_foundation(value: object) -> str:
    text = str(value or "")
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[email]", text)
    text = re.sub(r"\b\d[\d ./-]{5,}\d\b", "[dato]", text)
    text = re.sub(r"\b(?:Sr\.?|Sra\.?|Dr\.?|Dra\.?)\s+[A-ZÁÉÍÓÚÑ][^\s,;.]{1,30}(?:\s+[A-ZÁÉÍÓÚÑ][^\s,;.]{1,30}){0,4}", "[persona]", text)
    text = re.sub(r"\s+", " ", text).strip()
    text = text.replace("|", "/")
    if not text:
        return "Sin fundamento utilizable."
    return text[:240]


def classify(row: PdfVariant) -> FileResult:
    tail = row.text[-MAX_TAIL_CHARS:] if len(row.text) > MAX_TAIL_CHARS else row.text
    prompt = (
        f"Texto de la zona resolutiva del expediente:\n\n{tail}\n\n"
        'Devolvé JSON: {"resultado": uno de [archivo, absolucion, desestimacion, '
        'sancion_apercibimiento, sancion_multa, observacion, sin_resolucion, otro], '
        '"fundamento": frase breve SIN datos personales, nombres, cedulas ni telefonos '
        'que justifique la clasificacion}.'
    )
    parsed = with_retries(prompt)
    result = normalize(str(parsed.get("resultado", ""))).strip().replace(" ", "_")
    if result not in VALID_RESULTS:
        result = "otro"
    return FileResult(
        nombre=row.nombre,
        expediente_id=row.expediente_id,
        resultado=result,
        fundamento=sanitize_foundation(parsed.get("fundamento", "")),
        tiene_contestacion=row.tiene_contestacion,
        identificadores=row.identificadores,
    )


def consolidate(results: list[FileResult]) -> list[ConsolidatedResult]:
    grouped: dict[str, list[FileResult]] = defaultdict(list)
    for result in results:
        if result.expediente_id != "sin_id":
            grouped[result.expediente_id].append(result)

    consolidated: list[ConsolidatedResult] = []
    for expediente_id, variants in sorted(grouped.items(), key=lambda item: item[0]):
        finals = [variant for variant in variants if variant.resultado != "sin_resolucion"]
        final_kinds = sorted({variant.resultado for variant in finals})
        conflicto = len(final_kinds) > 1
        tiene_contestacion = any(variant.tiene_contestacion for variant in variants)

        if not finals:
            result = "sin_resolucion"
            source = ""
        elif conflicto:
            result = "conflicto: " + ", ".join(final_kinds)
            source = ", ".join(variant.nombre for variant in finals)
        else:
            chosen = sorted(finals, key=lambda item: (FINAL_PRIORITY.get(item.resultado, 99), item.nombre))[0]
            result = chosen.resultado
            source = chosen.nombre

        consolidated.append(
            ConsolidatedResult(
                expediente_id=expediente_id,
                n_variantes=len(variants),
                resultado_consolidado=result,
                favorable=(not conflicto and result in FAVORABLES),
                tiene_contestacion=tiene_contestacion,
                conflicto=conflicto,
                variante_que_aporto_resolucion=source,
            )
        )
    return consolidated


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


def build_report(results: list[FileResult], consolidated: list[ConsolidatedResult]) -> str:
    results = sorted(results, key=lambda item: item.nombre.lower())
    sin_id = [result for result in results if result.expediente_id == "sin_id"]
    counts = Counter(result.resultado_consolidado for result in consolidated if not result.conflicto)
    conflict_count = sum(1 for result in consolidated if result.conflicto)

    file_rows = [
        [result.nombre, result.expediente_id, result.resultado, result.fundamento]
        for result in results
    ]
    consolidated_rows = [
        [
            result.expediente_id,
            result.n_variantes,
            result.resultado_consolidado,
            yes_no(result.favorable),
            yes_no(result.tiene_contestacion),
            yes_no(result.conflicto),
            result.variante_que_aporto_resolucion,
        ]
        for result in consolidated
    ]
    sin_id_rows = [
        [
            result.nombre,
            result.resultado,
            ", ".join(result.identificadores) if result.identificadores else "sin_identificador_auxiliar",
        ]
        for result in sin_id
    ]
    summary_rows: list[list[object]] = [
        ["archivos físicos", len(results)],
        ["expedientes únicos identificados", len(consolidated)],
        ["favorables totales", sum(1 for result in consolidated if result.favorable)],
        [
            "favorables con contestación",
            sum(1 for result in consolidated if result.favorable and result.tiene_contestacion),
        ],
        ["con conflicto", conflict_count],
        ["archivos sin_id", len(sin_id)],
        ["expedientes sin_resolucion", counts["sin_resolucion"]],
    ]
    for result_name in sorted(VALID_RESULTS):
        summary_rows.append([f"resultado {result_name}", counts[result_name]])

    return "\n".join(
        [
            "# Resultados por dispositivo con LLM local v2",
            "",
            "Alcance: los 66 PDFs de `expedientes_estudio/`, clasificados variante por variante y luego consolidados por expediente.",
            "",
            "Privacidad: la clasificación se hizo con el modelo local de Atlas/Ollama. Este reporte no incluye texto crudo extraído ni datos personales.",
            "",
            "Criterio: por cada archivo se envió al modelo local la zona resolutiva aproximada, definida como los últimos 12.000 caracteres del documento o el documento completo si era más corto.",
            "",
            "Consolidación: cualquier resultado distinto de `sin_resolucion` manda sobre variantes sin resolución. Si hay resultados finales distintos entre variantes del mismo expediente, se marca `conflicto = sí` y no se elige uno.",
            "",
            "## Tabla A — Por archivo",
            "",
            table(["nombre", "expediente_id", "resultado", "fundamento"], file_rows),
            "",
            "## Tabla B — Por expediente único",
            "",
            table(
                [
                    "expediente_id",
                    "n_variantes",
                    "resultado_consolidado",
                    "favorable",
                    "tiene_contestacion",
                    "conflicto",
                    "variante_que_aporto_resolucion",
                ],
                consolidated_rows,
            ),
            "",
            "## Sin ID",
            "",
            table(["nombre", "resultado", "identificadores_hallados"], sin_id_rows),
            "",
            "## Resumen",
            "",
            table(["métrica", "valor"], summary_rows),
            "",
        ]
    )


def main() -> int:
    health_check()
    variants = load_variants()
    print(f"variantes a clasificar: {len(variants)}", flush=True)
    results: list[FileResult] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(classify, variant): variant for variant in variants}
        for future in concurrent.futures.as_completed(futures):
            variant = futures[future]
            try:
                results.append(future.result())
                print(f"clasificado {variant.nombre}", flush=True)
            except Exception as error:
                raise RuntimeError(f"No se pudo clasificar {variant.nombre}: {error}") from error

    consolidated = consolidate(results)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(build_report(results, consolidated), encoding="utf-8")
    print(f"Reporte generado: {OUT}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
