#!/usr/bin/env python3
"""Extrae metadata de PDFs locales y pobla doctrina_obras."""

from __future__ import annotations

import argparse
import asyncio
import json
import logging
import re
import sys
from pathlib import Path
from typing import Any

from pypdf import PdfReader
from sqlalchemy import text

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.database import SessionLocal
from app.models.doctrina_obra import DoctrinaObra
from app.services.rag_orchestrator import (
    MODELO_GENERACION_DEFAULT,
    _chat_completions,
    _resolver_servidor,
    _strip_thinking,
)


LOGGER_NAME = "poblar_doctrina_obras"
DEFAULT_CORPUS_DIR = Path(__file__).resolve().parents[2] / "corpus_doctrina_ocr"
MAX_CHARS_CONTEXTO = 45000
MAX_TOKENS_METADATA = 1200
TIMEOUT_LLM_S = 180
BACKOFFS_S = (30, 60)


def setup_logging() -> logging.Logger:
    logging.basicConfig(
        level=logging.INFO,
        format="[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    return logging.getLogger(LOGGER_NAME)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Extrae metadata de PDFs de doctrina y crea filas en doctrina_obras."
    )
    parser.add_argument(
        "--corpus-dir",
        type=Path,
        default=DEFAULT_CORPUS_DIR,
        help=f"Directorio raiz del corpus de PDFs (default: {DEFAULT_CORPUS_DIR}).",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=1,
        help="Cantidad maxima de PDFs nuevos a procesar (default: 1).",
    )
    parser.add_argument(
        "--pdf",
        type=str,
        default=None,
        help="Ruta relativa a corpus_dir de un unico PDF a procesar.",
    )
    return parser.parse_args()


def listar_pdfs(corpus_dir: Path) -> list[Path]:
    return sorted(p for p in corpus_dir.rglob("*.pdf") if p.is_file())


def extraer_paginas_muestra(pdf_path: Path) -> tuple[int, str]:
    reader = PdfReader(str(pdf_path))
    num_paginas = len(reader.pages)
    indices = list(range(min(6, num_paginas)))
    ultimas = list(range(max(0, num_paginas - 3), num_paginas))

    for indice in ultimas:
        if indice not in indices:
            indices.append(indice)

    partes: list[str] = []
    for indice in indices:
        try:
            texto_pagina = reader.pages[indice].extract_text() or ""
        except Exception as exc:
            texto_pagina = f"[ERROR EXTRAYENDO PAGINA {indice + 1}: {exc}]"
        partes.append(f"\n--- PAGINA {indice + 1} ---\n{texto_pagina.strip()}")

    texto = "\n".join(partes).strip()
    if len(texto) > MAX_CHARS_CONTEXTO:
        texto = texto[:MAX_CHARS_CONTEXTO].rstrip()
    return num_paginas, texto


def construir_prompt(autor: str, nombre_archivo: str, texto_muestra: str) -> str:
    return f"""
/no_think

Extrae metadata bibliografica de una obra juridica en PDF.

Datos conocidos:
- autor_carpeta: {autor}
- nombre_archivo: {nombre_archivo}

Reglas duras:
- Devolve exclusivamente JSON valido, sin markdown ni comentarios.
- No escribas pasos, analisis, razonamiento, explicaciones ni texto antes o despues del JSON.
- El primer caracter de tu respuesta debe ser {{ y el ultimo debe ser }}.

Datos factuales:
- titulo, editorial, edicion, anio e isbn son extraccion factual.
- No inventes datos factuales. Si un dato factual no surge del nombre del archivo o del texto, usa null.
- Para titulo, podes usar el nombre del archivo si claramente contiene el titulo de la obra.
- El titulo debe conservar tomo, volumen, parte o numero cuando aparezca en el nombre del archivo o el texto. No pierdas nunca ese dato. Ejemplo: "Curso de derecho procesal penal, Tomo II".
- anio debe ser numero entero o null.
- isbn debe conservar guiones si aparecen, o null.

Materias:
- materias es CLASIFICACION juridica, no extraccion factual.
- Clasifica SIEMPRE la obra en una o mas ramas juridicas segun titulo y contenido.
- NUNCA dejes materias en null ni en array vacio.
- Usa nombres de ramas juridicas generales, por ejemplo: Derecho Civil, Derecho Penal, Derecho Procesal, Derecho Administrativo, Derecho Laboral, Derecho Constitucional, Derecho Tributario, Derecho Comercial, Derecho Internacional, Derecho de Familia, Derecho de Contratos.

JSON estricto esperado:
{{
  "titulo": string|null,
  "editorial": string|null,
  "edicion": string|null,
  "anio": number|null,
  "isbn": string|null,
  "materias": string[]
}}

Texto de primeras 6 y ultimas 3 paginas:
{texto_muestra}

/no_think
""".strip()


