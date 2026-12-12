"""Ejecuta los cinco tipos de prueba en orden y deja todos los resultados en pruebas_tesis/resultados/.

Uso (desde la carpeta app/, con su .env):
    python pruebas_tesis/correr_todas.py
    python pruebas_tesis/correr_todas.py --rapido     # sin cobertura, sin pytest y sin leer unas bases completas

Al terminar, envíe los archivos .json de pruebas_tesis/resultados/ (y la carpeta evidencias/ si quiere las
pantallas) para armar los documentos con las plantillas.
"""
import argparse
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--rapido", action="store_true")
    parser.add_argument("--url", help="URL de la app desplegada para el recorrido del visitante en producción")
    o = parser.parse_args()
    scripts = [
        ("unitarias.py", ["--sin-pytest"] if o.rapido else []),
        ("caja_blanca.py", ["--sin-cobertura"] if o.rapido else []),
        ("caja_negra.py", []),
        ("integracion.py", ["--sin-lectura-bases"] if o.rapido else []),
        ("e2e.py", ["--url", o.url] if o.url else []),
    ]
    codes = {}
    for script, args in scripts:
        print(f"\n{'=' * 70}\n{script}\n{'=' * 70}", flush=True)
        codes[script] = subprocess.run([sys.executable, str(HERE / script), *args], cwd=HERE.parent).returncode
    print("\nResumen:")
    for script, code in codes.items():
        print(f"  {script:<16} {'sin observaciones' if code == 0 else 'con casos OBSERVADOS (ver su .md)'}")
    print(f"\nResultados en {HERE / 'resultados'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())