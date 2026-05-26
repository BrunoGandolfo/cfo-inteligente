from sqlalchemy import create_engine, text
engine = create_engine("postgresql://cfo_user:cfo_pass@localhost:5433/cfo_inteligente")
conn = engine.connect()
r = conn.execute(text("SELECT numero, anio, tipo, subtipo, texto_completo FROM resoluciones_urcdp WHERE numero = '8/024' AND anio = 2024")).fetchone()
if r:
    print(f"{'='*80}")
    print(f"  {r[2]} {r[0]} (Año {r[1]}) | Subtipo: {r[3]}")
    print(f"{'='*80}\n")
    print(r[4])
else:
    r = conn.execute(text("SELECT numero, anio, tipo, subtipo, texto_completo FROM resoluciones_urcdp WHERE numero LIKE '%8%024%' AND anio = 2024")).fetchone()
    if r:
        print(f"{'='*80}")
        print(f"  {r[2]} {r[0]} (Año {r[1]}) | Subtipo: {r[3]}")
        print(f"{'='*80}\n")
        print(r[4])
    else:
        print("No encontrada. Buscando similares...")
        rows = conn.execute(text("SELECT numero, anio, tipo, LEFT(texto_completo, 100) FROM resoluciones_urcdp WHERE anio = 2024 AND texto_completo ILIKE '%Mercurius%'")).fetchall()
        for x in rows:
            print(f"  {x[2]} {x[0]} ({x[1]}): {x[3]}")
conn.close(); engine.dispose()
