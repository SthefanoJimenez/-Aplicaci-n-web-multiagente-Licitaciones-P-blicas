"""Capítulo 5.4 «Retroanálisis temporal» y 5.6 «Análisis estadístico» del informe (OE1).

El rango (P25, P50, P75) y el nivel de confianza se calculan con las adjudicaciones de 2023-2024 de
datos/procesados/tabla_analitica.csv y se prueban con los precios de 2025.

- Cobertura: % de los precios de 2025 que caen dentro de P25-P75, bordes incluidos (todos los bienes con
  veredicto). Hay ~116 precios exactamente iguales a P25 o P75; se comparan con una tolerancia relativa de
  1e-9 para que el último decimal del CSV, que cambia según la versión de pandas, no los mueva de lado.
- Error de la mediana: |P50 de 2023-2024 − mediana de 2025| / mediana de 2025, por bien.
  SOLO bienes con 5 o más precios en 2025: con menos, la mediana de 2025 no es estable.
- IC 95 %: bootstrap por bien, 2000 remuestreos, semilla 42.
- Kruskal-Wallis entre alta, media y baja; U de Mann-Whitney unilateral (alta < baja) con r rango-biserial.
  Los errores se redondean a 12 decimales: así los empates reales (bienes con el mismo error) no se
  rompen por el último decimal del CSV, que cambia según la versión de pandas.

Datos: analisis/datos/procesados/tabla_analitica.csv (en el repositorio por una excepción de .gitignore).
Uso, desde la raíz del repositorio:  python metricas_y_pruebas/scripts/metricas/02_retroanalisis/02_retroanalisis.py
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py

import numpy as np
import pandas as pd
from scipy import stats

from comun import PROCESADOS, guardar, guardar_metadatos
import reglas as r  # analisis/reglas.py

ENTRADA = PROCESADOS / "tabla_analitica.csv"
MIN_PRECIOS_2025 = 5
REMUESTREOS = 2000
SEMILLA = 42
NIVELES = ["Confianza alta", "Confianza media", "Confianza baja"]

analitica = pd.read_csv(ENTRADA)


def estadisticas(datos):
    return datos.groupby("codigoitem")["precio_unitario"].agg(
        n="size", p25=lambda s: s.quantile(0.25), p50="median", p75=lambda s: s.quantile(0.75))


def resultado(n, riq):
    evidencia = r.resultado_evidencia(n)
    return evidencia if evidencia != "Con veredicto" else f"Confianza {r.nivel_confianza(n, riq).lower()}"


entrenamiento = estadisticas(analitica[analitica["anio"] < 2025])
entrenamiento["riq"] = r.dispersion(entrenamiento["p25"], entrenamiento["p50"], entrenamiento["p75"])
entrenamiento["nivel"] = [resultado(n, d) for n, d in zip(entrenamiento["n"], entrenamiento["riq"])]

prueba = analitica[analitica["anio"] == 2025].merge(entrenamiento.reset_index(), on="codigoitem")
prueba = prueba[prueba["nivel"].str.startswith("Confianza")].copy()
TOLERANCIA = 1e-9
DECIMALES = 12
prueba["dentro"] = ((prueba["precio_unitario"] >= prueba["p25"] * (1 - TOLERANCIA))
                    & (prueba["precio_unitario"] <= prueba["p75"] * (1 + TOLERANCIA)))
prueba["debajo"] = prueba["precio_unitario"] < prueba["p25"] * (1 - TOLERANCIA)
prueba["encima"] = prueba["precio_unitario"] > prueba["p75"] * (1 + TOLERANCIA)

por_bien = (prueba.groupby(["codigoitem", "nivel"])
            .agg(p50=("p50", "first"), mediana_2025=("precio_unitario", "median"), precios_2025=("precio_unitario", "size"))
            .reset_index())
por_bien["error"] = ((por_bien["p50"] - por_bien["mediana_2025"]).abs() / por_bien["mediana_2025"]).round(DECIMALES)
estables = por_bien[por_bien["precios_2025"] >= MIN_PRECIOS_2025]

rng = np.random.default_rng(SEMILLA)
filas = []
for nivel in NIVELES + ["Todos"]:
    precios = prueba if nivel == "Todos" else prueba[prueba["nivel"] == nivel]
    bienes = por_bien if nivel == "Todos" else por_bien[por_bien["nivel"] == nivel]
    errores = estables if nivel == "Todos" else estables[estables["nivel"] == nivel]
    dentro = {c: g["dentro"].to_numpy() for c, g in precios.groupby("codigoitem")}
    codigos, e = bienes["codigoitem"].to_numpy(), errores["error"].to_numpy()
    boot_cobertura = [np.concatenate([dentro[c] for c in rng.choice(codigos, len(codigos))]).mean()
                      for _ in range(REMUESTREOS)]
    boot_error = [np.median(rng.choice(e, len(e))) for _ in range(REMUESTREOS)]
    filas.append({
        "confianza": nivel, "bienes": len(bienes), "precios_2025": len(precios),
        "dentro_p25_p75_pct": round(100 * precios["dentro"].mean(), 1),
        "ic95_cobertura": f"{100 * np.quantile(boot_cobertura, .025):.1f}-{100 * np.quantile(boot_cobertura, .975):.1f}",
        "debajo_p25_pct": round(100 * precios["debajo"].mean(), 1),
        "encima_p75_pct": round(100 * precios["encima"].mean(), 1),
        "bienes_con_5_precios_2025": len(errores), "error_mediana_pct": round(100 * np.median(e), 1),
        "ic95_error": f"{100 * np.quantile(boot_error, .025):.1f}-{100 * np.quantile(boot_error, .975):.1f}",
        "peor_10pct": round(100 * np.quantile(e, 0.9), 1)})
tabla = pd.DataFrame(filas)
print("### RETROANÁLISIS 2023-2024 -> 2025")
print(tabla.to_string(index=False))

grupos = [estables.loc[estables["nivel"] == n, "error"] for n in NIVELES]
kw = stats.kruskal(*grupos)
mw = stats.mannwhitneyu(grupos[0], grupos[2], alternative="less")
pruebas = pd.DataFrame([
    {"prueba": "Kruskal-Wallis (alta, media, baja)", "estadistico": round(kw.statistic, 2), "p": f"{kw.pvalue:.2e}",
     "efecto": "", "n": "/".join(str(len(g)) for g in grupos)},
    {"prueba": "U de Mann-Whitney unilateral (alta < baja)", "estadistico": round(float(mw.statistic), 1), "p": f"{mw.pvalue:.2e}",
     "efecto": f"r rango-biserial = {1 - 2 * mw.statistic / (len(grupos[0]) * len(grupos[2])):.2f}",
     "n": f"{len(grupos[0])}/{len(grupos[2])}"}])
print("\n### PRUEBAS ESTADÍSTICAS (error de la mediana por bien)")
print(pruebas.to_string(index=False))

guardar(tabla, "retroanalisis.csv")
guardar(pruebas, "pruebas_estadisticas.csv")
guardar_metadatos([ENTRADA], {"semilla": SEMILLA, "remuestreos": REMUESTREOS,
                                    "min_precios_2025": MIN_PRECIOS_2025, "tolerancia_bordes": TOLERANCIA,
                                    "decimales_error": DECIMALES})