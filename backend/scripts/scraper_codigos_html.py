#!/usr/bin/env python3
"""
Scraper de Códigos Fundamentales de Uruguay desde IMPO.

A diferencia del scraper genérico de leyes (que sólo bajaba los pocos artículos
de la ley aprobatoria del Código), este apunta a las URLs específicas de cada
Código en IMPO (/bases/codigo-X/NUM-ANIO), que devuelven el texto articulado
completo del Código.

URLs piloto (verificadas en 2026-05-27):
    Código Civil       → /bases/codigo-civil/16603-1994               (632 artículos)
    Código Penal       → /bases/codigo-penal/9155-1933                (423 artículos)
    CGP                → /bases/codigo-general-proceso/15982-1988     (553 artículos)
    Código de Comercio → /bases/codigo-comercio/817-1865              (640 artículos)
    CPP nuevo          → /bases/codigo-proceso-penal/19293-2014       (BLOQUEADO por paywall IMPO)
    Código Tributario  → /bases/codigo-tributario/14306-1974          (115 artículos)

Estrategia idempotente: para cada código, borra los artículos previos de esa
norma y carga los del HTML. El re-run produce el mismo estado final. El trigger
`trg_normas_articulos_documento_tsv_update` regenera el tsvector automáticamente
al INSERT, así que el FTS queda actualizado sin pasos extra.

Uso:
    cd ~/cfo-inteligente/backend && source venv/bin/activate
    python scripts/scraper_codigos_html.py
"""
from __future__ import annotations

import os
import re
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import List, Optional, Tuple

import requests
from bs4 import BeautifulSoup, Tag
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://cfo_user:cfo_pass@localhost:5433/cfo_inteligente",
)

IMPO_BASE = "https://www.impo.com.uy"
USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)
HTTP_TIMEOUT = 60
REINTENTOS = 3
PAUSA_ENTRE_CODIGOS_SEG = 2
LOG_CADA = 50


# (slug_url, tipo_norma, numero, anio, descripcion)
CODIGOS: List[Tuple[str, str, int, int, str]] = [
    ("codigo-civil/16603-1994",          "LEY",         16603, 1994, "Código Civil"),
    ("codigo-penal/9155-1933",           "LEY",          9155, 1933, "Código Penal"),
    ("codigo-general-proceso/15982-1988", "LEY",         15982, 1988, "Código General del Proceso"),
    ("codigo-comercio/817-1865",         "LEY",           817, 1865, "Código de Comercio"),
    ("codigo-proceso-penal/19293-2014",  "LEY",         19293, 2014, "Código del Proceso Penal"),
    ("codigo-tributario/14306-1974",     "DECRETO_LEY", 14306, 1974, "Código Tributario"),
]


@dataclass
class ArticuloParseado:
    numero_articulo: str
    titulo: Optional[str]
    texto: str
    notas: Optional[str]


def log(msg: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)


def bajar_html(url: str) -> Optional[str]:
    """Descarga la URL con reintentos. Decodifica como ISO-8859-1 (encoding de IMPO)."""
    for intento in range(1, REINTENTOS + 1):
        try:
            resp = requests.get(
                url,
                headers={"User-Agent": USER_AGENT, "Accept-Language": "es-UY,es;q=0.9"},
                timeout=HTTP_TIMEOUT,
            )
            resp.raise_for_status()
            # IMPO declara ISO-8859-1; forzamos para evitar mojibake.
            resp.encoding = "iso-8859-1"
            return resp.text
        except Exception as e:
            log(f"  intento {intento}/{REINTENTOS} falló: {e}")
            if intento < REINTENTOS:
                time.sleep(2 * intento)
    return None