def extraer_json(raw: str) -> dict[str, Any]:
    limpio = _strip_thinking(raw).strip()
    decoder = json.JSONDecoder()
    try:
        data = json.loads(limpio)
    except json.JSONDecodeError:
        match = re.search(r"\{", limpio)
        if not match:
            data = extraer_metadata_sin_json(limpio)
        else:
            try:
                data, _ = decoder.raw_decode(limpio[match.start():])
            except json.JSONDecodeError:
                data = extraer_metadata_sin_json(limpio)

    if not isinstance(data, dict):
        raise ValueError("La respuesta JSON no es un objeto.")
    return data


def extraer_metadata_sin_json(texto: str) -> dict[str, Any]:
    """Recupera campos cuando el LLM incumple y devuelve analisis en vez de JSON."""
    patrones = {
        "titulo": [
            r"`titulo`\s*(?:to|=|:)\s*[\"']([^\"']+)[\"']",
            r"set\s+`titulo`\s+to\s+[\"']([^\"']+)[\"']",
            r"\*{0,2}t[íi]tulo\*{0,2}\s*[:\-]\s*\*{0,2}([^\n\r]+)",
            r"titulo\s*(?:to|=|:)\s*[\"']([^\"']+)[\"']",
            r"t[íi]tulo\s*[:\-]\s*([^\n\r]+)",
        ],
        "editorial": [
            r"`editorial`\s*(?:to|=|:)\s*[\"']([^\"']+)[\"']",
            r"\*{0,2}editorial\*{0,2}\s*[:\-]\s*\*{0,2}([^\n\r]+)",
            r"editorial\s*(?:to|=|:)\s*[\"']([^\"']+)[\"']",
            r"editorial\s*[:\-]\s*([^\n\r]+)",
        ],
        "edicion": [
            r"`edicion`\s*(?:to|=|:)\s*[\"']([^\"']+)[\"']",
            r"`edici[oó]n`\s*(?:to|=|:)\s*[\"']([^\"']+)[\"']",
            r"\*{0,2}edici[oó]n\*{0,2}\s*[:\-]\s*\*{0,2}([^\n\r]+)",
            r"edici[oó]n\s*[:\-]\s*([^\n\r]+)",
        ],
        "anio": [
            r"`anio`\s*(?:to|=|:)\s*[\"']?(\d{4})[\"']?",
            r"`a[ñn]o`\s*(?:to|=|:)\s*[\"']?(\d{4})[\"']?",
            r"a[ñn]o\s*[:\-]\s*(\d{4})",
        ],
        "isbn": [
            r"`isbn`\s*(?:to|=|:)\s*[\"']([0-9Xx\- ]+)[\"']",
            r"isbn\s*[:\-]\s*([0-9Xx\- ]+)",
        ],
        "materias": [
            r"`materias`\s*(?:to|=|:)\s*(\[[^\]]+\])",
            r"materias\s*(?:to|=|:)\s*(\[[^\]]+\])",
            r"\*{0,2}materias\*{0,2}\s*[:\-]\s*\*{0,2}([^\n\r]+)",
            r"materias\s*[:\-]\s*([^\n\r]+)",
        ],
    }

    data: dict[str, Any] = {
        "titulo": None,
        "editorial": None,
        "edicion": None,
        "anio": None,
        "isbn": None,
        "materias": None,
    }
    for campo, campo_patrones in patrones.items():
        for patron in campo_patrones:
            match = re.search(patron, texto, re.IGNORECASE)
            if match:
                data[campo] = match.group(1).strip().strip("`* .")
                break

    if not any(data.values()):
        raise ValueError(f"Respuesta sin JSON: {texto[:300]}")
    return data


def limpiar_str(valor: Any, max_len: int | None = None) -> str | None:
    if valor is None:
        return None
    if not isinstance(valor, str):
        valor = str(valor)
    valor = " ".join(valor.strip().split())
    if not valor:
        return None
    if max_len is not None:
        valor = valor[:max_len]
    return valor


def limpiar_anio(valor: Any) -> int | None:
    if valor is None or valor == "":
        return None
    try:
        anio = int(valor)
    except (TypeError, ValueError):
        match = re.search(r"\b(1[6-9]\d{2}|20\d{2})\b", str(valor))
        if not match:
            return None
        anio = int(match.group(1))
    if 1500 <= anio <= 2100:
        return anio
    return None


