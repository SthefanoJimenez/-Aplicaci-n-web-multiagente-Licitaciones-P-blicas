"""Funciones comunes de los scripts de metricas_y_pruebas/scripts/.

Regla de la carpeta: lo que produce scripts/<grupo>/<prueba>/<script>.py se guarda en
resultados/<grupo>/<prueba>/, con <grupo> = metricas o pruebas.
Cada script guarda además resultados/<grupo>/<prueba>/metadatos.json con la fecha, el commit, el equipo, las
versiones de las librerías que pueden cambiar un resultado y el SHA-256 de los datos de entrada, para que
cada cifra del informe técnico se pueda rastrear hasta la corrida que la produjo.

Uso, desde la raíz del repositorio:  python metricas_y_pruebas/scripts/<grupo>/<prueba>/<script>.py
"""
import datetime
import hashlib
import json
import os
import platform
import subprocess
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
METRICAS = SCRIPTS.parent
RESULTADOS = METRICAS / "resultados"
REPO = METRICAS.parent
APP = REPO / "app"
ANALISIS = REPO / "analisis"
PROCESADOS = ANALISIS / "datos" / "procesados"
# Ruta del script en ejecución, tomada al importar: varios scripts cambian luego de carpeta (os.chdir)
SCRIPT = Path(sys.argv[0]).resolve()

# analisis/reglas.py: tabla de reglas del SP-002 (umbrales de evidencia y niveles de confianza)
if str(ANALISIS) not in sys.path:
    sys.path.append(str(ANALISIS))


def nombre_script():
    return Path(sys.argv[0]).stem


def carpeta(nombre=None):
    """resultados/<grupo>/<prueba>/: la misma ruta que tiene el script dentro de scripts/. Se crea si no existe."""
    if nombre:
        ruta = RESULTADOS / nombre
    else:
        script = SCRIPT
        try:
            relativa_script = script.parent.relative_to(SCRIPTS)
        except ValueError:
            relativa_script = Path(script.stem)
        ruta = RESULTADOS / (relativa_script if str(relativa_script) != "." else script.stem)
    ruta.mkdir(parents=True, exist_ok=True)
    return ruta


def relativa(ruta):
    try:
        return str(Path(ruta).resolve().relative_to(REPO))
    except ValueError:
        return str(ruta)


def guardar(df, archivo):
    """Guarda un DataFrame como CSV (UTF-8 con BOM, para que Excel muestre bien las tildes)."""
    ruta = carpeta() / archivo
    df.to_csv(ruta, index=False, encoding="utf-8-sig")
    print(f"  -> Guardado en {relativa(ruta)}")
    return ruta


def preparar_app():
    """Permite importar los módulos de app/ sin red, sin Gemini y sin LangSmith."""
    os.environ.setdefault("GEMINI_API_KEY", "")
    os.environ.update(LANGSMITH_TRACING="false", PYTHON_DOTENV_DISABLED="1")
    if str(APP) not in sys.path:
        sys.path.insert(0, str(APP))
    os.chdir(APP)


def sha256(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as archivo:
        for bloque in iter(lambda: archivo.read(1 << 20), b""):
            h.update(bloque)
    return h.hexdigest()


def commit():
    try:
        salida = subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"],
                                capture_output=True, text=True, timeout=10)
        return salida.stdout.strip() or None
    except (OSError, subprocess.SubprocessError):
        return None


def versiones():
    """Versiones que pueden cambiar un resultado: pandas/numpy (lectura de decimales), scipy y tesseract (OCR)."""
    salida = {}
    for modulo in ("pandas", "numpy", "scipy", "sklearn"):
        try:
            salida[modulo] = __import__(modulo).__version__
        except ImportError:
            pass
    try:
        texto = subprocess.run(["tesseract", "--version"], capture_output=True, text=True, timeout=10)
        salida["tesseract"] = (texto.stdout or texto.stderr).splitlines()[0]
    except (OSError, subprocess.SubprocessError, IndexError):
        pass
    return salida


def guardar_metadatos(entradas, extra=None):
    """resultados/<grupo>/<prueba>/metadatos.json. entradas: rutas de los archivos de datos usados."""
    datos = {
        "script": relativa(SCRIPT),
        "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "commit": commit(),
        "equipo": {"sistema": f"{platform.system()} {platform.release()}", "procesador": platform.processor() or platform.machine(),
                   "nucleos": os.cpu_count(), "python": platform.python_version()},
        "versiones": versiones(),
        "entradas": {relativa(r): sha256(r) for r in entradas},
        **(extra or {}),
    }
    ruta = carpeta() / "metadatos.json"
    ruta.write_text(json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  -> Guardado en {relativa(ruta)}")