def _extraer_titulo(texto: str) -> Tuple[Optional[str], str]:
    """
    Muchos artículos arrancan con un epígrafe entre paréntesis, ej.
    "(Concepto del delito).- El concepto..." o "(Principio de legalidad).- ..."
    Si lo detectamos, devolvemos (titulo, texto_sin_titulo). Si no, (None, texto).
    """
    t = texto.lstrip()
    m = re.match(r"\(([^)]{2,120})\)\s*\.?-?\s*", t)
    if m:
        titulo = m.group(1).strip()
        resto = t[m.end():].strip()
        return (titulo, resto if resto else t)
    return (None, texto)


def _texto_pre(pre_tag: Tag) -> str:
    """Extrae el texto de un <pre> normalizando espacios pero conservando saltos de línea."""
    raw = pre_tag.get_text("\n")
    # Compactar líneas en blanco múltiples y espacios horizontales en exceso.
    lineas = [re.sub(r"[ \t]+", " ", l).rstrip() for l in raw.split("\n")]
    # Eliminar líneas vacías al inicio/fin pero respetar las del medio.
    while lineas and not lineas[0].strip():
        lineas.pop(0)
    while lineas and not lineas[-1].strip():
        lineas.pop()
    return "\n".join(lineas)


def parsear_articulos(html: str, slug_codigo: str) -> List[ArticuloParseado]:
    """
    Extrae artículos del HTML de un Código IMPO.

    Estructura observada (uniforme en los 5 códigos accesibles):
        <h4><a href="/bases/{slug}/{num}-{anio}/{articulo}">Artículo N</a></h4>
        <pre>texto del artículo</pre>
        [<pre class="italica"><hr/>(*)<strong>Notas:</strong></pre>
         <pre class="italica">contenido de la nota</pre> ...]
        [<div>...botón referencias...</div>]
        [<a id="N+1" name="N+1"></a>]   ← ancla del siguiente
        <h4>...</h4>   ← próximo artículo
    """
    soup = BeautifulSoup(html, "html.parser")
    h4s = soup.find_all("h4")

    # Filtrar a los h4 que efectivamente son cabecera de artículo (link al código)
    h4_articulos: List[Tag] = []
    for h4 in h4s:
        a = h4.find("a", href=True)
        if not a:
            continue
        href = a.get("href") or ""
        if slug_codigo in href and re.search(r"/\d+$", href):
            h4_articulos.append(h4)

    resultados: List[ArticuloParseado] = []
    for idx, h4 in enumerate(h4_articulos):
        a = h4.find("a", href=True)
        href = a["href"]
        m = re.search(r"/(\d+)$", href)
        if not m:
            continue
        numero_articulo = m.group(1)

        # Recorrer hermanos hasta el próximo h4 (o fin)
        proximo_h4 = h4_articulos[idx + 1] if idx + 1 < len(h4_articulos) else None
        textos_principales: List[str] = []
        notas_partes: List[str] = []

        for sib in h4.next_siblings:
            if sib is proximo_h4:
                break
            if not isinstance(sib, Tag):
                continue
            if sib.name == "pre":
                classes = sib.get("class") or []
                if "italica" in classes:
                    contenido = _texto_pre(sib)
                    if contenido:
                        notas_partes.append(contenido)
                else:
                    contenido = _texto_pre(sib)
                    if contenido:
                        textos_principales.append(contenido)
            # divs (botones referencias) y anchors se ignoran

        texto = "\n\n".join(textos_principales).strip()
        if not texto:
            # Sin texto detectado — saltamos para no insertar artículos vacíos.
            continue

        titulo, texto_limpio = _extraer_titulo(texto)
        notas = "\n\n".join(notas_partes).strip() or None

        resultados.append(
            ArticuloParseado(
                numero_articulo=numero_articulo,
                titulo=titulo,
                texto=texto_limpio,
                notas=notas,
            )
        )

    return resultados


