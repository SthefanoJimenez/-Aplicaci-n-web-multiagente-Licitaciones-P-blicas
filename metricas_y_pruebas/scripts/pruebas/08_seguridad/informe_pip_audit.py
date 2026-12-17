"""Genera un informe HTML navegable a partir de la salida JSON de pip-audit.

pip-audit no produce HTML, de modo que este script cubre ese hueco para poder
imprimir el resultado a PDF igual que el informe de Bandit.

Uso, desde la raíz del repositorio:
    python metricas_y_pruebas/scripts/pruebas/08_seguridad/informe_pip_audit.py
"""
import html
import json
import sys
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parents[3] / "resultados" / "pruebas" / "08_seguridad" / "audit"
ENTRADA = Path(sys.argv[1]) if len(sys.argv) > 1 else AQUI / "pip_audit.json"
SALIDA = Path(sys.argv[2]) if len(sys.argv) > 2 else AQUI / "pip_audit.html"

if not ENTRADA.exists():
    sys.exit(f"No se encontró {ENTRADA}. Genere antes el JSON con:\n"
             f"  pip-audit -r app/requirements.txt -f json -o {ENTRADA}")

datos = json.loads(ENTRADA.read_text(encoding="utf-8"))
dependencias = datos.get("dependencies", [])
afectadas = [d for d in dependencias if d.get("vulns")]
total = sum(len(d["vulns"]) for d in afectadas)
sin_parche = [d for d in afectadas
              if not any(v.get("fix_versions") for v in d["vulns"])]

e = html.escape
filas = []
for dep in sorted(afectadas, key=lambda d: -len(d["vulns"])):
    for i, v in enumerate(dep["vulns"]):
        arreglos = v.get("fix_versions") or []
        clase = "sin-parche" if not arreglos else ""
        filas.append(f"""<tr class="{clase}">
      <td class="paq">{e(dep['name']) if i == 0 else ''}</td>
      <td>{e(dep['version']) if i == 0 else ''}</td>
      <td class="id">{e(v['id'])}</td>
      <td class="fix">{e(', '.join(arreglos)) if arreglos else '<span>sin parche</span>'}</td>
      <td class="desc">{e((v.get('description') or '').strip())}</td>
    </tr>""")

resumen = []
for dep in sorted(afectadas, key=lambda d: -len(d["vulns"])):
    arreglos = sorted({a for v in dep["vulns"] for a in (v.get("fix_versions") or [])})
    accion = (f"Actualizar a {arreglos[-1]} o superior" if arreglos
              else "Sin versión corregida publicada: registrar como riesgo aceptado")
    resumen.append(f"""<tr>
      <td class="paq">{e(dep['name'])}</td><td>{e(dep['version'])}</td>
      <td class="num">{len(dep['vulns'])}</td>
      <td>{e(arreglos[-1]) if arreglos else '<span class="nada">ninguna</span>'}</td>
      <td>{e(accion)}</td></tr>""")

SALIDA.write_text(f"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<title>Informe de dependencias · pip-audit · LicitaFácil</title>
<style>
 body{{font-family:Segoe UI,Calibri,sans-serif;margin:32px auto;max-width:1100px;color:#222;line-height:1.5}}
 h1{{color:#1F3864;margin-bottom:4px;font-size:24px}} h2{{color:#2E5496;margin-top:28px;font-size:18px}}
 .sub{{color:#666;margin:0 0 20px}}
 .tarjetas{{display:flex;gap:12px;flex-wrap:wrap;margin:16px 0 24px}}
 .t{{border:1px solid #d6d6d6;border-radius:6px;padding:12px 18px;min-width:150px}}
 .t b{{display:block;font-size:26px;color:#1F3864}} .t span{{font-size:12px;color:#666}}
 table{{border-collapse:collapse;width:100%;font-size:12.5px;margin-bottom:8px}}
 th{{background:#1F3864;color:#fff;text-align:left;padding:7px 9px;font-weight:600}}
 td{{border:1px solid #d9d9d9;padding:6px 9px;vertical-align:top}}
 tr:nth-child(even) td{{background:#fafafa}}
 .paq{{font-weight:600;font-family:Consolas,monospace}} .id{{font-family:Consolas,monospace;white-space:nowrap}}
 .fix{{white-space:nowrap}} .fix span,.nada{{color:#c00;font-weight:600}}
 .num{{text-align:center;font-weight:600}}
 .desc{{color:#444}} tr.sin-parche td{{background:#fdeaea}}
 .nota{{background:#f4f4f4;border-left:4px solid #1F3864;padding:10px 14px;margin:18px 0;font-size:13px}}
 @media print{{body{{margin:0;max-width:none}} .t{{break-inside:avoid}} tr{{break-inside:avoid}}}}
</style></head><body>
<h1>Informe de dependencias · pip-audit</h1>
<p class="sub">LicitaFácil · generado el {date.today():%d/%m/%Y} a partir de <code>{e(ENTRADA.name)}</code></p>

<div class="tarjetas">
  <div class="t"><b>{len(dependencias)}</b><span>dependencias auditadas</span></div>
  <div class="t"><b>{len(afectadas)}</b><span>paquetes afectados</span></div>
  <div class="t"><b>{total}</b><span>vulnerabilidades</span></div>
  <div class="t"><b>{len(sin_parche)}</b><span>sin parche disponible</span></div>
</div>

<h2>Resumen por paquete</h2>
<table><tr><th>Paquete</th><th>Versión</th><th>Vulns.</th><th>Corrección más alta</th><th>Acción</th></tr>
{''.join(resumen)}</table>

<div class="nota"><b>Cómo leer la columna de corrección.</b> Una celda con versión significa que el
problema se resuelve actualizando. Una celda marcada en rojo significa que no existe versión
corregida publicada: actualizar no resuelve nada y corresponde registrar el riesgo como aceptado,
con su justificación, y repetir la auditoría más adelante.</div>

<h2>Detalle de las {total} vulnerabilidades</h2>
<table><tr><th>Paquete</th><th>Versión</th><th>Identificador</th><th>Corregida en</th><th>Descripción</th></tr>
{''.join(filas)}</table>

<div class="nota">Generado con pip-audit sobre <code>app/requirements.txt</code>. Los resultados
dependen de la fecha, porque la base de avisos de seguridad de Python se actualiza de forma continua.</div>
</body></html>""", encoding="utf-8")

print(f"Informe escrito en {SALIDA}")
print(f"  {len(dependencias)} dependencias · {len(afectadas)} afectadas · {total} vulnerabilidades")
for dep in afectadas:
    arreglos = sorted({a for v in dep['vulns'] for a in (v.get('fix_versions') or [])})
    print(f"  {dep['name']} {dep['version']}: {len(dep['vulns'])} "
          f"-> {('corregidas en ' + arreglos[-1]) if arreglos else 'SIN PARCHE'}")