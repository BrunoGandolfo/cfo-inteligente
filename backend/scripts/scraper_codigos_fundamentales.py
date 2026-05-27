#!/usr/bin/env python3
"""
Scraper de los 6 códigos fundamentales uruguayos desde IMPO.

Códigos objetivo:
  - Código Civil               (Ley 917/1868 y modificatoria Ley 16.603/1994)
  - CGP                        (Ley 15.982/1988)
  - Código Penal               (Ley 9.155/1933)
  - Código de Comercio         (Ley 817/1865)
  - CPP Nuevo                  (Ley 19.293/2014)
  - Código Tributario          (DL 14.306/1974)

═══════════════════════════════════════════════════════════════════════════════
HALLAZGO IMPORTANTE (2026-05-27)
═══════════════════════════════════════════════════════════════════════════════

IMPO **no expone vía JSON el cuerpo articulado de los Códigos**. La API
`/bases/leyes/{nro}-{anio}?json=true` devuelve únicamente los artículos de la
ley APROBATORIA del Código (que en Uruguay son leyes cortas que "Apruébase el
texto que figura en anexo…" + 3-15 artículos administrativos). El cuerpo
articulado real:

  - Código Civil  : esperado ~2.400 artículos → IMPO expone 0-6
  - CGP           : esperado ~500 → IMPO expone 1
  - Código Penal  : esperado ~365 → IMPO expone 11
  - Cód Comercio  : esperado ~900 → IMPO expone 1
  - CPP Nuevo     : esperado ~400 → IMPO expone 1
  - Cód Tributario: esperado ~120 → IMPO expone 4

Probing artículo-por-artículo (GET /bases/leyes/X-Y/N?json=true) confirma:
los artículos altos devuelven HTTP 200 con `textoArticulo` vacío (whitespace).
El articulado se vende como libro impreso (tienda.impo.com.uy) o se distribuye
como imagen escaneada de Diario Oficial (campo `urlVerImagen`).

ESTE SCRIPT COMPLETA LO QUE IMPO SÍ EXPONE: refresca/inserta los artículos del
listado JSON de cada código y de su modificatoria principal cuando existe.
Para completar el articulado real hay que migrar a otra fuente (digesto.gub.uy,
Parlamento, libros impresos digitalizados o anexos del Diario Oficial).

Uso:
    cd ~/cfo-inteligente/backend
    source venv/bin/activate
    python scripts/scraper_codigos_fundamentales.py                 # todos
    python scripts/scraper_codigos_fundamentales.py --solo penal    # uno
    python scripts/scraper_codigos_fundamentales.py --dry-run       # no escribe

El script es idempotente: re-ejecutarlo no duplica artículos. Si un artículo
ya existe (norma_id, numero_articulo), se actualizan los campos si IMPO trae
texto más rico; si IMPO trae texto vacío y el de BD no, se respeta el de BD.
"""

import argparse
import logging
import sys
import time
from dataclasses import dataclass
from pathlib import Path

# Permitir 'from app...' al ejecutar el script directamente.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models.norma import Norma, NormaArticulo

# Reusamos download_norma y parse_fecha del scraper general para no duplicar
# la lógica HTTP/JSON ni la mecánica de retry-con-backoff.
from scripts.download_impo import (  # type: ignore[import-not-found]
    DELAY_ENTRE_REQUESTS,
    DownloadOutcome,
    download_norma,
    parse_fecha,
    url_html,
)


# ─────────────────────────────────────────────────────────────────────────────
# Logging
# ─────────────────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("codigos")


# ─────────────────────────────────────────────────────────────────────────────
# Catálogo de códigos
# ─────────────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class CodigoObjetivo:
    """Una ley a procesar. `slug` es el id corto para --solo en CLI."""
    slug: str
    etiqueta: str
    tipo_norma: str
    numero: int
    anio: int
    esperado_aprox: int  # cantidad esperada del Código completo (informativa)


# Para los Códigos con ley aprobatoria muy antigua se incluye también la
# modificatoria moderna, que es la que IMPO mantiene viva.
CODIGOS: list[CodigoObjetivo] = [
    CodigoObjetivo("civil",       "Código Civil (aprobatoria)",     "LEY",         917,    1868, 2400),
    CodigoObjetivo("civil-mod",   "Código Civil (modificatoria 1994)", "LEY",      16603,  1994, 2400),
    CodigoObjetivo("cgp",         "CGP",                            "LEY",         15982,  1988, 500),
    CodigoObjetivo("penal",       "Código Penal",                   "LEY",         9155,   1933, 365),
    CodigoObjetivo("comercio",    "Código de Comercio",             "LEY",         817,    1865, 900),
    CodigoObjetivo("cpp",         "CPP Nuevo",                      "LEY",         19293,  2014, 400),
    CodigoObjetivo("tributario",  "Código Tributario",              "DECRETO_LEY", 14306,  1974, 120),
]


