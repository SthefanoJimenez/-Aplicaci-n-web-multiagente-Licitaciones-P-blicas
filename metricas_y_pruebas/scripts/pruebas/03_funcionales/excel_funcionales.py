"""Arma el Excel de casos de prueba, en la plantilla del curso, desde resultados_funcionales.csv.

Uso, desde la raíz del repositorio:
    python metricas_y_pruebas/scripts/pruebas/03_funcionales/excel_funcionales.py
Lee y escribe en metricas_y_pruebas/resultados/pruebas/03_funcionales/. Produce casos_de_prueba.xlsx con dos hojas: Matriz de Pruebas y Casos de Prueba.
"""
import csv
import sys
from collections import OrderedDict
from datetime import date
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

RESULTADOS = Path(__file__).resolve().parents[3] / "resultados" / "pruebas" / "03_funcionales"
ENTRADA = Path(sys.argv[1]) if len(sys.argv) > 1 else RESULTADOS / "resultados_funcionales.csv"
SALIDA = Path(sys.argv[2]) if len(sys.argv) > 2 else RESULTADOS / "casos_de_prueba.xlsx"

AZUL = "1F3864"
COLOR = {"PASE": "E2EFDA", "OBSERVADO": "FCE4E4", "NO EJECUTADO": "F2F2F2"}
_b = Side(style="thin", color="BFBFBF")
BORDE = Border(left=_b, right=_b, top=_b, bottom=_b)
TIT = Font(bold=True, size=10, color="FFFFFF")
NEG = Font(bold=True, size=10)
NOR = Font(size=10)
WRAP = Alignment(wrap_text=True, vertical="top")
CEN = Alignment(horizontal="center", vertical="center", wrap_text=True)

# Comentarios de la matriz: aclaran el alcance de un caso o el requisito que verifica.
NOTAS = {
    "1.6": "Verifica el control de acceso exigido por el RNF-07.",
    "2.1": "Usa la preselección por TF-IDF, sin invocar al modelo de lenguaje.",
    "2.2": "El sistema no debe forzar una coincidencia cuando no hay evidencia.",
    "4.1": "El costo no se almacena ni se envía al modelo de lenguaje (RNF-08).",
    "4.2": "El costo no se almacena ni se envía al modelo de lenguaje (RNF-08).",
    "7.1": "Cubre la HU-015.",
    "8.1": "Verifica la protección CSRF exigida por el RNF-06.",
    "8.2": "Verifica la confidencialidad exigida por el RNF-07.",
    "9.1": "Cubre la HU-012.",
    "10.1": "Ejecutado con la clave real de Gemini (opción --con-modelo).",
    "10.2": "Ejecutado con la clave real de Gemini (opción --con-modelo).",
}


def pon(celda, texto, *, negrita=False, fondo=None, centro=False, titulo=False):
    celda.value = texto
    celda.font = TIT if titulo else (NEG if negrita else NOR)
    celda.alignment = CEN if (centro or titulo) else WRAP
    if fondo or titulo:
        celda.fill = PatternFill("solid", fgColor=AZUL if titulo else fondo)
    celda.border = BORDE
    return celda


# ----------------------------------------------------------------- leer
casos = OrderedDict()
with ENTRADA.open(encoding="utf-8-sig") as f:
    for fila in csv.DictReader(f):
        if not fila.get("caso"):
            continue
        c = casos.setdefault(fila["caso"], {"nro": fila["caso"], "modulo": fila["modulo"],
                                            "nombre": fila["nombre"], "rol": fila["rol"],
                                            "correo": "", "pasos": [], "estado": "PASE"})
        if fila["correo"] and fila["correo"] != "(generado)":
            c["correo"] = fila["correo"]
        if fila["resultado"] != "PASE":
            c["estado"] = fila["resultado"]
        if fila["resultado"] != "NO EJECUTADO":
            c["pasos"].append(fila)
        else:
            c["motivo"] = fila["obtenido"]

cuenta = {e: sum(1 for c in casos.values() if c["estado"] == e)
          for e in ("PASE", "OBSERVADO", "NO EJECUTADO")}

# ----------------------------------------------------------------- matriz
w = Workbook()
ws = w.active
ws.title = "Matriz de Pruebas"
for col, ancho in zip("ABCDEF", (13, 46, 22, 15, 11, 40)):
    ws.column_dimensions[col].width = ancho

# Cabecera del plan, en la columna B como en la plantilla del curso.
ws["B1"] = "Plan de pruebas: pruebas funcionales de caja negra"
ws["B2"] = "Producto: LicitaFácil — aplicación web multiagente de licitaciones públicas"
ws["B3"] = f"Fecha de creación del plan de pruebas: {date.today():%d/%m/%Y}"
ws["B4"] = "Plan de prueba creado por: Equipo de LicitaFácil"
for celda in ("B1", "B2", "B3", "B4"):
    ws[celda].font = NEG if celda == "B1" else NOR

for i, titulo in enumerate(("Caso de Prueba #", "Casos de Uso", "Area/Módulo", "Estado",
                            "Severidad", "Comentarios"), 1):
    pon(ws.cell(6, i), titulo, titulo=True)

