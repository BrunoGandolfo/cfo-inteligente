import time, json, requests
from sqlalchemy import create_engine, text

engine = create_engine("postgresql://cfo_user:cfo_pass@localhost:5433/cfo_inteligente")
conn = engine.connect()

# Tomar 3 resoluciones de distinto largo
muestras = conn.execute(text("""
    SELECT id, numero, anio, tipo, texto_completo, LENGTH(texto_completo) as largo
    FROM resoluciones_urcdp 
    WHERE deleted_at IS NULL AND texto_completo IS NOT NULL
    ORDER BY LENGTH(texto_completo) ASC
""")).fetchall()

# Una corta, una media, una larga
indices = [0, len(muestras)//2, len(muestras)-1]

for idx in indices:
    m = muestras[idx]
    print(f"\n{'='*60}")
    print(f"  {m[3]} {m[1]} ({m[2]}) | {m[5]:,} caracteres")
    print(f"{'='*60}")
    
    # Limitar a 4000 chars para no desbordar contexto
    texto = m[4][:4000]
    
    prompt = f"""Lee esta resolución de la URCDP de Uruguay y respondé SOLO con un JSON válido, sin explicaciones ni texto adicional:

{{"organismo_denunciado": "nombre de la empresa o persona denunciada, o null si no hay",
"tema": "tema principal (ej: cobranza, videovigilancia, consentimiento, datos sensibles, transferencia internacional, clearing, salud, telecomunicaciones, marketing, otro)",
"resultado": "resultado exacto (ej: sanción - multa X UR, apercibimiento, absolución, archivo, desistimiento, vista al denunciado)",
"normas_citadas": ["art X ley Y", ...]}}

Texto de la resolución:
{texto}"""

    inicio = time.time()
    resp = requests.post("http://localhost:11434/api/generate", json={
        "model": "qwen3:32b",
        "prompt": prompt,
        "stream": False
    })
    duracion = time.time() - inicio
    
    try:
        respuesta = resp.json().get("response", "ERROR")
        print(f"\n  Tiempo: {duracion:.1f} segundos")
        print(f"  Respuesta:\n  {respuesta[:500]}")
    except:
        print(f"  ERROR al parsear respuesta")

# Estimación
print(f"\n{'='*60}")
print(f"  Con {len(muestras)} resoluciones y ~{duracion:.0f}s por una:")
horas = len(muestras) * duracion / 3600
print(f"  Estimación total: ~{horas:.1f} horas")
print(f"{'='*60}")

conn.close(); engine.dispose()
