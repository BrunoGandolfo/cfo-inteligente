"""
Recuperación selectiva de normas post-2000 marcadas como not_found.

Reintenta únicamente normas cuyo año ya está registrado en la BD, usando el
scraper corregido para distinguir entre:
- ok
- not_found confirmado
- descarga_fallida
"""

import argparse
import logging
import os
import sys
import time

BACKEND_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCRIPT_DIR = os.path.abspath(os.path.dirname(__file__))
if sys.path and os.path.abspath(sys.path[0]) == SCRIPT_DIR:
    sys.path[0] = BACKEND_ROOT
elif BACKEND_ROOT not in sys.path:
    sys.path.insert(0, BACKEND_ROOT)

from app.core.database import SessionLocal
from app.models.norma import Norma
from scripts.download_impo import (  # noqa: E402
    DELAY_ENTRE_REQUESTS,
    DownloadOutcome,
    download_norma,
    marcar_descarga_fallida,
    persist_norma,
)


logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(message)s",
    datefmt="%H:%M:%S",
)
log = logging.getLogger("impo")


def _tipos_a_recuperar(tipo: str) -> list[str]:
    if tipo == "ambos":
        return ["LEY", "DECRETO_LEY"]
    return [tipo]


def _formatear_norma(norma: Norma) -> str:
    return f"{norma.tipo_norma} {norma.numero}/{norma.anio}"


def _obtener_candidatas(db, tipo: str) -> list[Norma]:
    tipos = _tipos_a_recuperar(tipo)
    return (
        db.query(Norma)
        .filter(
            Norma.tipo_norma.in_(tipos),
            Norma.descarga_estado == "not_found",
            Norma.anio >= 2000,
            Norma.deleted_at.is_(None),
        )
        .order_by(Norma.tipo_norma, Norma.anio, Norma.numero)
        .all()
    )


def main():
    parser = argparse.ArgumentParser(
        description="Recupera leyes post-2000 marcadas not_found erróneamente"
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Solo mostrar qué haría sin tocar BD",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=DELAY_ENTRE_REQUESTS,
        help="Segundos entre requests (default: 1.0)",
    )
    parser.add_argument(
        "--tipo",
        choices=["LEY", "DECRETO_LEY", "ambos"],
        default="LEY",
        help="Tipo de norma a recuperar",
    )
    args = parser.parse_args()

    if args.delay < 1.0:
        parser.error("El delay mínimo permitido es 1.0 segundo")

    db = SessionLocal()

    procesadas = 0
    recuperadas_ok = 0
    confirmadas_not_found = 0
    nuevas_descarga_fallida = 0
    errores_inesperados = 0

    try:
        candidatas = _obtener_candidatas(db, args.tipo)
        tipos = ", ".join(_tipos_a_recuperar(args.tipo))

        log.info(
            "=== Recuperación selectiva de normas post-2000 (%s) ===",
            "dry-run" if args.dry_run else "ejecución real",
        )
        log.info("Tipos incluidos: %s", tipos)
        log.info("Candidatas encontradas: %d", len(candidatas))

        if args.dry_run:
            log.info("Modo dry-run: no se modificará la BD")

        for norma in candidatas:
            procesadas += 1
            etiqueta = _formatear_norma(norma)

            if args.dry_run:
                log.info("%s — sería re-intentada", etiqueta)
                continue

            try:
                result = download_norma(norma.tipo_norma, norma.numero, norma.anio)

                if result.outcome == DownloadOutcome.OK:
                    # persist_norma reutiliza el registro existente mientras no esté en
                    # estado "ok", por lo que preserva el UUID del not_found original.
                    persistida = persist_norma(
                        db,
                        result.data or {},
                        norma.tipo_norma,
                        norma.numero,
                        norma.anio,
                    )
                    if persistida is None:
                        log.info("  SKIP: %s ya estaba en ok", etiqueta)
                    else:
                        recuperadas_ok += 1
                        log.info(
                            "  OK: %s (%d artículos)",
                            etiqueta,
                            len((result.data or {}).get("articulos", [])),
                        )

                elif result.outcome == DownloadOutcome.NOT_FOUND:
                    confirmadas_not_found += 1
                    db.commit()
                    log.info("  NOT_FOUND confirmado: %s", etiqueta)

                else:
                    nuevas_descarga_fallida += 1
                    marcar_descarga_fallida(
                        db,
                        norma.tipo_norma,
                        norma.numero,
                        norma.anio,
                        result.error_detail,
                    )
                    log.warning(
                        "  FAILED: %s — %s",
                        etiqueta,
                        result.error_detail or "error desconocido",
                    )

            except Exception as exc:
                errores_inesperados += 1
                db.rollback()
                log.exception("  ERROR inesperado procesando %s: %s", etiqueta, exc)

            time.sleep(args.delay)

        log.info("=== Resumen recuperación ===")
        log.info("Procesadas:                 %d", procesadas)
        log.info("Recuperadas a OK:           %d", recuperadas_ok)
        log.info("Confirmadas NOT_FOUND:      %d", confirmadas_not_found)
        log.info("Nuevas DESCARGA_FALLIDA:    %d", nuevas_descarga_fallida)
        log.info("Errores inesperados:        %d", errores_inesperados)

    finally:
        db.close()


if __name__ == "__main__":
    main()
