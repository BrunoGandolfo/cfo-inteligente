#!/usr/bin/env python3
"""Verificación real: qué HAY concretamente en URCDP y sentencias de datos personales"""
from sqlalchemy import create_engine, text
engine = create_engine("postgresql://cfo_user:cfo_pass@localhost:5433/cfo_inteligente")
conn = engine.connect()

def qr(sql):
    return conn.execute(text(sql)).fetchall()

def qs(sql):
    r = conn.execute(text(sql)).scalar()
    return r if r is not None else 0

print("="*80)
print("  VERIFICACIÓN REAL — ¿QUÉ HAY EN LA BD?")
print("="*80)

# ══════════════════════════════════════════════════════════
# 1. RESOLUCIONES URCDP — MUESTRAS REALES
# ══════════════════════════════════════════════════════════
print("\n" + "─"*80)
print("  1. RESOLUCIONES URCDP — 10 MUESTRAS ALEATORIAS DEL TEXTO REAL")
print("─"*80)

muestras = qr("""
    SELECT numero, anio, tipo, subtipo, 
           LEFT(texto_completo, 300) as extracto,
           LENGTH(texto_completo) as largo
    FROM resoluciones_urcdp 
    WHERE deleted_at IS NULL AND texto_completo IS NOT NULL
    ORDER BY RANDOM()
    LIMIT 10
""")
for i, m in enumerate(muestras, 1):
    print(f"\n  [{i}] {m[2]} {m[0]} (año {m[1]}) | subtipo: {m[3]} | {m[5]:,} chars")
    print(f"  Extracto: {m[4][:250]}...")

# ══════════════════════════════════════════════════════════
# 2. RESOLUCIONES URCDP — ¿DE QUÉ TRATAN?
# ══════════════════════════════════════════════════════════
print("\n" + "─"*80)
print("  2. RESOLUCIONES URCDP — BÚSQUEDA POR TEMAS EN TEXTO")
print("─"*80)

temas = [
    ("Cobranza / deudas", "texto_completo ILIKE '%cobranza%' OR texto_completo ILIKE '%deuda%' OR texto_completo ILIKE '%acreedor%'"),
    ("Videovigilancia / cámaras", "texto_completo ILIKE '%videovigilancia%' OR texto_completo ILIKE '%cámara%' OR texto_completo ILIKE '%CCTV%'"),
    ("Habeas data", "texto_completo ILIKE '%habeas data%'"),
    ("Consentimiento", "texto_completo ILIKE '%consentimiento%'"),
    ("Datos sensibles", "texto_completo ILIKE '%datos sensibles%'"),
    ("Sanción / multa", "texto_completo ILIKE '%sanción%' OR texto_completo ILIKE '%sancion%' OR texto_completo ILIKE '%multa%'"),
    ("Denuncia", "texto_completo ILIKE '%denuncia%'"),
    ("Ley 18.331", "texto_completo ILIKE '%18.331%' OR texto_completo ILIKE '%18331%'"),
    ("Ley 17.838", "texto_completo ILIKE '%17.838%' OR texto_completo ILIKE '%17838%'"),
    ("Transferencia internacional", "texto_completo ILIKE '%transferencia internacional%'"),
    ("Base de datos", "texto_completo ILIKE '%base de datos%'"),
    ("Clearing / informes comerciales", "texto_completo ILIKE '%clearing%' OR texto_completo ILIKE '%informe comercial%' OR texto_completo ILIKE '%Equifax%'"),
    ("Telecomunicaciones", "texto_completo ILIKE '%Antel%' OR texto_completo ILIKE '%Movistar%' OR texto_completo ILIKE '%Claro%'"),
    ("Salud / datos médicos", "texto_completo ILIKE '%salud%' OR texto_completo ILIKE '%médic%' OR texto_completo ILIKE '%clinic%'"),
]

