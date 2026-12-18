"""
Evaluación del texto del CFO AI: prompt narrativo actual vs. v2.1.

Uso (desde backend/, con el venv activado y el .env con la clave de Anthropic):

    python -m scripts.eval_cfo.evaluar

Por cada pregunta de preguntas.py:
1. Consigue los datos UNA vez, con las mismas funciones y en el mismo orden que
   producción (app/api/cfo_streaming.py): informe (orquestador) o SQL
   (generación → validación → post-proceso → ejecución → pre-formato → resumen).
2. Con esos mismos datos redacta tres versiones:
   A = prompt v2.0 (el de producción hoy), sin razonamiento extendido
   B = prompt v2.1, sin razonamiento extendido   → mide solo el prompt
   C = prompt v2.1, con razonamiento adaptativo  → mide además el razonamiento
3. Controla la fidelidad de cada respuesta: toda cifra tiene que estar en los
   datos que recibió (app/services/fidelidad_cifras.py, sin IA).

Deja en eval_resultados/ un HTML para leer (respuestas mezcladas y sin nombre
por pregunta, la clave al final) y un JSON con todo. Solo lee la base: no crea
conversaciones ni toca operaciones. Costo estimado: 2 a 5 dólares.
"""

import html
import json
import random
import time
from datetime import datetime
from pathlib import Path

from anthropic import Anthropic

from app.api.cfo_streaming import _computar_resumen
from app.core.cfo_narrative_prompt import CFO_NARRATIVE_SYSTEM_PROMPT, build_cfo_user_message
from app.core.config import settings
from app.core.constants import CLAUDE_EFFORT, CLAUDE_MAX_TOKENS, CLAUDE_MAX_TOKENS_INFORME, CLAUDE_MODEL
from app.core.database import SessionLocal
from app.services.cfo_ai_service import ejecutar_consulta_cfo
from app.services.fidelidad_cifras import verificar_respuesta
from app.services.informe_orquestador import (
    _formatear_comparativo_para_narrativa,
    _formatear_informe_para_narrativa,
    computar_resumen_informe,
    ejecutar_informe,
    es_pregunta_informe,
)
from app.services.sql_post_processor import SQLPostProcessor
from app.services.sql_post_processor_narrativa import post_procesar_resultado_sql
from app.services.sql_router import generar_sql_inteligente
from app.services.validador_sql import ValidadorSQL
from scripts.eval_cfo.preguntas import PREGUNTAS
from scripts.eval_cfo.prompt_v2_0 import CFO_NARRATIVE_SYSTEM_PROMPT as PROMPT_V2_0

SIN_RAZONAMIENTO = {"type": "between_tools"}  # lo que usa producción hoy
CON_RAZONAMIENTO = {"type": "adaptive"}

VERSIONES = {
    "A": {"nombre": "Prompt actual (v2.0), sin razonamiento — producción hoy", "prompt": PROMPT_V2_0, "thinking": SIN_RAZONAMIENTO},
    "B": {"nombre": "Prompt nuevo (v2.1), sin razonamiento", "prompt": CFO_NARRATIVE_SYSTEM_PROMPT, "thinking": SIN_RAZONAMIENTO},
    "C": {"nombre": "Prompt nuevo (v2.1), con razonamiento", "prompt": CFO_NARRATIVE_SYSTEM_PROMPT, "thinking": CON_RAZONAMIENTO},
}


