"""Capítulo 5.4 del informe (OE3): lectura de las bases y reducción de tokens frente al documento completo.

Abre cada base guardada por el SP-005 en analisis/salidas/sp005/bases/ con el mismo lector que la aplicación
(app/services/bases_reader.py), con OCR de tesseract para las páginas escaneadas, y mide:
- si encontró la sección de requisitos (estado extraido / seccion_no_encontrada / no_legible);
- tokens del documento completo de donde salió la sección;
- tokens de lo que se envía al modelo: la sección con sus marcas de página (bases_facts.marked_section)
  y, aparte, la sección más el contexto adicional (cuantía, consorcio, personal clave…).

Los tokens son ESTIMADOS (caracteres / 4, la misma regla de bases_reader.CHARS_PER_TOKEN). La medición
real con Gemini de 2 bases escaneadas está en analisis/salidas/sp006/gemini_escaneadas.csv.
En producción las páginas escaneadas se leen primero con Gemini; aquí se usa solo tesseract para que la
medición sea repetible y no gaste cuota.

Uso, desde la raíz del repositorio:  python metricas_y_pruebas/scripts/metricas/05_lectura_bases/05_lectura_bases.py   (con OCR tarda ~30 min)
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py

import hashlib
import os
import time
from functools import wraps

import pandas as pd

from comun import ANALISIS, guardar, guardar_metadatos, preparar_app

os.environ.update(GEMINI_API_KEY="", OCR_MOTOR="tesseract")
preparar_app()
from services import bases_facts, bases_reader  # noqa: E402

BASES = ANALISIS / "salidas" / "sp005" / "bases"
CPT = bases_reader.CHARS_PER_TOKEN

# El documento completo y la sección se leen con dos llamadas al lector; el OCR de cada página se guarda en
# memoria para no repetirlo (no cambia el resultado, solo el tiempo).
_ocr_original = bases_reader.ocr_pages
_memoria = {}


@wraps(_ocr_original)
def _ocr_con_memoria(content, page_numbers):
    clave = (hashlib.sha256(content).hexdigest(), tuple(page_numbers))
    if clave not in _memoria:
        _memoria[clave] = _ocr_original(content, page_numbers)
    return dict(_memoria[clave])


bases_reader.ocr_pages = _ocr_con_memoria


def tokens(texto):
    return round(len(texto) / CPT)


archivos = sorted(p for p in BASES.iterdir() if p.is_file())
# El SP-005 guardó algunos Word dos veces: como .zip (el original) y como .docx extraído
archivos = [p for p in archivos if not (p.suffix == ".docx" and p.with_suffix(".zip").exists())]
solo = os.environ.get("SOLO")            # para correr por partes: SOLO=1250704,1252020
if solo:
    archivos = [p for p in archivos if any(c in p.name for c in solo.split(","))]
print(f"Bases: {len(archivos)} · OCR {'disponible' if bases_reader.ocr_available() else 'NO disponible'}", flush=True)

filas = []
for i, ruta in enumerate(archivos, 1):
    inicio = time.perf_counter()
    contenido = ruta.read_bytes()
    lectura = bases_reader.read_bases(contenido, use_ocr=True)
    seccion = lectura.section
    documento, paginas, ocr = None, 0, 0
    if seccion:
        for nombre, datos in bases_reader.documents_in(contenido):
            if nombre == seccion.document:
                documento = bases_reader.document_text(nombre, datos, use_ocr=True)
                break
        if documento is None or seccion.text not in documento.text:      # sección leída de las imágenes de un Word
            for nombre, datos in bases_reader.documents_in(contenido):
                if nombre == seccion.document:
                    documento = bases_reader.document_text(nombre, datos, use_ocr=True, word_images=True)
        paginas, ocr = documento.pages, len(documento.ocr_pages)
    enviado = bases_facts.marked_section(seccion) if seccion else ""
    fila = {
        "archivo": ruta.name, "estado": lectura.status, "fuente_seccion": seccion.source if seccion else "",
        "paginas": paginas, "paginas_ocr": ocr,
        "tokens_documento": tokens(documento.text) if documento else 0,
        "tokens_seccion": tokens(enviado),
        "tokens_seccion_mas_contexto": tokens(enviado) + tokens(lectura.context or "") if seccion else 0,
        "segundos": round(time.perf_counter() - inicio), "detalle": lectura.detail or ""}
    if fila["tokens_documento"]:
        fila["reduccion_seccion_pct"] = round(100 * (1 - fila["tokens_seccion"] / fila["tokens_documento"]), 2)
        fila["reduccion_con_contexto_pct"] = round(100 * (1 - fila["tokens_seccion_mas_contexto"] / fila["tokens_documento"]), 2)
    filas.append(fila)
    print(f"  {i:2d}/{len(archivos)} {ruta.name[:42]:42s} {fila['estado']:22s} pág={paginas:4d} ocr={ocr:3d} "
          f"doc={fila['tokens_documento']:7,d} sec={fila['tokens_seccion']:6,d} {fila['segundos']:4d}s", flush=True)

tabla = pd.DataFrame(filas)
nombre = "lectura_bases" + (f"_parcial_{solo.replace(',', '_')}" if solo else "")
guardar(tabla, f"{nombre}.csv")
if not solo:
    ok = tabla[tabla["estado"] == "extraido"]
    resumen = pd.DataFrame([{
        "bases": len(tabla), "con_seccion": len(ok),
        "seccion_no_encontrada": int((tabla["estado"] == "seccion_no_encontrada").sum()),
        "no_legible": int((tabla["estado"] == "no_legible").sum()),
        "paginas_min_max": f"{ok['paginas'].min()}-{ok['paginas'].max()}",
        "tokens_documento_mediana": round(ok["tokens_documento"].median()),
        "tokens_seccion_mediana": round(ok["tokens_seccion"].median()),
        "reduccion_seccion_mediana_pct": round(ok["reduccion_seccion_pct"].median(), 2),
        "reduccion_seccion_minima_pct": round(ok["reduccion_seccion_pct"].min(), 2),
        "tokens_seccion_mas_contexto_mediana": round(ok["tokens_seccion_mas_contexto"].median()),
        "reduccion_con_contexto_mediana_pct": round(ok["reduccion_con_contexto_pct"].median(), 2),
        "reduccion_con_contexto_minima_pct": round(ok["reduccion_con_contexto_pct"].min(), 2),
        "metodo": "estimación caracteres/4; OCR tesseract"}])
    print(resumen.T.to_string(header=False))
    guardar(resumen, "lectura_bases_resumen.csv")
    guardar_metadatos(sorted(archivos), {"ocr": "tesseract", "caracteres_por_token": CPT})