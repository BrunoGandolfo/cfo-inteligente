#!/usr/bin/env python3
from datetime import datetime
DB_URL = "postgresql://cfo_user:cfo_pass@localhost:5433/cfo_inteligente"
try:
    from sqlalchemy import create_engine, text
except ImportError:
    print("pip install sqlalchemy psycopg2-binary"); exit(1)
try:
    engine = create_engine(DB_URL); conn = engine.connect()
except Exception as e:
    print(f"No se pudo conectar: {e}"); exit(1)

def qs(sql):
    try:
        r = conn.execute(text(sql)); v = r.scalar(); return v if v is not None else 0
    except: return "ERROR"

def qr(sql):
    try: return conn.execute(text(sql)).fetchall()
    except: return []

print(f"\n{'='*70}\n  DIAGNOSTICO CORPUS JURIDICO - {datetime.now().strftime('%Y-%m-%d %H:%M')}\n{'='*70}")

# Todas las tablas
print(f"\n--- TODAS LAS TABLAS ---")
tablas = qr("SELECT table_name FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE' ORDER BY table_name")
for t in tablas:
    c = qs(f"SELECT count(*) FROM \"{t[0]}\"")
    print(f"  {t[0]:40s} {c:>10}")

# Sentencias
print(f"\n--- SENTENCIAS BJN ---")
total = qs("SELECT count(*) FROM sentencias")
con_txt = qs("SELECT count(*) FROM sentencias WHERE texto_completo IS NOT NULL AND texto_completo != ''")
sin_txt = qs("SELECT count(*) FROM sentencias WHERE texto_completo IS NULL OR texto_completo = ''")
deleted = qs("SELECT count(*) FROM sentencias WHERE deleted_at IS NOT NULL")
pct = (con_txt/total*100) if total > 0 else 0
print(f"  Total:          {total:,}")
print(f"  Con texto:      {con_txt:,} ({pct:.1f}%)")
print(f"  Sin texto:      {sin_txt:,}")
print(f"  Deleted:        {deleted:,}")
avg = qs("SELECT ROUND(AVG(LENGTH(texto_completo))) FROM sentencias WHERE texto_completo IS NOT NULL AND texto_completo != ''")
print(f"  Largo promedio: {avg:,} chars")

print(f"\n  Por anio (top 15):")
rows = qr("SELECT COALESCE(EXTRACT(YEAR FROM fecha)::INT,0) as a, count(*) as t, count(*) FILTER(WHERE texto_completo IS NOT NULL AND texto_completo!='') as c FROM sentencias WHERE deleted_at IS NULL GROUP BY 1 ORDER BY 1 DESC LIMIT 15")
for r in rows:
    a = r[0] if r[0]!=0 else "S/D"
    p = (r[2]/r[1]*100) if r[1]>0 else 0
    print(f"    {a:>6}  total:{r[1]:>7,}  con_texto:{r[2]:>7,}  ({p:.0f}%)")

dp = qs("SELECT count(*) FROM sentencias WHERE deleted_at IS NULL AND (texto_completo ILIKE '%datos personales%' OR texto_completo ILIKE '%habeas data%' OR texto_completo ILIKE '%18.331%' OR texto_completo ILIKE '%URCDP%')")
print(f"\n  Relacionadas datos personales: ~{dp:,}")

# Leyes
print(f"\n--- LEYES IMPO ---")
tl = qs("SELECT count(*) FROM leyes")
cl = qs("SELECT count(*) FROM leyes WHERE texto_completo IS NOT NULL AND texto_completo != ''")
pl = (cl/tl*100) if tl>0 else 0
print(f"  Total:     {tl:,}")
print(f"  Con texto: {cl:,} ({pl:.1f}%)")

# Normas
print(f"\n--- NORMAS ---")
for tabla in ['normas','normas_articulos','normas_relaciones','ley_aliases']:
    e = qs(f"SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_name='{tabla}'")
    if e:
        c = qs(f"SELECT count(*) FROM {tabla}")
        print(f"  {tabla:30s} {c:>10,}")
    else:
        print(f"  {tabla:30s} NO EXISTE")