def obtener_datos(db, pregunta: str) -> dict:
    """Los datos que producción le daría a la narrativa (mismo camino, sin streaming)."""
    if es_pregunta_informe(pregunta):
        informe = ejecutar_informe(db, pregunta)
        if informe is not None:
            texto = (_formatear_comparativo_para_narrativa(informe) if informe.get("tipo") == "informe_comparativo"
                     else _formatear_informe_para_narrativa(informe))
            return {"camino": "informe", "sql": None, "datos": texto,
                    "resumen": computar_resumen_informe(informe), "es_informe": True}

    sql = generar_sql_inteligente(pregunta, contexto=[], db=db)
    if not sql.get("exito"):
        return {"error": f"No se generó SQL: {sql.get('error')}"}
    validacion = ValidadorSQL.validar_sql_antes_ejecutar(pregunta, sql["sql"])
    if not validacion["valido"] and validacion.get("bloqueante"):
        return {"error": f"SQL bloqueado por validación: {validacion['problemas']}"}
    sql_final = SQLPostProcessor.procesar_sql(pregunta, sql["sql"])["sql"]
    resultado = ejecutar_consulta_cfo(db, sql_final)
    if not resultado.get("success"):
        return {"error": f"Error al ejecutar el SQL: {resultado.get('error')}", "sql": sql_final}
    filas = resultado.get("data", [])
    return {"camino": "sql", "sql": sql_final, "datos": post_procesar_resultado_sql(filas, pregunta=pregunta),
            "resumen": _computar_resumen(filas), "es_informe": False}


def redactar(client, version: dict, pregunta: str, datos: dict) -> dict:
    """Una narrativa, midiendo cuánto tarda en empezar a escribir y en total."""
    user_msg = build_cfo_user_message(pregunta=pregunta, financial_data=datos["datos"],
                                      conversation_history=[], resumen_precalculado=datos["resumen"])
    max_tokens = CLAUDE_MAX_TOKENS_INFORME if datos["es_informe"] else CLAUDE_MAX_TOKENS
    if version["thinking"]["type"] == "adaptive":
        max_tokens += 16000  # el razonamiento cuenta dentro de max_tokens
    inicio, primera, partes = time.monotonic(), None, []
    with client.messages.stream(model=CLAUDE_MODEL, thinking=version["thinking"],
                                output_config={"effort": CLAUDE_EFFORT}, max_tokens=max_tokens,
                                system=version["prompt"], messages=[{"role": "user", "content": user_msg}]) as stream:
        for texto in stream.text_stream:
            if primera is None:
                primera = time.monotonic() - inicio
            partes.append(texto)
        final = stream.get_final_message()
    respuesta = "".join(partes)
    fidelidad = verificar_respuesta(respuesta, datos["datos"], datos["resumen"])
    return {
        "respuesta": respuesta,
        "segundos_hasta_primer_texto": round(primera or 0, 1),
        "segundos_total": round(time.monotonic() - inicio, 1),
        "stop_reason": final.stop_reason,
        "tokens_entrada": final.usage.input_tokens,
        "tokens_salida": final.usage.output_tokens,
        "cifras": len(fidelidad.cifras),
        "cifras_no_encontradas": [c.texto for c in fidelidad.no_encontradas],
    }


