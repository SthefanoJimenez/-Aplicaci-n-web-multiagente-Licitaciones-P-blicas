"""Capítulo 5.4 del informe: reducción de tokens del clasificador POR CÁLCULO.

ESTIMACIÓN (caracteres / 4), no conteo de Gemini: compara el catálogo completo, escrito como lo lista
agents/classifier.py («código | nombre | unidad»), con los 30 bienes que preselecciona TF-IDF para cada una
de las 30 consultas de app/tests/queries_hu001.csv. La medición real con Gemini está en
analisis/salidas/sp004/resumen.csv (analisis/sp004_02_evaluar_clasificador.py).

Uso, desde la raíz del repositorio:  python metricas_y_pruebas/scripts/metricas/04_tokens_clasificador/04_tokens_clasificador.py
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py


import numpy as np
import pandas as pd

from comun import APP, guardar, guardar_metadatos, preparar_app

preparar_app()
from agents import classifier  # noqa: E402
from services import data  # noqa: E402

CARACTERES_POR_TOKEN = 4
CONSULTAS = APP / "tests" / "queries_hu001.csv"


def linea(codigo):
    return f"{codigo} | {data.GOODS[codigo]['name']} | {data.GOODS[codigo]['unit']}"


catalogo = len("\n".join(linea(c) for c in data.GOODS)) / CARACTERES_POR_TOKEN
consultas = pd.read_csv(CONSULTAS)
candidatos = [len("\n".join(linea(c) for c in classifier.preselect(d))) / CARACTERES_POR_TOKEN
              for d in consultas["descripcion"]]
tabla = pd.DataFrame([{
    "consultas": len(consultas), "bienes_catalogo": len(data.GOODS),
    "tokens_catalogo_est": round(catalogo), "tokens_30_candidatos_mediana_est": round(np.median(candidatos)),
    "reduccion_pct": round(100 * (1 - np.median(candidatos) / catalogo), 2), "metodo": "estimación caracteres/4"}])
print(tabla.T.to_string(header=False))
guardar(tabla, "tokens_clasificador_estimados.csv")
guardar_metadatos([APP / "data/catalog.csv", CONSULTAS])