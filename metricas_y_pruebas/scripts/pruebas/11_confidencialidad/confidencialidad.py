"""RNF-07 Seguridad: confidencialidad (ISO/IEC 25010).

Requisito: contraseñas guardadas con hash, claves solo en variables de entorno, y perfil, documentos y
consorcios visibles solo para su propia empresa.

  1. Contraseñas: se registra una cuenta desde el formulario y se lee la base: la clave no está en texto plano,
     está con hash scrypt y con sal (dos cuentas con la misma clave tienen hashes distintos).
  2. Claves: se revisan los archivos versionados en git buscando claves reales de Gemini, LangSmith o una URL
     de base de datos con contraseña, y se comprueba que config.py lee las claves del entorno.
  3. Aislamiento: la empresa A sube un documento y crea un consorcio; la empresa B intenta verlos, editarlos o
     borrarlos por su número en la URL. Un visitante sin sesión intenta entrar a las páginas privadas.
Corre con el cliente de pruebas de Flask, sin internet ni producción (rnf_comun.py).

Uso, desde la raíz del repositorio:  python metricas_y_pruebas/scripts/pruebas/11_confidencialidad/confidencialidad.py
Salidas: resultados/pruebas/11_confidencialidad/verificaciones.csv, resumen.csv y metadatos.json
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py

import re
import subprocess
import sys

from sqlalchemy import text

import rnf_comun as rc
from comun import APP, REPO

config = rc.preparar()

v = rc.Verificaciones("RNF-07", "Contraseñas con hash, claves en el entorno y datos visibles solo para su empresa")

# Claves con formato real (no los ejemplos de las pruebas, que usan hosts sin dominio como «h» o «host»)
PATRONES = {"clave de Gemini": re.compile(r"AIza[0-9A-Za-z_-]{35}"),
            "clave de LangSmith": re.compile(r"lsv2_[a-z]{2}_[0-9a-f]{32}"),
            "URL de base de datos con contraseña": re.compile(r"postgres(?:ql)?(?:\+\w+)?://[^:/@\s\"']+:[^@\s\"']+@([^/:\s\"']+)")}


def secretos_versionados():
    archivos = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z"], capture_output=True).stdout.decode().split("\0")
    hallazgos = []
    for nombre in filter(None, archivos):
        ruta = REPO / nombre
        if not ruta.is_file() or ruta.stat().st_size > 2_000_000:
            continue
        try:
            contenido = ruta.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for tipo, patron in PATRONES.items():
            for m in patron.finditer(contenido):
                if tipo.startswith("URL") and "." not in m.group(1):
                    continue                     # ejemplo de prueba: postgresql://u:p@h/db
                hallazgos.append(f"{nombre}: {tipo}")
    return archivos, hallazgos


# ---------------------------------------------------------------- 2. Claves solo en variables de entorno
archivos, hallazgos = secretos_versionados()
v.check("Claves en el entorno", f"Archivos versionados en git revisados ({len([a for a in archivos if a])})",
        "Ninguna clave real de Gemini, LangSmith ni URL de base con contraseña",
        f"{len(hallazgos)} hallazgos" + (f": {'; '.join(hallazgos[:5])}" if hallazgos else ""), not hallazgos)
versionados = [a for a in archivos if re.search(r"(^|/)\.env$", a)]
v.check("Claves en el entorno", "Archivo .env fuera del repositorio", "Ningún .env versionado (solo .env.example)",
        f"{len(versionados)} .env versionados", not versionados)
fuente = (APP / "config.py").read_text(encoding="utf-8")
claves = ["GEMINI_API_KEY", "SECRET_KEY", "DATABASE_URL", "ACCOUNTS_DATABASE_URL"]
del_entorno = [k for k in claves if re.search(rf"^{k}\s*=\s*os\.environ\.get\(\"{k}\"", fuente, re.M)]
v.check("Claves en el entorno", "config.py lee las claves de variables de entorno", f"Las {len(claves)} claves desde os.environ",
        f"{len(del_entorno)} de {len(claves)}: {', '.join(del_entorno)}", len(del_entorno) == len(claves))

with rc.app_aislada() as (nuevo_cliente, cuentas, convocatorias):
    # ---------------------------------------------------------------- 1. Contraseñas con hash
    a, b = nuevo_cliente(), nuevo_cliente()
    rc.registrar(a, "empresa.a@prueba.test", "Empresa A SAC")
    rc.registrar(b, "empresa.b@prueba.test", "Empresa B SAC")
    with cuentas() as s:
        hashes = dict(s.execute(text("SELECT email, password_hash FROM usuarios")).all())
    ha, hb = hashes["empresa.a@prueba.test"], hashes["empresa.b@prueba.test"]
    v.check("Contraseñas", "La contraseña no se guarda en texto plano", "La base no contiene la contraseña",
            "no aparece" if rc.CLAVE not in ha else "APARECE", rc.CLAVE not in ha and rc.CLAVE not in hb)
    v.check("Contraseñas", "Algoritmo del hash", "scrypt", ha.split("$")[0], ha.startswith("scrypt:"))
    v.check("Contraseñas", "Hash con sal: dos cuentas con la misma contraseña", "Hashes distintos",
            "distintos" if ha != hb else "iguales", ha != hb)

    # ---------------------------------------------------------------- 3. Aislamiento entre empresas
    r = a.post("/documentos", data={"document_type": "rnp", "expires_on": "2027-12-31",
                                    "file": (rc.io.BytesIO(rc.pdf("Constancia RNP de la Empresa A")), "rnp_empresa_a.pdf")})
    with cuentas() as s:
        doc_id = s.execute(text("SELECT MAX(id) FROM documentos_empresa")).scalar()
    v.check("Aislamiento", "La empresa A sube un documento", "Documento guardado", f"HTTP {r.status_code}; id {doc_id}",
            doc_id is not None)
    r = a.get(f"/documentos/{doc_id}/archivo")
    v.check("Aislamiento", "La empresa A descarga su documento", "HTTP 200 (control)", f"HTTP {r.status_code}", r.status_code == 200)
    for metodo, ruta in [("GET", f"/documentos/{doc_id}/archivo"), ("GET", f"/documentos/{doc_id}/editar"),
                         ("POST", f"/documentos/{doc_id}/eliminar")]:
        r = b.get(ruta) if metodo == "GET" else b.post(ruta)
        v.check("Aislamiento", f"La empresa B pide {metodo} {ruta}", "No encontrado (HTTP 404)", f"HTTP {r.status_code}",
                r.status_code == 404)
    with cuentas() as s:
        sigue = s.execute(text("SELECT COUNT(*) FROM documentos_empresa WHERE id = :i"), {"i": doc_id}).scalar()
    v.check("Aislamiento", "El documento de A sigue tras el intento de borrado de B", "1 documento", sigue, sigue == 1)
    html = rc.texto(b.get("/documentos"))
    v.check("Aislamiento", "Lista de documentos de la empresa B", "No muestra el documento de A",
            "lo muestra" if "rnp_empresa_a" in html else "no lo muestra", "rnp_empresa_a" not in html)

    r = a.post("/consorcio", data={"name": "Consorcio Privado de A"})
    match = re.search(r"/consorcio/(\d+)", r.headers.get("Location", ""))
    consorcio = match.group(1) if match else None
    v.check("Aislamiento", "La empresa A crea un consorcio", "Consorcio creado", f"HTTP {r.status_code}; id {consorcio}",
            consorcio is not None)
    r = b.get(f"/consorcio/{consorcio}")
    v.check("Aislamiento", f"La empresa B abre /consorcio/{consorcio}", "No encontrado (HTTP 404)", f"HTTP {r.status_code}",
            r.status_code == 404)
    r = b.post(f"/consorcio/{consorcio}/eliminar")
    with cuentas() as s:
        sigue = s.execute(text("SELECT COUNT(*) FROM consorcios WHERE id = :i"), {"i": consorcio}).scalar()
    v.check("Aislamiento", "La empresa B intenta eliminar el consorcio de A", "No encontrado y el consorcio sigue",
            f"HTTP {r.status_code}; consorcios de A: {sigue}", r.status_code == 404 and sigue == 1)
    html = rc.texto(b.get("/consorcio"))
    v.check("Aislamiento", "Página de consorcios de la empresa B", "No muestra el consorcio de A",
            "lo muestra" if "Consorcio Privado de A" in html else "no lo muestra", "Consorcio Privado de A" not in html)
    html = rc.texto(b.get("/perfil"))
    v.check("Aislamiento", "Perfil de la empresa B", "Muestra B y no A",
            f"B {'sí' if 'Empresa B SAC' in html else 'no'}; A {'sí' if 'Empresa A SAC' in html else 'no'}",
            "Empresa B SAC" in html and "Empresa A SAC" not in html)

    visitante = nuevo_cliente()
    for ruta in ["/perfil", "/documentos", f"/documentos/{doc_id}/archivo", "/consorcio", f"/consorcio/{consorcio}"]:
        r = visitante.get(ruta)
        v.check("Aislamiento", f"Visitante sin sesión pide {ruta}", "Redirige al ingreso (HTTP 302)",
                f"HTTP {r.status_code} -> {r.headers.get('Location', '')[:40]}",
                r.status_code == 302 and "/ingresar" in r.headers.get("Location", ""))

sys.exit(v.guardar(entradas=[APP / "config.py"]))