def _html(resultados: list, inicio: str) -> str:
    esc = html.escape
    filas_resumen, bloques, clave = [], [], []
    for letra, v in VERSIONES.items():
        con = [r["versiones"][letra] for r in resultados if "versiones" in r]
        fieles = sum(1 for x in con if not x["cifras_no_encontradas"])
        prom = lambda k: round(sum(x[k] for x in con) / len(con), 1) if con else 0  # noqa: E731
        filas_resumen.append(f"<tr><td>{letra}</td><td>{esc(v['nombre'])}</td><td>{fieles}/{len(con)}</td>"
                             f"<td>{prom('segundos_hasta_primer_texto')} s</td><td>{prom('segundos_total')} s</td></tr>")
    for n, r in enumerate(resultados, 1):
        if "error" in r:
            bloques.append(f"<section><h2>{n}. {esc(r['pregunta'])}</h2><p class='mal'>{esc(r['error'])}</p></section>")
            continue
        orden = list(VERSIONES)
        random.shuffle(orden)
        clave.append(f"<li>Pregunta {n}: " + ", ".join(f"Respuesta {i} = {l}" for i, l in enumerate(orden, 1)) + "</li>")
        cols = []
        for i, letra in enumerate(orden, 1):
            x = r["versiones"][letra]
            fid = ("<span class='bien'>todas las cifras están en los datos</span>" if not x["cifras_no_encontradas"]
                   else "<span class='mal'>cifras que NO están en los datos: " + esc(", ".join(x["cifras_no_encontradas"])) + "</span>")
            cols.append(f"<div class='col'><h3>Respuesta {i}</h3><p class='meta'>{x['cifras']} cifras · {fid}<br>"
                        f"empieza a escribir a los {x['segundos_hasta_primer_texto']} s · total {x['segundos_total']} s</p>"
                        f"<pre>{esc(x['respuesta'])}</pre></div>")
        datos = esc(str(r["datos"])[:6000])
        bloques.append(f"<section><h2>{n}. {esc(r['pregunta'])}</h2><p class='meta'>Qué mide: {esc(r['mide'])} · camino: {r['camino']}</p>"
                       f"<details><summary>Datos que recibió la IA</summary><pre>{datos}</pre></details>"
                       f"<div class='cols'>{''.join(cols)}</div></section>")
    return f"""<!doctype html><html lang="es"><meta charset="utf-8"><title>Evaluación CFO AI</title>
<style>body{{font:15px/1.5 system-ui;margin:24px;max-width:1500px}}.cols{{display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:14px}}
.col{{border:1px solid #ccc;border-radius:8px;padding:10px}}pre{{white-space:pre-wrap;font:14px/1.5 system-ui}}.meta{{color:#555;font-size:13px}}
.bien{{color:#087a52}}.mal{{color:#c21f3d;font-weight:600}}table{{border-collapse:collapse}}td,th{{border:1px solid #ccc;padding:4px 8px}}section{{margin:28px 0}}</style>
<h1>Evaluación del CFO AI — {inicio}</h1>
<p>En cada pregunta las tres respuestas están <b>mezcladas y sin nombre</b>. Leelas, elegí la mejor y anotá por qué; la clave de cuál es cuál está al final.</p>
<table><tr><th></th><th>Versión</th><th>Fidelidad de cifras</th><th>Empieza a escribir (prom.)</th><th>Total (prom.)</th></tr>{''.join(filas_resumen)}</table>
{''.join(bloques)}<h2>Clave</h2><ul>{''.join(clave)}</ul><ul>{''.join(f'<li>{l} = {esc(v["nombre"])}</li>' for l, v in VERSIONES.items())}</ul></html>"""


def main():
    inicio = datetime.now().strftime("%Y-%m-%d %H:%M")
    client = Anthropic(api_key=settings.anthropic_api_key.strip())
    db = SessionLocal()
    resultados = []
    try:
        for n, (pregunta, mide) in enumerate(PREGUNTAS, 1):
            print(f"[{n}/{len(PREGUNTAS)}] {pregunta}", flush=True)
            datos = obtener_datos(db, pregunta)
            if "error" in datos:
                print(f"    {datos['error']}")
                resultados.append({"pregunta": pregunta, "mide": mide, "error": datos["error"]})
                continue
            r = {"pregunta": pregunta, "mide": mide, "camino": datos["camino"], "sql": datos["sql"],
                 "datos": datos["datos"], "resumen": datos["resumen"], "versiones": {}}
            for letra, version in VERSIONES.items():
                r["versiones"][letra] = redactar(client, version, pregunta, datos)
                x = r["versiones"][letra]
                print(f"    {letra}: {x['segundos_total']} s, cifras fuera de los datos: {x['cifras_no_encontradas'] or 'ninguna'}", flush=True)
            resultados.append(r)
    finally:
        db.close()

    carpeta = Path(__file__).resolve().parents[2] / "eval_resultados"
    carpeta.mkdir(exist_ok=True)
    marca = datetime.now().strftime("%Y%m%d_%H%M")
    (carpeta / f"eval_cfo_{marca}.json").write_text(json.dumps(resultados, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    salida = carpeta / f"eval_cfo_{marca}.html"
    salida.write_text(_html(resultados, inicio), encoding="utf-8")
    print(f"\nListo. Abrí: {salida}")


if __name__ == "__main__":
    main()
