"""Capítulo 5.4 del informe: coherencia del veredicto y latencia del análisis de mercado (sin red).

Coherencia: para cada bien con veredicto (10 o más adjudicaciones), tres costos (0.9 × P25, la mediana y
1.1 × P75). Se compara la salida de agents.evaluator con la tabla de reglas escrita aparte en este script.
Latencia: tiempo de agents.market_analyst.analyze() para cada bien del catálogo, sin red ni LangSmith.
La latencia depende del equipo: el JSON de metadatos registra en cuál se midió.

Uso, desde la raíz del repositorio:  python metricas_y_pruebas/scripts/metricas/03_coherencia_veredicto/03_coherencia_veredicto.py
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py

import time

import numpy as np
import pandas as pd

from comun import APP, guardar, guardar_metadatos, preparar_app

preparar_app()
from agents import evaluator, market_analyst  # noqa: E402
from services import data  # noqa: E402
import rules  # noqa: E402


def veredicto_esperado(costo, p25, p75):
    """Tabla de reglas del SP-002: los límites P25 y P75 son inclusivos para «Participa con cautela»."""
    if costo < p25:
        return "participate"
    return "participate_with_caution" if costo <= p75 else "not_profitable"


casos, coherentes, bienes, latencias, discrepancias = 0, 0, 0, [], []
for codigo in data.GOODS:
    inicio = time.perf_counter()
    mercado = market_analyst.analyze(codigo)
    latencias.append(1000 * (time.perf_counter() - inicio))
    if mercado["evidence"] != rules.WITH_VERDICT:
        continue
    bienes += 1
    for costo in (0.9 * mercado["p25"], mercado["median"], 1.1 * mercado["p75"]):
        casos += 1
        obtenido = evaluator.evaluate(costo, mercado)["verdict"]
        esperado = veredicto_esperado(costo, mercado["p25"], mercado["p75"])
        coherentes += obtenido == esperado
        if obtenido != esperado:
            discrepancias.append({"codigo": codigo, "costo": costo, "obtenido": obtenido, "esperado": esperado})

lat = np.array(latencias)
tabla = pd.DataFrame([{
    "bienes_catalogo": len(data.GOODS), "bienes_con_veredicto": bienes, "casos": casos, "coherentes": coherentes,
    "coherencia_pct": round(100 * coherentes / casos, 2),
    "latencia_p50_ms": round(np.percentile(lat, 50), 1), "latencia_p90_ms": round(np.percentile(lat, 90), 1),
    "latencia_p99_ms": round(np.percentile(lat, 99), 1), "latencia_media_ms": round(lat.mean(), 1),
    "latencia_de_ms": round(lat.std(ddof=1), 1)}])
print(tabla.T.to_string(header=False))
guardar(tabla, "coherencia_latencia.csv")
if discrepancias:
    guardar(pd.DataFrame(discrepancias), "discrepancias.csv")
guardar_metadatos([APP / "data/awards.csv", APP / "data/catalog.csv"])