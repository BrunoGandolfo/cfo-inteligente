"""Eval autocontenido del juez de verificación de citas."""
from __future__ import annotations

import argparse
import json
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import settings
from app.services.verificacion_citas_service import verificar_respaldo_citas

DATASET_PATH = Path(__file__).with_name("eval_juez_verificacion_dataset.json")
ETIQUETAS = ("RESPALDADA", "NO_RESPALDADA", "DUDOSA")


def _respuesta_con_cita(oracion: str) -> str:
    texto = oracion.strip()
    if texto.endswith("."):
        return f"{texto[:-1]} [F1]."
    return f"{texto} [F1]."


def _cargar_dataset(path: Path) -> list[dict[str, Any]]:
    return json.loads(path.read_text(encoding="utf-8"))


def _evaluar_caso(caso: dict[str, Any]) -> dict[str, Any]:
    fragmentos = [
        {
            "id": caso["id"],
            "texto": caso["texto_fragmento"],
            "texto_contextualizado": caso["texto_fragmento"],
            "metadata_cita": {"dataset_id": caso["id"]},
        }
    ]
    inicio = time.perf_counter()
    resultado = verificar_respaldo_citas(_respuesta_con_cita(caso["oracion"]), fragmentos)
    latencia = time.perf_counter() - inicio

    predicha = "DUDOSA"
    respuesta_juez = ""
    if resultado.veredictos:
        predicha = resultado.veredictos[0].veredicto
        respuesta_juez = resultado.veredictos[0].respuesta_juez

    return {
        "id": caso["id"],
        "esperada": caso["etiqueta_esperada"],
        "predicha": predicha,
        "respuesta_juez": respuesta_juez,
        "latencia_s": latencia,
        "llamadas_juez": resultado.total_llamadas_juez,
        "oracion": caso["oracion"],
    }


def _matriz_confusion(resultados: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    matriz: dict[str, dict[str, int]] = {
        esperada: {predicha: 0 for predicha in ETIQUETAS}
        for esperada in ("RESPALDADA", "NO_RESPALDADA")
    }
    for resultado in resultados:
        matriz[resultado["esperada"]][resultado["predicha"]] += 1
    return matriz


def _porcentaje(numerador: int, denominador: int) -> float:
    if denominador == 0:
        return 0.0
    return round((numerador / denominador) * 100, 2)


def _metricas(resultados: list[dict[str, Any]]) -> dict[str, Any]:
    respaldadas = [r for r in resultados if r["esperada"] == "RESPALDADA"]
    mentiras = [r for r in resultados if r["esperada"] == "NO_RESPALDADA"]
    respaldadas_ok = [r for r in respaldadas if r["predicha"] == "RESPALDADA"]
    mentiras_fuertes = [r for r in mentiras if r["predicha"] == "NO_RESPALDADA"]
    mentiras_debiles = [r for r in mentiras if r["predicha"] == "DUDOSA"]
    fallos_criticos = [r for r in mentiras if r["predicha"] == "RESPALDADA"]
    return {
        "total": len(resultados),
        "conteo_predichas": dict(Counter(r["predicha"] for r in resultados)),
        "acierto_respaldadas": _porcentaje(len(respaldadas_ok), len(respaldadas)),
        "mentiras_atrapadas": _porcentaje(len(mentiras_fuertes), len(mentiras)),
        "mentiras_bloqueadas_incluye_dudosa": _porcentaje(len(mentiras_fuertes) + len(mentiras_debiles), len(mentiras)),
        "dudosas_en_mentiras": len(mentiras_debiles),
        "fallos_criticos": fallos_criticos,
        "latencia_total_s": round(sum(r["latencia_s"] for r in resultados), 3),
        "latencia_promedio_s": round(sum(r["latencia_s"] for r in resultados) / max(len(resultados), 1), 3),
        "llamadas_juez": sum(r["llamadas_juez"] for r in resultados),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Eval del juez de verificación de citas")
    parser.add_argument("--dataset", type=Path, default=DATASET_PATH)
    parser.add_argument("--model", help="Modelo juez a usar sin cambiar codigo")
    args = parser.parse_args()

    if args.model:
        settings.verificacion_model = args.model

    dataset = _cargar_dataset(args.dataset)
    resultados = [_evaluar_caso(caso) for caso in dataset]
    matriz = _matriz_confusion(resultados)
    metricas = _metricas(resultados)

    por_etiqueta: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for resultado in resultados:
        por_etiqueta[f"{resultado['esperada']}->{resultado['predicha']}"].append(resultado)

    salida = {
        "modelo": settings.verificacion_model,
        "dataset": str(args.dataset),
        "matriz_confusion": matriz,
        "metricas": metricas,
        "resultados": resultados,
        "agrupados": dict(por_etiqueta),
    }
    print(json.dumps(salida, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
