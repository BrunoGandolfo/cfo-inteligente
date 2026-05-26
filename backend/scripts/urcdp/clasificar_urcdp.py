#!/usr/bin/env python3
"""
CLASIFICADOR MASIVO DE RESOLUCIONES URCDP
Usa Qwen3:32b local (Ollama) para extraer metadata estructurada.
Manda el texto COMPLETO de cada resolución — no corta nada.
Guarda progreso en BD y puede resumirse si se interrumpe.

Ejecutar: python3 clasificar_urcdp.py
Detener:  Ctrl+C (guarda progreso hasta ese punto)
"""
import json, time, sys, re, signal
from datetime import datetime
import requests
from sqlalchemy import create_engine, text

# ═══════════════════════════════════════════════════════════════
# CONFIGURACIÓN
# ═══════════════════════════════════════════════════════════════
DB_URL = "postgresql://cfo_user:cfo_pass@localhost:5433/cfo_inteligente"
OLLAMA_URL = "http://localhost:11434/api/generate"
MODELO = "qwen3:32b"
LOG_FILE = "clasificacion_urcdp_log.txt"

# ═══════════════════════════════════════════════════════════════
# PROMPT — instrucción para Qwen
# ═══════════════════════════════════════════════════════════════
PROMPT_TEMPLATE = """Sos un abogado uruguayo especialista en protección de datos personales. 
Leé esta resolución completa de la URCDP (Unidad Reguladora y de Control de Datos Personales de Uruguay) y extraé la información estructurada.

Respondé ÚNICAMENTE con un JSON válido. Sin explicaciones, sin markdown, sin texto antes ni después del JSON.

El JSON debe tener exactamente estos campos:

{{
  "organismo_denunciado": "nombre completo de la empresa, organismo o persona denunciada. Si no hay denuncia (ej: es una consulta o dictamen general), poné null",
  "tema": "UNO de estos valores: cobranza, videovigilancia, consentimiento, datos_sensibles, transferencia_internacional, clearing, salud, telecomunicaciones, marketing, laboral, financiero, educacion, seguridad_publica, otro",
  "tema_detalle": "descripción breve del tema específico, máximo 100 caracteres",
  "resultado": "UNO de estos valores: sancion_multa, sancion_apercibimiento, sancion_suspension, sancion_clausura, absolucion, archivo, desistimiento, vista_previa, observacion, derivacion, otro",
  "resultado_detalle": "detalle del resultado, ej: multa de 50.000 UR, o motivo del archivo. Máximo 100 chars",
  "normas_citadas": ["lista de normas citadas, ej: art 9 ley 18.331, art 37 decreto 414/009"]
}}

REGLAS:
- Si no hay denunciado (ej: dictamen de oficio), organismo_denunciado = null
- Si no se puede determinar el resultado, resultado = "otro" y explicá en resultado_detalle
- En normas_citadas incluí SOLO las que se mencionan explícitamente en el texto
- NO inventes información que no esté en el texto

RESOLUCIÓN COMPLETA:
{texto}"""

# ═══════════════════════════════════════════════════════════════
# CONEXIÓN
# ═══════════════════════════════════════════════════════════════
engine = create_engine(DB_URL)
conn = engine.connect()

# Verificar Ollama
try:
    r = requests.get("http://localhost:11434/api/tags", timeout=5)
    modelos = [m["name"] for m in r.json().get("models", [])]
    if MODELO not in modelos:
        print(f"ERROR: Modelo {MODELO} no encontrado. Disponibles: {modelos}")
        sys.exit(1)
    print(f"✅ Ollama activo, modelo {MODELO} disponible")
except:
    print("ERROR: Ollama no responde en localhost:11434")
    sys.exit(1)

# ═══════════════════════════════════════════════════════════════
# LOG
# ═══════════════════════════════════════════════════════════════
log = open(LOG_FILE, "a", encoding="utf-8")
def escribir_log(msg):
    linea = f"[{datetime.now().strftime('%H:%M:%S')}] {msg}"
    log.write(linea + "\n")
    log.flush()
    print(linea)

# ═══════════════════════════════════════════════════════════════
# MANEJO DE INTERRUPCIÓN (Ctrl+C)
# ═══════════════════════════════════════════════════════════════
interrumpido = False
def handler_sigint(sig, frame):
    global interrumpido
    interrumpido = True
    escribir_log("⚠️  Ctrl+C detectado — terminando después de la resolución actual...")
signal.signal(signal.SIGINT, handler_sigint)