# ─────────────────────────────────────────────────────────────────────────────
# Persistencia
# ─────────────────────────────────────────────────────────────────────────────

@dataclass
class CodigoStats:
    insertados: int = 0
    actualizados: int = 0
    sin_cambios: int = 0
    vacios_skip: int = 0


def _normalizar_texto(valor) -> str:
    """Devuelve string trimmed; None/whitespace → ''."""
    if valor is None:
        return ""
    return str(valor).strip()


def _obtener_o_crear_norma(db: Session, codigo: CodigoObjetivo, data: dict) -> Norma | None:
    """
    Busca la norma; si no existe la crea con estado 'ok'. Si existe, sólo
    refresca campos de cabecera cuando IMPO trae datos nuevos.
    """
    existente = (
        db.query(Norma)
        .filter(
            Norma.tipo_norma == codigo.tipo_norma,
            Norma.numero == codigo.numero,
            Norma.anio == codigo.anio,
            Norma.deleted_at.is_(None),
        )
        .first()
    )

    nombre = _normalizar_texto(data.get("nombreNorma"))
    fecha_prom = parse_fecha(data.get("fechaPromulgacion"))
    fecha_pub = parse_fecha(data.get("fechaPublicacion"))
    indexacion = _normalizar_texto(data.get("indexacionNorma"))
    vistos = _normalizar_texto(data.get("vistos"))
    referencias = _normalizar_texto(data.get("referenciasNorma"))

    if existente:
        # Refrescamos solo campos donde IMPO trae info y la BD está vacía
        if nombre and not existente.nombre:
            existente.nombre = nombre
        if fecha_prom and not existente.fecha_promulgacion:
            existente.fecha_promulgacion = fecha_prom
        if fecha_pub and not existente.fecha_publicacion:
            existente.fecha_publicacion = fecha_pub
        if indexacion and not existente.indexacion:
            existente.indexacion = indexacion
        if vistos and not existente.vistos:
            existente.vistos = vistos
        if referencias and not existente.referencias_norma:
            existente.referencias_norma = referencias
        if not existente.url_impo:
            existente.url_impo = url_html(codigo.tipo_norma, codigo.numero, codigo.anio)
        existente.descarga_estado = "ok"
        existente.descarga_error = None
        return existente

    norma = Norma(
        tipo_norma=codigo.tipo_norma,
        numero=codigo.numero,
        anio=codigo.anio,
        nombre=nombre or None,
        fecha_promulgacion=fecha_prom,
        fecha_publicacion=fecha_pub,
        indexacion=indexacion or None,
        vistos=vistos or None,
        referencias_norma=referencias or None,
        url_impo=url_html(codigo.tipo_norma, codigo.numero, codigo.anio),
        json_original=data,
        descarga_estado="ok",
    )
    db.add(norma)
    db.flush()
    return norma


def _upsert_articulo(
    db: Session,
    norma_id,
    art_data: dict,
    stats: CodigoStats,
    dry_run: bool,
) -> None:
    """
    Inserta o actualiza un artículo idempotentemente.

    Reglas de update:
      - Si en BD el texto está vacío y IMPO trae texto → actualizar.
      - Si IMPO trae texto vacío → no degradar lo que ya está en BD.
      - Si ya existe con texto y IMPO trae texto distinto más largo (>20%
        más) lo actualizamos (curaduría posterior de IMPO).
    """
    numero_art = _normalizar_texto(art_data.get("nroArticulo"))
    if not numero_art:
        return

    titulo = _normalizar_texto(
        art_data.get("tituloArticulo") or art_data.get("titulosArticulo")
    )
    texto = _normalizar_texto(art_data.get("textoArticulo"))
    notas = _normalizar_texto(
        art_data.get("notasArticulo") or art_data.get("notasDelArticulo")
    )
    referencias = _normalizar_texto(art_data.get("referenciasAlArticulo"))
    indexacion_art = _normalizar_texto(art_data.get("indexacionArticulo"))

    # Si IMPO trae el artículo totalmente vacío (sin texto ni notas ni título
    # útil), no aporta nada; lo skipeamos para no ensuciar la BD.
    if not texto and not notas and not titulo:
        stats.vacios_skip += 1
        return

    existente = (
        db.query(NormaArticulo)
        .filter(
            and_(
                NormaArticulo.norma_id == norma_id,
                NormaArticulo.numero_articulo == numero_art,
            )
        )
        .first()
    )

    if existente:
        cambios = False
        if texto and (not existente.texto or len(texto) > len(existente.texto or "") * 1.2):
            existente.texto = texto
            cambios = True
        if titulo and not existente.titulo:
            existente.titulo = titulo
            cambios = True
        if notas and not existente.notas:
            existente.notas = notas
            cambios = True
        if referencias and not existente.referencias:
            existente.referencias = referencias
            cambios = True
        if indexacion_art and not existente.indexacion:
            existente.indexacion = indexacion_art
            cambios = True
        if cambios:
            stats.actualizados += 1
        else:
            stats.sin_cambios += 1
        return

    nuevo = NormaArticulo(
        norma_id=norma_id,
        numero_articulo=numero_art,
        titulo=titulo or None,
        texto=texto or None,
        notas=notas or None,
        referencias=referencias or None,
        indexacion=indexacion_art or None,
    )
    if not dry_run:
        db.add(nuevo)
    stats.insertados += 1


