"""Capítulo 5.4 del informe: «Error del estimador de la mediana» y «Error frente a una adjudicación individual».

Datos: app/data/awards.csv (los mismos que usa la aplicación en producción).

1. Error del estimador: para los bienes con 100 o más adjudicaciones, se toman 200 submuestras sin
   reemplazo de tamaño n (semilla 42) y se mide |mediana de la submuestra − mediana completa| / mediana completa.
2. Error individual: para los bienes con 10 o más adjudicaciones (mínimo para dar veredicto), se mide
   |precio − mediana del bien| / mediana del bien en cada adjudicación.

Determinista: misma entrada, misma salida.
Uso, desde la raíz del repositorio:  python metricas_y_pruebas/scripts/metricas/01_error_precio/01_error_precio.py
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py

import numpy as np
import pandas as pd

from comun import APP, guardar, guardar_metadatos

AWARDS = APP / "data" / "awards.csv"
TAMANIOS = [3, 5, 8, 10, 15, 20, 30, 50]
REPETICIONES = 200
SEMILLA = 42

aw = pd.read_csv(AWARDS)
n_por_bien = aw.groupby("codigoitem").size()
rng = np.random.default_rng(SEMILLA)
precios = {c: aw.loc[aw["codigoitem"] == c, "precio_unitario"].to_numpy()
           for c in n_por_bien[n_por_bien >= 100].index}
print(f"Adjudicaciones: {len(aw):,} · bienes: {len(n_por_bien):,} · bienes de referencia (>= 100): {len(precios)}")

filas = []
for n in TAMANIOS:
    errores = []
    for x in precios.values():
        mediana = np.median(x)
        for _ in range(REPETICIONES):
            errores.append(abs(np.median(rng.choice(x, n, replace=False)) - mediana) / mediana)
    errores = np.array(errores)
    filas.append({"adjudicaciones_n": n, "bienes_con_n_o_mas": int((n_por_bien >= n).sum()),
                  "mdape_pct": round(100 * np.median(errores), 1),
                  "peor_10pct": round(100 * np.quantile(errores, 0.9), 1)})
estimador = pd.DataFrame(filas)
print("\n### ERROR DEL ESTIMADOR DE LA MEDIANA")
print(estimador.to_string(index=False))

con_veredicto = aw[aw["codigoitem"].isin(n_por_bien[n_por_bien >= 10].index)].copy()
con_veredicto["mediana"] = con_veredicto.groupby("codigoitem")["precio_unitario"].transform("median")
error = (con_veredicto["precio_unitario"] - con_veredicto["mediana"]).abs() / con_veredicto["mediana"]
individual = pd.DataFrame([{
    "bienes": con_veredicto["codigoitem"].nunique(), "adjudicaciones": len(con_veredicto),
    "mdape_pct": round(100 * error.median(), 1), "percentil_90_pct": round(100 * error.quantile(0.9), 1),
    "mape_pct": round(100 * error.mean(), 0)}])
print("\n### ERROR FRENTE A UNA ADJUDICACIÓN INDIVIDUAL")
print(individual.to_string(index=False))

guardar(estimador, "error_estimador_mediana.csv")
guardar(individual, "error_adjudicacion_individual.csv")
guardar_metadatos([AWARDS], {"semilla": SEMILLA, "repeticiones": REPETICIONES})