# ═══════════════════════════════════════════════════════════════
# FUNCIONES
# ═══════════════════════════════════════════════════════════════
def limpiar_json(respuesta):
    """Extrae JSON válido de la respuesta de Qwen, limpiando markdown y basura."""
    # Quitar bloques ```json ... ```
    respuesta = re.sub(r'```json\s*', '', respuesta)
    respuesta = re.sub(r'```\s*', '', respuesta)
    respuesta = respuesta.strip()
    
    # Buscar el JSON (primer { hasta último })
    inicio = respuesta.find('{')
    fin = respuesta.rfind('}')
    if inicio == -1 or fin == -1:
        return None
    
    json_str = respuesta[inicio:fin+1]
    
    try:
        return json.loads(json_str)
    except json.JSONDecodeError:
        # Intentar arreglar comillas simples
        json_str = json_str.replace("'", '"')
        try:
            return json.loads(json_str)
        except:
            return None

def clasificar_con_qwen(texto_completo):
    """Envía el texto completo a Qwen y devuelve el JSON clasificado."""
    prompt = PROMPT_TEMPLATE.format(texto=texto_completo)
    
    try:
        resp = requests.post(OLLAMA_URL, json={
            "model": MODELO,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0.1,
                "num_predict": 1024
            }
        }, timeout=120)
        
        if resp.status_code != 200:
            return None, f"HTTP {resp.status_code}"
        
        respuesta_raw = resp.json().get("response", "")
        datos = limpiar_json(respuesta_raw)
        
        if datos is None:
            return None, f"JSON inválido: {respuesta_raw[:200]}"
        
        return datos, None
        
    except requests.Timeout:
        return None, "Timeout (120s)"
    except Exception as e:
        return None, str(e)

TEMAS_VALIDOS = {
    "cobranza", "videovigilancia", "consentimiento", "datos_sensibles",
    "transferencia_internacional", "clearing", "salud", "telecomunicaciones",
    "marketing", "laboral", "financiero", "educacion", "seguridad_publica", "otro"
}

RESULTADOS_VALIDOS = {
    "sancion_multa", "sancion_apercibimiento", "sancion_suspension",
    "sancion_clausura", "absolucion", "archivo", "desistimiento",
    "vista_previa", "observacion", "derivacion", "otro"
}

def validar_datos(datos):
    """Valida que los campos tengan valores aceptables."""
    if not isinstance(datos, dict):
        return False, "No es un diccionario"
    
    tema = datos.get("tema", "")
    if tema and tema not in TEMAS_VALIDOS:
        datos["tema"] = "otro"
    
    resultado = datos.get("resultado", "")
    if resultado and resultado not in RESULTADOS_VALIDOS:
        datos["resultado"] = "otro"
    
    # Truncar campos largos
    for campo in ["tema_detalle", "resultado_detalle", "organismo_denunciado"]:
        val = datos.get(campo)
        if val and isinstance(val, str) and len(val) > 300:
            datos[campo] = val[:297] + "..."
    
    return True, datos

# ═══════════════════════════════════════════════════════════════
# AGREGAR COLUMNAS SI NO EXISTEN
# ═══════════════════════════════════════════════════════════════
nuevas_columnas = {
    "tema_detalle": "VARCHAR(300)",
    "resultado_detalle": "VARCHAR(300)",
    "normas_citadas": "TEXT",
    "clasificado_por_ia": "BOOLEAN DEFAULT FALSE",
    "clasificado_at": "TIMESTAMP",
}

for col, tipo in nuevas_columnas.items():
    existe = conn.execute(text(f"""
        SELECT count(*) FROM information_schema.columns 
        WHERE table_name = 'resoluciones_urcdp' AND column_name = '{col}'
    """)).scalar()
    if not existe:
        conn.execute(text(f"ALTER TABLE resoluciones_urcdp ADD COLUMN {col} {tipo}"))
        conn.commit()
        escribir_log(f"  Columna '{col}' agregada a resoluciones_urcdp")

# ═══════════════════════════════════════════════════════════════
# OBTENER RESOLUCIONES PENDIENTES
# ═══════════════════════════════════════════════════════════════
pendientes = conn.execute(text("""
    SELECT id, numero, anio, tipo, texto_completo, LENGTH(texto_completo) as largo
    FROM resoluciones_urcdp 
    WHERE deleted_at IS NULL 
    AND (clasificado_por_ia IS NULL OR clasificado_por_ia = FALSE)
    ORDER BY anio DESC, numero
""")).fetchall()

total = len(pendientes)
ya_clasificadas = conn.execute(text("""
    SELECT count(*) FROM resoluciones_urcdp 
    WHERE deleted_at IS NULL AND clasificado_por_ia = TRUE
""")).scalar()