fila = 7
for c in casos.values():
    pon(ws.cell(fila, 1), c["nro"], centro=True)
    pon(ws.cell(fila, 2), c["nombre"])
    pon(ws.cell(fila, 3), c["modulo"])
    pon(ws.cell(fila, 4), c["estado"], negrita=True, fondo=COLOR[c["estado"]], centro=True)
    pon(ws.cell(fila, 5), "—" if c["estado"] == "PASE" else "2", centro=True)
    pon(ws.cell(fila, 6), NOTAS.get(c["nro"], "") or c.get("motivo", ""))
    fila += 1

fila += 1
pon(ws.cell(fila, 1), "Resumen", negrita=True, fondo="F2F2F2")
pon(ws.cell(fila, 2), f"{len(casos)} casos de prueba sobre {len({c['modulo'] for c in casos.values()})} módulos",
    fondo="F2F2F2")
pon(ws.cell(fila, 3), "", fondo="F2F2F2")
pon(ws.cell(fila, 4), f"{cuenta['PASE']} PASE", negrita=True, fondo=COLOR["PASE"], centro=True)
pon(ws.cell(fila, 5), f"{cuenta['OBSERVADO']} OBS", negrita=True,
    fondo=COLOR["OBSERVADO"] if cuenta["OBSERVADO"] else "F2F2F2", centro=True)
pon(ws.cell(fila, 6), f"{sum(len(c['pasos']) for c in casos.values())} pasos verificados", fondo="F2F2F2")
ws.freeze_panes = "A7"
ws.page_setup.orientation = "landscape"
ws.page_setup.fitToWidth, ws.page_setup.fitToHeight = 1, 0
ws.sheet_properties.pageSetUpPr.fitToPage = True
ws.print_title_rows = "6:6"

# ----------------------------------------------------------------- detalle
hoja = w.create_sheet("Casos de Prueba")
for col, ancho in zip("ABCD", (23, 44, 46, 42)):
    hoja.column_dimensions[col].width = ancho

fila = 1
for c in casos.values():
    pon(hoja.cell(fila, 1), "Caso de Prueba #:", negrita=True, fondo="F2F2F2")
    pon(hoja.cell(fila, 2), c["nro"], negrita=True)
    pon(hoja.cell(fila, 3), "Estado:", negrita=True, fondo="F2F2F2")
    pon(hoja.cell(fila, 4), c["estado"], negrita=True, fondo=COLOR[c["estado"]], centro=True)
    fila += 1
    for etiqueta, valor in (("Area/módulo de Prueba:", c["modulo"]),
                            ("Nombre:", c["nombre"]),
                            ("Rol Usado:", c["rol"]),
                            ("Asignado a:", "Equipo de LicitaFácil"),
                            ("Login Email:", c["correo"] or "(no aplica)")):
        pon(hoja.cell(fila, 1), etiqueta, negrita=True, fondo="F2F2F2")
        pon(hoja.cell(fila, 2), valor)
        pon(hoja.cell(fila, 3), "")
        pon(hoja.cell(fila, 4), "")
        fila += 1
    for i, titulo in enumerate(("Workflow", "Datos", "Resultado Esperado",
                                "Resultado de la prueba"), 1):
        pon(hoja.cell(fila, i), titulo, titulo=True)
    fila += 1
    if c["pasos"]:
        for i, p in enumerate(c["pasos"], 1):
            pon(hoja.cell(fila, 1), f"Paso {i}", negrita=True)
            pon(hoja.cell(fila, 2), f"{p['paso']}\n[{p['datos']}]")
            pon(hoja.cell(fila, 3), p["esperado"])
            pon(hoja.cell(fila, 4), f"{p['resultado']} — {p['obtenido']}" if p["obtenido"] else p["resultado"],
                negrita=True, fondo=COLOR[p["resultado"]])
            fila += 1
    else:
        pon(hoja.cell(fila, 1), "Paso 1", negrita=True)
        pon(hoja.cell(fila, 2), "No se ejecutó ningún paso.")
        pon(hoja.cell(fila, 3), "—")
        pon(hoja.cell(fila, 4), "NO EJECUTADO", negrita=True, fondo=COLOR["NO EJECUTADO"])
        fila += 1
    for etiqueta, valor in (("Problemas encontrados", c.get("motivo", "") or "Ninguno"),
                            ("Otros comentarios", NOTAS.get(c["nro"], ""))):
        pon(hoja.cell(fila, 1), etiqueta, negrita=True, fondo="F2F2F2")
        pon(hoja.cell(fila, 2), valor)
        pon(hoja.cell(fila, 3), "")
        pon(hoja.cell(fila, 4), "")
        fila += 1
    fila += 2

hoja.page_setup.orientation = "landscape"
hoja.page_setup.fitToWidth, hoja.page_setup.fitToHeight = 1, 0
hoja.sheet_properties.pageSetUpPr.fitToPage = True

w.save(SALIDA)
print(f"Guardado {SALIDA}")
print(f"  {len(casos)} casos · {cuenta['PASE']} PASE · {cuenta['OBSERVADO']} OBSERVADO · "
      f"{cuenta['NO EJECUTADO']} NO EJECUTADO")
print(f"  {sum(len(c['pasos']) for c in casos.values())} pasos en la hoja de detalle")