# URCDP
print(f"\n--- RESOLUCIONES URCDP ---")
ue = qs("SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_name='resoluciones_urcdp'")
if ue:
    tu = qs("SELECT count(*) FROM resoluciones_urcdp WHERE deleted_at IS NULL")
    print(f"  Total activas: {tu:,}")
    for campo, label in [("numero","Numero"),("anio","Anio"),("fecha","Fecha"),("tipo","Tipo"),("subtipo","Subtipo"),("organismo_denunciado","Org.denunciado"),("tema","Tema"),("resultado","Resultado"),("texto_completo","Texto")]:
        f = qs(f"SELECT count(*) FROM resoluciones_urcdp WHERE deleted_at IS NULL AND {campo} IS NOT NULL AND CAST({campo} AS TEXT) != ''")
        p = (f/tu*100) if tu>0 else 0
        s = "OK" if p>90 else ("!!" if p>50 else "XX")
        print(f"    [{s}] {label:20s} {f:>6,}/{tu:,} ({p:.0f}%)")
    print(f"\n  Por tipo:")
    for r in qr("SELECT COALESCE(tipo,'NULL'), count(*) FROM resoluciones_urcdp WHERE deleted_at IS NULL GROUP BY 1 ORDER BY 2 DESC"):
        print(f"    {r[0]:20s} {r[1]:,}")
    print(f"\n  Por anio:")
    for r in qr("SELECT COALESCE(anio,0), count(*) FROM resoluciones_urcdp WHERE deleted_at IS NULL GROUP BY 1 ORDER BY 1 DESC LIMIT 20"):
        a = r[0] if r[0]!=0 else "S/D"
        print(f"    {a:>6}  {r[1]:>6,}")
else:
    print(f"  NO EXISTE")

# Doctrina
print(f"\n--- DOCTRINA ---")
de = qs("SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_name='doctrina'")
if de:
    td = qs("SELECT count(*) FROM doctrina")
    cd = qs("SELECT count(*) FROM doctrina WHERE texto_completo IS NOT NULL AND texto_completo != ''")
    print(f"  Total:     {td:,}")
    print(f"  Con texto: {cd:,}")
else:
    print(f"  NO EXISTE")

# AGESIC
print(f"\n--- AGESIC ---")
at = qr("SELECT table_name FROM information_schema.tables WHERE table_schema='public' AND (table_name ILIKE '%agesic%' OR table_name ILIKE '%registro_judicial%') ORDER BY table_name")
if at:
    for t in at:
        c = qs(f"SELECT count(*) FROM \"{t[0]}\"")
        print(f"  {t[0]:40s} {c:>10,}")
        cols = qr(f"SELECT column_name, data_type FROM information_schema.columns WHERE table_name='{t[0]}' AND table_schema='public' ORDER BY ordinal_position")
        for c2 in cols:
            print(f"    - {c2[0]:30s} {c2[1]}")
else:
    print(f"  NO hay tablas AGESIC en BD")
    print(f"  (442K registros descargados, pendiente cargar)")

# pgvector
print(f"\n--- PGVECTOR ---")
pv = qs("SELECT count(*) FROM pg_extension WHERE extname='vector'")
print(f"  Instalado: {'SI' if pv else 'NO'}")

# Tamano
print(f"\n--- TAMANO EN DISCO ---")
for tabla in ['sentencias','leyes','normas','normas_articulos','normas_relaciones','resoluciones_urcdp','doctrina']:
    e = qs(f"SELECT count(*) FROM information_schema.tables WHERE table_schema='public' AND table_name='{tabla}'")
    if e:
        s = qs(f"SELECT pg_size_pretty(pg_total_relation_size('{tabla}'))")
        print(f"  {tabla:30s} {s}")
total_db = qs("SELECT pg_size_pretty(pg_database_size(current_database()))")
print(f"  {'TOTAL BD':30s} {total_db}")

# Alembic
print(f"\n--- ALEMBIC ---")
av = qs("SELECT version_num FROM alembic_version")
print(f"  Version: {av}")

print(f"\n{'='*70}\n  Diagnostico completado.\n{'='*70}")
conn.close(); engine.dispose()