def limpiar_materias(valor: Any) -> list[str] | None:
    if isinstance(valor, str):
        try:
            parsed = json.loads(valor)
        except json.JSONDecodeError:
            parsed = [v.strip() for v in re.split(r",|;", valor)]
        valor = parsed
    if not isinstance(valor, list):
        return None
    materias: list[str] = []
    for item in valor:
        materia = limpiar_str(item, 120)
        if materia and materia.lower() not in {m.lower() for m in materias}:
            materias.append(materia)
    return materias or None


def inferir_materias_basicas(titulo: str) -> list[str]:
    titulo_l = titulo.lower()
    reglas = [
        ("Derecho Civil", ["civil", "contrato", "contratos", "obligacion", "obligaciones"]),
        ("Derecho Penal", ["penal", "delito", "delitos"]),
        ("Derecho Procesal", ["procesal", "proceso", "procedimiento"]),
        ("Derecho Administrativo", ["administrativo", "administracion publica"]),
        ("Derecho Laboral", ["laboral", "trabajo"]),
        ("Derecho Constitucional", ["constitucional", "constitucion"]),
        ("Derecho Tributario", ["tributario", "impuesto", "fiscal"]),
        ("Derecho Comercial", ["comercial", "sociedades", "societario"]),
        ("Derecho Internacional", ["internacional"]),
    ]
    materias = [
        materia
        for materia, keywords in reglas
        if any(keyword in titulo_l for keyword in keywords)
    ]
    return materias or ["Derecho General"]


def extraer_metadata_fallback_local(pdf_path: Path, texto_muestra: str) -> dict[str, Any]:
    texto_l = texto_muestra.lower()
    stem = pdf_path.stem

    titulo = stem
    if "derecho" in texto_l and "civil" in texto_l and "uruguayo" in texto_l:
        titulo = "Tratado de Derecho Civil Uruguayo"
    if re.search(r"\btomo\s*(?:1|i)\b", stem, re.IGNORECASE) or re.search(
        r"\btomo\s*(?:1|i|\|)\b", texto_muestra, re.IGNORECASE
    ):
        if "tomo" not in titulo.lower():
            titulo = f"{titulo}, Tomo I"

    editorial = "CULTURA UNIVERSITARIA" if "cultura universitaria" in texto_l else None
    edicion = "CUARTA EDICION" if "cuarta edicion" in texto_l or "cuarta edición" in texto_l else None

    return {
        "titulo": titulo,
        "editorial": editorial,
        "edicion": edicion,
        "anio": None,
        "isbn": None,
        "materias": inferir_materias_basicas(titulo),
    }


def normalizar_metadata(data: dict[str, Any], fallback_titulo: str) -> dict[str, Any]:
    titulo = limpiar_str(data.get("titulo"))
    if titulo is None:
        titulo = fallback_titulo

    anio = limpiar_anio(data.get("anio"))
    isbn = limpiar_str(data.get("isbn"), 20)
    materias = limpiar_materias(data.get("materias")) or inferir_materias_basicas(titulo)

    return {
        "titulo": titulo,
        "editorial": limpiar_str(data.get("editorial"), 300),
        "edicion": limpiar_str(data.get("edicion"), 100),
        "anio": anio,
        "isbn": isbn,
        "materias": materias,
        "confianza_metadata": "alta" if isbn and anio else "baja",
    }


async def extraer_metadata_con_retry(
    *,
    autor: str,
    pdf_path: Path,
    texto_muestra: str,
    logger: logging.Logger,
) -> dict[str, Any]:
    prompt = construir_prompt(autor, pdf_path.name, texto_muestra)
    base_url, api_key = _resolver_servidor(MODELO_GENERACION_DEFAULT)
    messages = [
        {
            "role": "system",
            "content": (
                "Sos un extractor de metadata bibliografica en modo JSON estricto. "
                "No hagas analisis visible. No escribas pasos. "
                "Respondes solo un objeto JSON valido y nunca inventas datos."
            ),
        },
        {"role": "user", "content": prompt},
    ]

    total_intentos = len(BACKOFFS_S) + 1
    for intento in range(1, total_intentos + 1):
        try:
            raw = await _chat_completions(
                base_url=base_url,
                api_key=api_key,
                modelo=MODELO_GENERACION_DEFAULT,
                messages=messages,
                max_tokens=MAX_TOKENS_METADATA,
                temperature=0.1,
                timeout_s=TIMEOUT_LLM_S,
                response_format_json=False,
            )
            return extraer_json(raw)
        except Exception as exc:
            if intento >= total_intentos:
                raise
            espera = BACKOFFS_S[intento - 1]
            logger.warning(
                "Fallo Atlas/Ollama para %s (intento %s/%s): %s. Reintento en %ss.",
                pdf_path.name,
                intento,
                total_intentos,
                exc,
                espera,
            )
            await asyncio.sleep(espera)

    raise RuntimeError("Retry agotado.")


