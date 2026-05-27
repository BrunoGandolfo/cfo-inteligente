#!/usr/bin/env python3
"""
Genera embeddings (vector(768)) para resoluciones_urcdp usando Ollama local.

- Modelo: nomic-embed-text (768 dims).
- Resumible: salta filas que ya tienen embedding no NULL.
- Loguea progreso cada 50 filas.
- Trunca el texto si excede MAX_CHARS (nomic-embed-text acepta hasta ~8k tokens;
  recortamos por caracteres con margen para evitar errores ocasionales).

Uso:
    cd ~/cfo-inteligente/backend && source venv/bin/activate
    python scripts/generar_embeddings_urcdp.py
"""
import os
import sys
import time
from datetime import datetime

import requests
import psycopg2

from dotenv import load_dotenv

load_dotenv()


DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://cfo_user:cfo_pass@localhost:5433/cfo_inteligente",
)
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/embeddings")
EMBED_MODEL = os.getenv("EMBED_MODEL", "nomic-embed-text")

BATCH_LOG_EVERY = 50
MAX_CHARS = 6000    # ~1500 tokens; nomic-embed-text default ctx 2048
OLLAMA_TIMEOUT = 120
RETRIES_POR_FILA = 3
PAUSA_RETRY_SEG = 2


def log(msg: str) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] {msg}", flush=True)


def obtener_embedding(texto: str) -> list[float]:
    """Llama a Ollama y devuelve el vector. Lanza si falla todos los retries."""
    payload = {"model": EMBED_MODEL, "prompt": texto[:MAX_CHARS]}
    ultimo_err = None
    for intento in range(1, RETRIES_POR_FILA + 1):
        try:
            r = requests.post(OLLAMA_URL, json=payload, timeout=OLLAMA_TIMEOUT)
            r.raise_for_status()
            data = r.json()
            emb = data.get("embedding")
            if not emb or not isinstance(emb, list):
                raise ValueError(f"Respuesta sin embedding: {data}")
            if len(emb) != 768:
                raise ValueError(f"Dimensión inesperada: {len(emb)}")
            return emb
        except Exception as e:
            ultimo_err = e
            if intento < RETRIES_POR_FILA:
                time.sleep(PAUSA_RETRY_SEG)
    raise RuntimeError(f"Falló después de {RETRIES_POR_FILA} intentos: {ultimo_err}")


def vector_a_literal(emb: list[float]) -> str:
    """pgvector acepta texto tipo '[0.1,0.2,...]'."""
    return "[" + ",".join(f"{x:.7f}" for x in emb) + "]"


def main() -> None:
    conn = psycopg2.connect(DATABASE_URL)
    conn.autocommit = False
    cur = conn.cursor()

    # Contar pendientes vs totales
    cur.execute("""
        SELECT
            COUNT(*) FILTER (WHERE embedding IS NULL),
            COUNT(*)
        FROM resoluciones_urcdp
        WHERE texto_completo IS NOT NULL
          AND texto_completo <> ''
          AND deleted_at IS NULL
    """)
    pendientes, total = cur.fetchone()
    log(f"Resoluciones con texto: {total}. Pendientes de embeddear: {pendientes}.")
    if pendientes == 0:
        log("Nada para hacer. Saliendo.")
        return

    # Cargamos primero solo los IDs pendientes para liberar el cursor de lectura.
    # El texto lo trae cada iteración (SELECT puntual) — barato con índice PK.
    cur.execute("""
        SELECT id
        FROM resoluciones_urcdp
        WHERE embedding IS NULL
          AND texto_completo IS NOT NULL
          AND texto_completo <> ''
          AND deleted_at IS NULL
        ORDER BY created_at ASC
    """)
    ids_pendientes = [row[0] for row in cur.fetchall()]
    log(f"IDs a procesar: {len(ids_pendientes)}")

    procesadas = 0
    fallidas = 0
    inicio = time.time()

    for rid in ids_pendientes:
        cur.execute(
            "SELECT texto_completo FROM resoluciones_urcdp WHERE id = %s",
            (rid,),
        )
        row = cur.fetchone()
        if row is None:
            fallidas += 1
            continue
        texto = row[0]

        try:
            emb = obtener_embedding(texto)
            vector_literal = vector_a_literal(emb)
            cur.execute(
                "UPDATE resoluciones_urcdp SET embedding = %s::vector WHERE id = %s",
                (vector_literal, rid),
            )
            conn.commit()
            procesadas += 1
        except Exception as e:
            conn.rollback()
            fallidas += 1
            log(f"ERROR id={rid}: {e}")

        if (procesadas + fallidas) % BATCH_LOG_EVERY == 0:
            elapsed = time.time() - inicio
            avance = procesadas + fallidas
            ritmo = avance / elapsed if elapsed > 0 else 0
            restantes = pendientes - avance
            eta_seg = restantes / ritmo if ritmo > 0 else 0
            log(
                f"Progreso: {avance}/{pendientes} "
                f"(OK={procesadas} FAIL={fallidas}) "
                f"ritmo={ritmo:.2f}/s ETA={eta_seg/60:.1f}min"
            )

    elapsed = time.time() - inicio
    log("=" * 60)
    log(f"FIN. OK={procesadas} FAIL={fallidas} en {elapsed/60:.1f} min")
    if procesadas > 0:
        log(f"Promedio: {elapsed/procesadas:.2f} s/resolución")

    cur.close()
    conn.close()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nInterrumpido por usuario", file=sys.stderr)
        sys.exit(130)