def cargar_codigo(session, tipo_norma: str, numero: int, anio: int, articulos: List[ArticuloParseado]) -> Tuple[int, int]:
    """Reemplaza los artículos de la norma en BD. Devuelve (borrados, insertados)."""
    norma_row = session.execute(
        text("""
            SELECT id FROM normas
            WHERE tipo_norma = :tipo AND numero = :num AND anio = :anio
              AND deleted_at IS NULL
              AND nombre IS NOT NULL AND nombre <> ''
            LIMIT 1
        """),
        {"tipo": tipo_norma, "num": numero, "anio": anio},
    ).first()
    if norma_row is None:
        return (0, 0)

    norma_id = norma_row[0]

    borrados = session.execute(
        text("DELETE FROM normas_articulos WHERE norma_id = :nid"),
        {"nid": norma_id},
    ).rowcount or 0

    insertados = 0
    ahora = datetime.now(timezone.utc).replace(tzinfo=None)
    for i, art in enumerate(articulos, 1):
        session.execute(
            text("""
                INSERT INTO normas_articulos
                    (id, norma_id, numero_articulo, titulo, texto, notas, created_at)
                VALUES
                    (gen_random_uuid(), :nid, :numero, :titulo, :texto, :notas, :ts)
            """),
            {
                "nid": norma_id,
                "numero": art.numero_articulo[:20],
                "titulo": art.titulo,
                "texto": art.texto,
                "notas": art.notas,
                "ts": ahora,
            },
        )
        insertados += 1
        if insertados % LOG_CADA == 0:
            log(f"    insertados {insertados}/{len(articulos)}")

    session.commit()
    return (borrados, insertados)


def main() -> int:
    engine = create_engine(DATABASE_URL)
    Session = sessionmaker(bind=engine)
    session = Session()

    log(f"Conectado a {DATABASE_URL.split('@')[-1]}")
    log(f"Procesando {len(CODIGOS)} códigos\n")

    resumen: List[Tuple[str, str, int, int, str]] = []

    for slug, tipo_norma, numero, anio, descripcion in CODIGOS:
        url = f"{IMPO_BASE}/bases/{slug}"
        log(f"━━━ {descripcion} ({tipo_norma} {numero}/{anio}) ━━━")
        log(f"  URL: {url}")

        html = bajar_html(url)
        if html is None:
            resumen.append((descripcion, slug, 0, 0, "ERROR descarga"))
            log("  ✗ no se pudo descargar\n")
            continue

        # Detectar página de paywall ("Acceso no válido")
        if "Acceso no v" in html and "<h4" not in html.lower():
            resumen.append((descripcion, slug, 0, 0, "BLOQUEADO (paywall IMPO)"))
            log("  ⚠ IMPO devolvió 'Acceso no válido' — código bloqueado por suscripción\n")
            continue

        # Extraer slug base del código para filtrar links de h4
        slug_codigo = slug.split("/")[0]
        articulos = parsear_articulos(html, slug_codigo)
        log(f"  parseados: {len(articulos)} artículos del HTML")

        if not articulos:
            resumen.append((descripcion, slug, 0, 0, "0 artículos parseados"))
            log("  ✗ HTML no contenía artículos parseables\n")
            continue

        borrados, insertados = cargar_codigo(
            session, tipo_norma, numero, anio, articulos
        )
        if insertados == 0:
            resumen.append((descripcion, slug, 0, 0, "norma no encontrada en BD"))
            log("  ✗ norma no existe en la tabla `normas` (saltada)\n")
            continue

        resumen.append((descripcion, slug, borrados, insertados, "OK"))
        log(f"  ✓ {insertados} insertados (reemplazó {borrados} previos)\n")
        time.sleep(PAUSA_ENTRE_CODIGOS_SEG)

    session.close()

    print()
    print("=" * 78)
    print(f"{'Código':<32} {'Previos':>8} {'Insert':>8}  Estado")
    print("-" * 78)
    total_insert = 0
    for desc, _, borr, ins, estado in resumen:
        print(f"{desc:<32} {borr:>8} {ins:>8}  {estado}")
        total_insert += ins
    print("-" * 78)
    print(f"{'TOTAL artículos cargados':<32} {'':>8} {total_insert:>8}")
    print("=" * 78)
    return 0


if __name__ == "__main__":
    sys.exit(main())