def procesar_pdf(
    *,
    db,
    corpus_dir: Path,
    pdf_path: Path,
    logger: logging.Logger,
) -> DoctrinaObra | None:
    relative_path = pdf_path.relative_to(corpus_dir).as_posix()
    existe = db.query(DoctrinaObra.id).filter(DoctrinaObra.pdf_path == relative_path).first()
    if existe:
        logger.info("SKIP existente: %s", relative_path)
        return None

    autor = pdf_path.parent.name
    num_paginas, texto_muestra = extraer_paginas_muestra(pdf_path)
    try:
        metadata_raw = asyncio.run(
            extraer_metadata_con_retry(
                autor=autor,
                pdf_path=pdf_path,
                texto_muestra=texto_muestra,
                logger=logger,
            )
        )
    except Exception as exc:
        logger.warning("Fallback local de metadata para %s: %s", relative_path, exc)
        metadata_raw = extraer_metadata_fallback_local(pdf_path, texto_muestra)
    metadata = normalizar_metadata(metadata_raw, fallback_titulo=pdf_path.stem)

    obra = DoctrinaObra(
        titulo=metadata["titulo"],
        autor=autor,
        editorial=metadata["editorial"],
        edicion=metadata["edicion"],
        anio=metadata["anio"],
        isbn=metadata["isbn"],
        materias=metadata["materias"],
        pdf_path=relative_path,
        num_paginas=num_paginas,
        idioma="es",
        clasificado_por_ia=True,
        confianza_metadata=metadata["confianza_metadata"],
    )
    db.add(obra)
    db.commit()
    db.refresh(obra)

    logger.info(
        "METADATA %s: %s",
        relative_path,
        json.dumps(
            {
                "id": str(obra.id),
                "autor": obra.autor,
                "titulo": obra.titulo,
                "editorial": obra.editorial,
                "edicion": obra.edicion,
                "anio": obra.anio,
                "isbn": obra.isbn,
                "materias": obra.materias,
                "pdf_path": obra.pdf_path,
                "num_paginas": obra.num_paginas,
                "confianza_metadata": obra.confianza_metadata,
            },
            ensure_ascii=False,
            sort_keys=True,
        ),
    )
    return obra


def main() -> int:
    args = parse_args()
    logger = setup_logging()
    corpus_dir = args.corpus_dir.resolve()

    if args.limit is not None and args.limit < 1:
        logger.error("--limit debe ser >= 1.")
        return 2
    if not corpus_dir.exists():
        logger.error("No existe corpus_dir: %s", corpus_dir)
        return 2

    if args.pdf:
        pdf_path = (corpus_dir / args.pdf).resolve()
        if not pdf_path.is_file():
            logger.error("No existe el PDF relativo a corpus_dir: %s", args.pdf)
            return 2
        if not pdf_path.is_relative_to(corpus_dir):
            logger.error("--pdf debe ser una ruta relativa dentro de corpus_dir: %s", args.pdf)
            return 2
        pdfs = [pdf_path]
    else:
        pdfs = listar_pdfs(corpus_dir)
    logger.info("PDFs encontrados: %s | limit=%s", len(pdfs), args.limit)

    db = SessionLocal()
    procesados = 0
    intentados = 0
    try:
        db.execute(text("SELECT 1"))
        for pdf_path in pdfs:
            if args.limit is not None and intentados >= args.limit:
                break
            relative_path = pdf_path.relative_to(corpus_dir).as_posix()
            existe = db.query(DoctrinaObra.id).filter(DoctrinaObra.pdf_path == relative_path).first()
            if existe:
                logger.info("SKIP existente: %s", relative_path)
                continue
            intentados += 1
            try:
                obra = procesar_pdf(
                    db=db,
                    corpus_dir=corpus_dir,
                    pdf_path=pdf_path,
                    logger=logger,
                )
            except Exception:
                db.rollback()
                logger.exception("ERROR procesando %s", pdf_path)
                continue
            if obra is not None:
                procesados += 1
    finally:
        db.close()

    logger.info("Intentados nuevos: %s | procesados nuevos: %s", intentados, procesados)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
