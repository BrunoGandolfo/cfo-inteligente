from sqlalchemy import create_engine, text
engine = create_engine("postgresql://cfo_user:cfo_pass@localhost:5433/cfo_inteligente")
conn = engine.connect()
rows = conn.execute(text("""
    SELECT numero, anio, LENGTH(texto_completo) as largo
    FROM resoluciones_urcdp 
    WHERE deleted_at IS NULL AND texto_completo IS NOT NULL
    ORDER BY LENGTH(texto_completo) DESC
    LIMIT 10
""")).fetchall()
print("Las 10 resoluciones mas largas:")
for r in rows:
    chars = r[2]
    tokens_aprox = chars // 3
    print(f"  {r[0]:15s} ({r[1]}) | {chars:>8,} chars | ~{tokens_aprox:>6,} tokens")

# Distribución
rangos = conn.execute(text("""
    SELECT 
        count(*) FILTER (WHERE LENGTH(texto_completo) < 2000) as cortas,
        count(*) FILTER (WHERE LENGTH(texto_completo) BETWEEN 2000 AND 5000) as medianas,
        count(*) FILTER (WHERE LENGTH(texto_completo) BETWEEN 5001 AND 15000) as largas,
        count(*) FILTER (WHERE LENGTH(texto_completo) BETWEEN 15001 AND 30000) as muy_largas,
        count(*) FILTER (WHERE LENGTH(texto_completo) > 30000) as enormes
    FROM resoluciones_urcdp WHERE deleted_at IS NULL AND texto_completo IS NOT NULL
""")).fetchone()
print(f"\nDistribucion:")
print(f"  < 2K chars:      {rangos[0]:>5} resoluciones")
print(f"  2K - 5K chars:   {rangos[1]:>5}")
print(f"  5K - 15K chars:  {rangos[2]:>5}")
print(f"  15K - 30K chars: {rangos[3]:>5}")
print(f"  > 30K chars:     {rangos[4]:>5}")
conn.close(); engine.dispose()
