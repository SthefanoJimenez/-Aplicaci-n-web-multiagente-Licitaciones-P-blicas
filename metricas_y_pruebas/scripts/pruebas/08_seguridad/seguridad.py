"""Capítulo 5.4 del informe: pruebas automatizadas, análisis estático de seguridad y auditoría de dependencias.

1. pytest (app/tests): se corre CORRIDAS veces (2 por omisión) sin red, sin Gemini y sin LangSmith, y se
   comparan los resultados de cada prueba entre corridas: misma entrada, misma salida (determinismo).
   Salidas: un reporte JUnit XML por corrida, el detalle por prueba y el resumen por archivo de pruebas.
2. Bandit sobre app/ (sin app/tests): hallazgos de seguridad en el código, por severidad y confianza.
3. pip-audit sobre app/requirements.txt: vulnerabilidades conocidas en las versiones fijadas.

Requiere: pip install bandit pip-audit   (pip-audit consulta la base de vulnerabilidades de PyPI: necesita
internet). Si falta una herramienta, el script lo anota y sigue con las demás.

Uso, desde la raíz del repositorio:  python metricas_y_pruebas/scripts/pruebas/08_seguridad/seguridad.py
Variables opcionales: CORRIDAS=2
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py

import json
import os
import subprocess
import sys
import time
import xml.etree.ElementTree as ET

import pandas as pd

from comun import APP, REPO, carpeta, guardar, guardar_metadatos, relativa

CORRIDAS = int(os.environ.get("CORRIDAS", "2"))
SALIDA = carpeta()
REQUISITOS = APP / "requirements.txt"

# Sin claves ni bases externas: las pruebas usan SQLite y modelos simulados. Las claves vacías evitan que
# app/.env las cargue (python-dotenv no reemplaza una variable que ya existe).
ENTORNO = {**os.environ, "GEMINI_API_KEY": "", "GOOGLE_API_KEY": "", "DATABASE_URL": "", "ACCOUNTS_DATABASE_URL": "",
           "LANGSMITH_API_KEY": "", "LANGSMITH_TRACING": "false", "PYTHON_DOTENV_DISABLED": "1"}


def modulo_disponible(nombre):
    return subprocess.run([sys.executable, "-c", f"import {nombre}"], capture_output=True).returncode == 0


# ---------------------------------------------------------------------------
# 1. pytest
# ---------------------------------------------------------------------------
def leer_junit(ruta):
    filas = []
    for caso in ET.parse(ruta).getroot().iter("testcase"):
        estado, detalle = "aprobada", ""
        for etiqueta, nombre in (("failure", "fallida"), ("error", "error"), ("skipped", "omitida")):
            nodo = caso.find(etiqueta)
            if nodo is not None:
                estado, detalle = nombre, (nodo.get("message") or "")[:300]
                break
        clase = caso.get("classname") or ""
        modulo = clase.split(".")
        archivo = next((p for p in modulo if p.startswith("test_")), modulo[-1] if modulo else "")
        filas.append({"archivo": f"{archivo}.py", "clase_o_modulo": clase, "prueba": caso.get("name"),
                      "estado": estado, "segundos": float(caso.get("time") or 0), "detalle": detalle})
    return pd.DataFrame(filas)


def correr_pytest():
    corridas = []
    for n in range(1, CORRIDAS + 1):
        xml = SALIDA / f"pytest_corrida{n}.xml"
        inicio = time.perf_counter()
        proceso = subprocess.run([sys.executable, "-m", "pytest", "-p", "no:cacheprovider", "-q", "-rs",
                                  f"--junitxml={xml}"], cwd=REPO, env=ENTORNO, capture_output=True, text=True)
        segundos = time.perf_counter() - inicio
        (SALIDA / f"pytest_salida_corrida{n}.txt").write_text(proceso.stdout + proceso.stderr, encoding="utf-8")
        ultima = [linea for linea in proceso.stdout.splitlines() if linea.strip()][-1:] or ["(sin salida)"]
        print(f"  pytest corrida {n}: {ultima[0]} ({segundos:.0f} s)", flush=True)
        corridas.append(leer_junit(xml))
    return corridas


# ---------------------------------------------------------------------------
# 2. Bandit
# ---------------------------------------------------------------------------
def correr_bandit():
    if not modulo_disponible("bandit"):
        print("  ! Bandit no está instalado: pip install bandit")
        return None
    ruta = SALIDA / "bandit.json"
    subprocess.run([sys.executable, "-m", "bandit", "-r", "app", "-x", "app/tests", "-f", "json", "-o", str(ruta), "-q"],
                   cwd=REPO, capture_output=True, text=True)
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    hallazgos = pd.DataFrame([{
        "archivo": h["filename"], "linea": h["line_number"], "prueba": h["test_id"], "nombre": h["test_name"],
        "severidad": h["issue_severity"], "confianza": h["issue_confidence"], "descripcion": h["issue_text"],
        "codigo": (h.get("code") or "").strip()[:200]} for h in datos.get("results", [])],
        columns=["archivo", "linea", "prueba", "nombre", "severidad", "confianza", "descripcion", "codigo"])
    guardar(hallazgos, "bandit_hallazgos.csv")
    lineas = datos.get("metrics", {}).get("_totals", {}).get("loc")
    print(f"  Bandit: {len(hallazgos)} hallazgos en {lineas} líneas · por severidad: "
          f"{hallazgos['severidad'].value_counts().to_dict()}")
    return {"hallazgos": len(hallazgos), "lineas": lineas,
            **{f"severidad_{k.lower()}": int(v) for k, v in hallazgos["severidad"].value_counts().items()}}


# ---------------------------------------------------------------------------
# 3. pip-audit
# ---------------------------------------------------------------------------
def correr_pip_audit():
    if not modulo_disponible("pip_audit"):
        print("  ! pip-audit no está instalado: pip install pip-audit")
        return None
    ruta = SALIDA / "pip_audit.json"
    proceso = subprocess.run([sys.executable, "-m", "pip_audit", "-r", str(REQUISITOS), "--no-deps", "--disable-pip",
                              "-f", "json", "-o", str(ruta), "--progress-spinner", "off"],
                             cwd=REPO, capture_output=True, text=True)
    if not ruta.exists():
        print(f"  ! pip-audit no generó resultado (¿sin internet?): {proceso.stderr.strip()[-300:]}")
        return None
    datos = json.loads(ruta.read_text(encoding="utf-8"))
    filas = [{"paquete": d["name"], "version": d.get("version"), "vulnerabilidad": v["id"],
              "alias": ", ".join(v.get("aliases") or []), "version_corregida": ", ".join(v.get("fix_versions") or []),
              "descripcion": (v.get("description") or "")[:300]}
             for d in datos.get("dependencies", []) for v in d.get("vulns", [])]
    tabla = pd.DataFrame(filas, columns=["paquete", "version", "vulnerabilidad", "alias", "version_corregida", "descripcion"])
    guardar(tabla, "pip_audit_vulnerabilidades.csv")
    afectados = tabla.groupby("paquete").size().to_dict() if len(tabla) else {}
    print(f"  pip-audit: {len(tabla)} vulnerabilidades en {len(afectados)} paquete(s) {afectados} "
          f"de {len(datos.get('dependencies', []))} dependencias")
    return {"vulnerabilidades": len(tabla), "paquetes_afectados": len(afectados),
            "dependencias_auditadas": len(datos.get("dependencies", []))}


def main():
    print(f"Pruebas: {CORRIDAS} corrida(s) de pytest sobre app/tests")
    corridas = correr_pytest()
    primera = corridas[0]
    guardar(primera, "pruebas_detalle.csv")
    por_archivo = (primera.groupby("archivo")["estado"].value_counts().unstack(fill_value=0)
                   .reindex(columns=["aprobada", "fallida", "error", "omitida"], fill_value=0))
    por_archivo["total"] = por_archivo.sum(axis=1)
    por_archivo["segundos"] = primera.groupby("archivo")["segundos"].sum().round(2)
    guardar(por_archivo.reset_index(), "pruebas_por_archivo.csv")

    clave = ["clase_o_modulo", "prueba"]
    base = primera.set_index(clave)["estado"]
    diferencias = []
    for n, otra in enumerate(corridas[1:], 2):
        comparada = otra.set_index(clave)["estado"].reindex(base.index)
        for indice in base.index[(comparada != base).to_numpy()]:
            diferencias.append({"corrida": n, "clase_o_modulo": indice[0], "prueba": indice[1],
                                "estado_corrida1": base[indice], f"estado_corrida{n}": comparada[indice]})
    if diferencias:
        guardar(pd.DataFrame(diferencias), "pruebas_diferencias_entre_corridas.csv")
    conteo = primera["estado"].value_counts()
    resumen = {"corridas": CORRIDAS, "pruebas": len(primera), "aprobadas": int(conteo.get("aprobada", 0)),
               "fallidas": int(conteo.get("fallida", 0)), "errores": int(conteo.get("error", 0)),
               "omitidas": int(conteo.get("omitida", 0)), "archivos_de_prueba": primera["archivo"].nunique(),
               "segundos_corrida1": round(float(primera["segundos"].sum()), 1),
               "mismo_resultado_en_todas_las_corridas": not diferencias}
    print(f"  Resumen: {resumen}")
    omitidas = primera[primera["estado"] == "omitida"][["archivo", "prueba", "detalle"]]
    if len(omitidas):
        print("  Omitidas:\n" + omitidas.to_string(index=False))

    seguridad = correr_bandit()
    dependencias = correr_pip_audit()
    resumen.update({f"bandit_{k}": v for k, v in (seguridad or {"no_ejecutado": True}).items()})
    resumen.update({f"pip_audit_{k}": v for k, v in (dependencias or {"no_ejecutado": True}).items()})
    guardar(pd.DataFrame([resumen]), "resumen.csv")
    guardar_metadatos([REQUISITOS, APP / "requirements-dev.txt"],
                      {"corridas_pytest": CORRIDAS, "comando_pytest": "python -m pytest -p no:cacheprovider -q -rs",
                       "bandit": "python -m bandit -r app -x app/tests",
                       "pip_audit": f"python -m pip_audit -r {relativa(REQUISITOS)} --no-deps --disable-pip"})


if __name__ == "__main__":
    main()