# ─────────────────────────────────────────────────────────────────────────────
# Procesamiento de un código
# ─────────────────────────────────────────────────────────────────────────────

def procesar_codigo(db: Session, codigo: CodigoObjetivo, dry_run: bool) -> CodigoStats:
    """Descarga y upsertea un código completo. Maneja errores por código."""
    stats = CodigoStats()

    log.info("─── %s (%s %s/%s) ───", codigo.etiqueta, codigo.tipo_norma, codigo.numero, codigo.anio)
    resultado = download_norma(codigo.tipo_norma, codigo.numero, codigo.anio)

    if resultado.outcome == DownloadOutcome.NOT_FOUND:
        log.warning("  IMPO devolvió not_found para %s", codigo.etiqueta)
        return stats
    if resultado.outcome == DownloadOutcome.FAILED:
        log.error("  Falló descarga (%s): %s", codigo.etiqueta, resultado.error_detail)
        return stats

    data = resultado.data or {}
    articulos = data.get("articulos") or []
    total = len(articulos)

    log.info(
        "  IMPO devolvió %d artículo(s) — esperado completo ~%d (gap esperado: cuerpo de Código no expuesto)",
        total, codigo.esperado_aprox,
    )

    norma = _obtener_o_crear_norma(db, codigo, data)
    if norma is None:
        log.error("  No se pudo obtener/crear la norma en BD")
        return stats

    for i, art in enumerate(articulos, 1):
        _upsert_articulo(db, norma.id, art, stats, dry_run)
        if i % 50 == 0:
            log.info("  %s: %d/%d procesados (ins=%d upd=%d skip=%d)",
                     codigo.etiqueta, i, total, stats.insertados, stats.actualizados, stats.vacios_skip)

    if not dry_run:
        db.commit()
    else:
        db.rollback()

    log.info(
        "  %s ✔  insertados=%d actualizados=%d sin_cambios=%d vacios_skip=%d",
        codigo.etiqueta, stats.insertados, stats.actualizados, stats.sin_cambios, stats.vacios_skip,
    )
    return stats


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n", 1)[0])
    p.add_argument(
        "--solo",
        choices=[c.slug for c in CODIGOS] + ["civil-todo"],
        help="Procesar solo un código. 'civil-todo' = civil + civil-mod.",
    )
    p.add_argument(
        "--dry-run",
        action="store_true",
        help="No persiste cambios; muestra lo que haría.",
    )
    p.add_argument(
        "--delay",
        type=float,
        default=DELAY_ENTRE_REQUESTS,
        help=f"Segundos entre requests a IMPO (default {DELAY_ENTRE_REQUESTS}).",
    )
    return p.parse_args()


def main() -> int:
    args = parse_args()

    if args.solo == "civil-todo":
        objetivos = [c for c in CODIGOS if c.slug.startswith("civil")]
    elif args.solo:
        objetivos = [c for c in CODIGOS if c.slug == args.solo]
    else:
        objetivos = list(CODIGOS)

    log.info("════════════════════════════════════════════════════════════════")
    log.info(" Scraper códigos fundamentales — %d objetivo(s) | dry-run=%s",
             len(objetivos), args.dry_run)
    log.info("════════════════════════════════════════════════════════════════")

    total_stats = CodigoStats()
    db = SessionLocal()
    try:
        for i, codigo in enumerate(objetivos):
            try:
                stats = procesar_codigo(db, codigo, args.dry_run)
                total_stats.insertados += stats.insertados
                total_stats.actualizados += stats.actualizados
                total_stats.sin_cambios += stats.sin_cambios
                total_stats.vacios_skip += stats.vacios_skip
            except Exception:  # noqa: BLE001
                log.exception("Error procesando %s — sigo con el siguiente", codigo.etiqueta)
                db.rollback()
            if i < len(objetivos) - 1:
                time.sleep(args.delay)
    finally:
        db.close()

    log.info("════════════════════════════════════════════════════════════════")
    log.info(" TOTAL — insertados=%d actualizados=%d sin_cambios=%d vacios_skip=%d",
             total_stats.insertados, total_stats.actualizados,
             total_stats.sin_cambios, total_stats.vacios_skip)
    log.info("════════════════════════════════════════════════════════════════")
    log.info(
        " Recordatorio: IMPO no expone el cuerpo de los Códigos vía JSON. "
        "Para completar el articulado real se necesita otra fuente "
        "(digesto.gub.uy, anexos del Diario Oficial, libros impresos)."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