escribir_log(f"")
escribir_log(f"{'='*60}")
escribir_log(f"  CLASIFICACIÓN MASIVA URCDP")
escribir_log(f"  Pendientes: {total} | Ya clasificadas: {ya_clasificadas}")
escribir_log(f"  Modelo: {MODELO} | Inicio: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
escribir_log(f"{'='*60}")

if total == 0:
    escribir_log("✅ Todas las resoluciones ya están clasificadas!")
    sys.exit(0)

# ═══════════════════════════════════════════════════════════════
# PROCESAR
# ═══════════════════════════════════════════════════════════════
exitos = 0
errores = 0
tiempo_inicio = time.time()

for i, res in enumerate(pendientes):
    if interrumpido:
        break
    
    res_id = res[0]
    numero = res[1]
    anio = res[2]
    tipo = res[3]
    texto = res[4]
    largo = res[5]
    
    escribir_log(f"  [{i+1}/{total}] {tipo} {numero} ({anio}) | {largo:,} chars...")
    
    t0 = time.time()
    datos, error = clasificar_con_qwen(texto)
    duracion = time.time() - t0
    
    if error:
        errores += 1
        escribir_log(f"    ❌ Error ({duracion:.1f}s): {error}")
        continue
    
    ok, datos = validar_datos(datos)
    if not ok:
        errores += 1
        escribir_log(f"    ❌ Validación falló: {datos}")
        continue
    
    # Guardar en BD
    normas_json = json.dumps(datos.get("normas_citadas", []), ensure_ascii=False)
    
    try:
        conn.execute(text("""
            UPDATE resoluciones_urcdp SET
                organismo_denunciado = :org,
                tema = :tema,
                subtipo = COALESCE(:subtipo, subtipo),
                resultado = :resultado,
                tema_detalle = :tema_detalle,
                resultado_detalle = :resultado_detalle,
                normas_citadas = :normas,
                clasificado_por_ia = TRUE,
                clasificado_at = NOW(),
                updated_at = NOW()
            WHERE id = :id
        """), {
            "org": datos.get("organismo_denunciado"),
            "tema": datos.get("tema", "otro"),
            "subtipo": datos.get("subtipo"),
            "resultado": datos.get("resultado", "otro"),
            "tema_detalle": datos.get("tema_detalle"),
            "resultado_detalle": datos.get("resultado_detalle"),
            "normas": normas_json,
            "id": res_id
        })
        conn.commit()
        exitos += 1
        
        org = datos.get("organismo_denunciado", "-") or "-"
        tema = datos.get("tema", "-")
        resultado = datos.get("resultado", "-")
        escribir_log(f"    ✅ ({duracion:.1f}s) | {tema} | {resultado} | {org[:40]}")
        
    except Exception as e:
        errores += 1
        conn.rollback()
        escribir_log(f"    ❌ Error BD: {e}")
    
    # Progreso cada 50
    if (i + 1) % 50 == 0:
        transcurrido = time.time() - tiempo_inicio
        promedio = transcurrido / (i + 1)
        restante = promedio * (total - i - 1)
        escribir_log(f"")
        escribir_log(f"  --- PROGRESO: {i+1}/{total} ({(i+1)/total*100:.0f}%) ---")
        escribir_log(f"  Éxitos: {exitos} | Errores: {errores}")
        escribir_log(f"  Promedio: {promedio:.1f}s/resolución")
        escribir_log(f"  Tiempo restante estimado: {restante/3600:.1f} horas")
        escribir_log(f"")

# ═══════════════════════════════════════════════════════════════
# RESUMEN FINAL
# ═══════════════════════════════════════════════════════════════
transcurrido_total = time.time() - tiempo_inicio

escribir_log(f"")
escribir_log(f"{'='*60}")
escribir_log(f"  RESUMEN FINAL")
escribir_log(f"{'='*60}")
escribir_log(f"  Procesadas:  {exitos + errores} / {total}")
escribir_log(f"  Éxitos:      {exitos}")
escribir_log(f"  Errores:     {errores}")
escribir_log(f"  Tiempo:      {transcurrido_total/3600:.1f} horas ({transcurrido_total:.0f} segundos)")
if exitos > 0:
    escribir_log(f"  Promedio:    {transcurrido_total/(exitos+errores):.1f}s por resolución")
if interrumpido:
    escribir_log(f"  ⚠️  Interrumpido por Ctrl+C — ejecutar de nuevo para continuar")
escribir_log(f"  Log guardado en: {LOG_FILE}")
escribir_log(f"{'='*60}")

log.close()
conn.close()
engine.dispose()
