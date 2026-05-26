#!/usr/bin/env python3
import time, signal, sys, io
from datetime import datetime
import requests
from bs4 import BeautifulSoup
import fitz
from sqlalchemy import create_engine, text

DB_URL = "postgresql://cfo_user:cfo_pass@localhost:5433/cfo_inteligente"
PAUSA = 2

engine = create_engine(DB_URL)
conn = engine.connect()

interrumpido = False
def handler(sig, frame):
    global interrumpido
    interrumpido = True
    print("Ctrl+C, terminando...")
signal.signal(signal.SIGINT, handler)

existe = conn.execute(text("SELECT count(*) FROM information_schema.columns WHERE table_name = 'resoluciones_urcdp' AND column_name = 'rescrapeado'")).scalar()
if not existe:
    conn.execute(text("ALTER TABLE resoluciones_urcdp ADD COLUMN rescrapeado BOOLEAN DEFAULT FALSE"))
    conn.commit()
    print("Columna rescrapeado agregada")

pendientes = conn.execute(text("""
    SELECT id, numero, anio, tipo, fuente_url
    FROM resoluciones_urcdp
    WHERE deleted_at IS NULL
    AND (texto_completo LIKE '%%baseUrl%%' OR texto_completo LIKE '%%currentPath%%')
    AND (rescrapeado IS NULL OR rescrapeado = FALSE)
    AND fuente_url IS NOT NULL AND fuente_url != ''
    ORDER BY anio DESC, numero
""")).fetchall()

total = len(pendientes)
print(f"Pendientes: {total}")
if total == 0:
    print("Nada para re-scrapear")
    sys.exit(0)

exitos = 0
sin_pdf = 0
errores = 0
t0 = time.time()

for i, res in enumerate(pendientes):
    if interrumpido:
        break
    res_id, numero, anio, tipo, url_pagina = res
    print(f"  [{i+1}/{total}] {tipo} {numero} ({anio})...", end=" ")
    try:
        resp = requests.get(url_pagina, timeout=30)
        if resp.status_code != 200:
            errores += 1
            print(f"ERROR HTTP {resp.status_code}")
            continue
        soup = BeautifulSoup(resp.text, "html.parser")
        pdf_url = None
        for a in soup.find_all("a", href=True):
            if ".pdf" in a["href"].lower():
                pdf_url = a["href"]
                if not pdf_url.startswith("http"):
                    pdf_url = "https://www.gub.uy" + pdf_url
                break
        if not pdf_url:
            sin_pdf += 1
            article = soup.select_one("article")
            if article:
                texto_html = article.get_text(separator="\n", strip=True)
                if len(texto_html) > 100:
                    conn.execute(text("UPDATE resoluciones_urcdp SET texto_completo = :t, rescrapeado = TRUE, updated_at = NOW() WHERE id = :id"), {"t": texto_html, "id": res_id})
                    conn.commit()
                    print(f"HTML {len(texto_html)} chars")
                    continue
            conn.execute(text("UPDATE resoluciones_urcdp SET rescrapeado = TRUE WHERE id = :id"), {"id": res_id})
            conn.commit()
            print("SIN PDF")
            continue
        pdf_resp = requests.get(pdf_url, timeout=60)
        if pdf_resp.status_code != 200:
            errores += 1
            print(f"ERROR PDF {pdf_resp.status_code}")
            continue
        doc = fitz.open(stream=pdf_resp.content, filetype="pdf")
        texto = ""
        for page in doc:
            texto += page.get_text()
        doc.close()
        if len(texto.strip()) < 50:
            errores += 1
            print(f"PDF vacio")
            continue
        conn.execute(text("UPDATE resoluciones_urcdp SET texto_completo = :t, rescrapeado = TRUE, clasificado_por_ia = FALSE, updated_at = NOW() WHERE id = :id"), {"t": texto.strip(), "id": res_id})
        conn.commit()
        exitos += 1
        print(f"OK {len(texto.strip()):,} chars")
    except Exception as e:
        errores += 1
        print(f"ERROR {str(e)[:60]}")
    time.sleep(PAUSA)
    if (i+1) % 50 == 0:
        elapsed = time.time() - t0
        remaining = elapsed/(i+1) * (total-i-1)
        print(f"  --- {i+1}/{total} ({(i+1)*100//total}%%) | OK:{exitos} Err:{errores} NoPDF:{sin_pdf} | Resta:{remaining/60:.0f}min ---")

elapsed = time.time() - t0
print(f"\nRESUMEN: OK:{exitos} SinPDF:{sin_pdf} Errores:{errores} Tiempo:{elapsed/60:.1f}min")
if interrumpido:
    print("Interrumpido - ejecutar de nuevo para continuar")
print("Despues ejecutar: python3 clasificar_urcdp.py")
conn.close()
engine.dispose()