for tema, where in temas:
    c = qs(f"SELECT count(*) FROM resoluciones_urcdp WHERE deleted_at IS NULL AND ({where})")
    barra = "█" * min(c // 5, 40)
    print(f"  {tema:40s} {c:>5} {barra}")

# ══════════════════════════════════════════════════════════
# 3. RESOLUCIONES URCDP — EJEMPLOS POR TEMA
# ══════════════════════════════════════════════════════════
print("\n" + "─"*80)
print("  3. EJEMPLOS CONCRETOS DE RESOLUCIONES SOBRE COBRANZA")
print("─"*80)

cobranza = qr("""
    SELECT numero, anio, tipo, LEFT(texto_completo, 200) as extracto
    FROM resoluciones_urcdp 
    WHERE deleted_at IS NULL 
    AND (texto_completo ILIKE '%cobranza%' OR texto_completo ILIKE '%deuda%')
    ORDER BY anio DESC
    LIMIT 5
""")
for m in cobranza:
    print(f"\n  {m[2]} {m[0]} ({m[1]})")
    print(f"  {m[3]}...")

print("\n" + "─"*80)
print("  4. EJEMPLOS CONCRETOS DE RESOLUCIONES SOBRE HABEAS DATA")
print("─"*80)

hd = qr("""
    SELECT numero, anio, tipo, LEFT(texto_completo, 200) as extracto
    FROM resoluciones_urcdp 
    WHERE deleted_at IS NULL 
    AND texto_completo ILIKE '%habeas data%'
    ORDER BY anio DESC
    LIMIT 5
""")
if hd:
    for m in hd:
        print(f"\n  {m[2]} {m[0]} ({m[1]})")
        print(f"  {m[3]}...")
else:
    print("  No se encontraron resoluciones URCDP que mencionen 'habeas data'")

# ══════════════════════════════════════════════════════════
# 4. SENTENCIAS BJN — HABEAS DATA Y DATOS PERSONALES
# ══════════════════════════════════════════════════════════
print("\n" + "─"*80)
print("  5. SENTENCIAS BJN — BÚSQUEDA DETALLADA")
print("─"*80)

filtros_sent = [
    ("'habeas data' (exacto)", "texto_completo ILIKE '%habeas data%'"),
    ("'datos personales' (exacto)", "texto_completo ILIKE '%datos personales%'"),
    ("Ley 18.331", "texto_completo ILIKE '%18.331%' OR texto_completo ILIKE '%18331%'"),
    ("Ley 17.838", "texto_completo ILIKE '%17.838%' OR texto_completo ILIKE '%17838%'"),
    ("'URCDP'", "texto_completo ILIKE '%URCDP%'"),
    ("'Unidad Reguladora'", "texto_completo ILIKE '%Unidad Reguladora%'"),
    ("'protección de datos'", "texto_completo ILIKE '%protección de datos%' OR texto_completo ILIKE '%proteccion de datos%'"),
    ("'clearing'", "texto_completo ILIKE '%clearing%'"),
    ("'Equifax'", "texto_completo ILIKE '%Equifax%'"),
    ("'base de datos' + 'personales'", "texto_completo ILIKE '%base de datos%' AND texto_completo ILIKE '%personales%'"),
]

for tema, where in filtros_sent:
    c = qs(f"SELECT count(*) FROM sentencias WHERE deleted_at IS NULL AND texto_completo IS NOT NULL AND ({where})")
    barra = "█" * min(c // 3, 40)
    print(f"  {tema:40s} {c:>5} {barra}")

# Combinación estricta (las que REALMENTE son de datos personales)
estricto = qs("""
    SELECT count(*) FROM sentencias 
    WHERE deleted_at IS NULL AND texto_completo IS NOT NULL
    AND (
        texto_completo ILIKE '%habeas data%'
        OR (texto_completo ILIKE '%datos personales%' AND (
            texto_completo ILIKE '%18.331%' OR texto_completo ILIKE '%18331%'
            OR texto_completo ILIKE '%URCDP%'
            OR texto_completo ILIKE '%Unidad Reguladora%'
            OR texto_completo ILIKE '%habeas data%'
            OR texto_completo ILIKE '%protección de datos%'
            OR texto_completo ILIKE '%proteccion de datos%'
        ))
    )
""")
print(f"\n  FILTRO ESTRICTO (habeas data O datos personales + ley/URCDP): {estricto}")

# Muestras reales
print("\n" + "─"*80)
print("  6. SENTENCIAS BJN — 5 MUESTRAS REALES SOBRE HABEAS DATA")
print("─"*80)

sent_hd = qr("""
    SELECT fecha, LEFT(texto_completo, 300) as extracto, LENGTH(texto_completo) as largo
    FROM sentencias 
    WHERE deleted_at IS NULL 
    AND texto_completo ILIKE '%habeas data%'
    ORDER BY fecha DESC NULLS LAST
    LIMIT 5
""")
if sent_hd:
    for i, s in enumerate(sent_hd, 1):
        print(f"\n  [{i}] Fecha: {s[0]} | {s[2]:,} chars")
        print(f"  {s[1][:280]}...")
else:
    print("  No se encontraron sentencias con 'habeas data'")

print("\n" + "─"*80)
print("  7. SENTENCIAS BJN — 5 MUESTRAS QUE CITAN LEY 18.331")
print("─"*80)

sent_ley = qr("""
    SELECT fecha, LEFT(texto_completo, 300) as extracto, LENGTH(texto_completo) as largo
    FROM sentencias 
    WHERE deleted_at IS NULL 
    AND (texto_completo ILIKE '%18.331%' OR texto_completo ILIKE '%18331%')
    ORDER BY fecha DESC NULLS LAST
    LIMIT 5
""")
if sent_ley:
    for i, s in enumerate(sent_ley, 1):
        print(f"\n  [{i}] Fecha: {s[0]} | {s[2]:,} chars")
        print(f"  {s[1][:280]}...")
else:
    print("  No se encontraron sentencias que citen Ley 18.331")

# ══════════════════════════════════════════════════════════
# 5. ¿HAY OVERLAP? Sentencias BJN vs Resoluciones URCDP
# ══════════════════════════════════════════════════════════
print("\n" + "─"*80)
print("  8. ¿SON LO MISMO? DIFERENCIA ENTRE TABLAS")
print("─"*80)
print("""
  resoluciones_urcdp = Resoluciones ADMINISTRATIVAS de la URCDP
      (dictámenes, resoluciones del organismo regulador)
      Son decisiones del Poder Ejecutivo, NO sentencias judiciales.
      Ejemplo: "La URCDP resuelve sancionar a empresa X con multa de Y UR"

  sentencias = Sentencias JUDICIALES del Poder Judicial (BJN)
      (fallos de tribunales y juzgados)
      Son decisiones de JUECES, no del regulador.
      Ejemplo: "El tribunal falla haciendo lugar al habeas data contra Z"

  SON FUENTES DIFERENTES que se complementan:
  - Un ciudadano denuncia ante URCDP → resolución administrativa
  - Un ciudadano va a la justicia → sentencia judicial (habeas data)
  - A veces la URCDP sanciona Y la persona también va a la justicia
""")

# Columnas reales de sentencias
print("\n" + "─"*80)
print("  9. ESTRUCTURA REAL DE LA TABLA SENTENCIAS")
print("─"*80)
cols = qr("""
    SELECT column_name, data_type, is_nullable
    FROM information_schema.columns 
    WHERE table_name = 'sentencias' AND table_schema = 'public'
    ORDER BY ordinal_position
""")
for c in cols:
    print(f"  {c[0]:30s} {c[1]:20s} {'NULL' if c[2]=='YES' else 'NOT NULL'}")

print("\n" + "─"*80)
print("  10. ESTRUCTURA REAL DE LA TABLA RESOLUCIONES_URCDP")
print("─"*80)
cols2 = qr("""
    SELECT column_name, data_type, is_nullable
    FROM information_schema.columns 
    WHERE table_name = 'resoluciones_urcdp' AND table_schema = 'public'
    ORDER BY ordinal_position
""")
for c in cols2:
    print(f"  {c[0]:30s} {c[1]:20s} {'NULL' if c[2]=='YES' else 'NOT NULL'}")

print(f"\n{'='*80}")
print("  Verificación completada.")
print(f"{'='*80}")
conn.close(); engine.dispose()
