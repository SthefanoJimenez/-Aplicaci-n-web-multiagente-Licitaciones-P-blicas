"""Ejecuta los cinco módulos de unitarias de la entrega de Arturo Díaz."""

import os
from pathlib import Path
import subprocess
import sys

SELECCION = "@metricas_y_pruebas/resultados/pruebas/01_unitarias/seleccion.txt"
PRUEBAS_COMPLEMENTARIAS = (
    "app/tests/test_lectura_paralela.py::test_cronogramas_en_paralelo",
    "app/tests/test_lectura_paralela.py::test_releer_codigos_en_paralelo_no_se_detiene_por_un_archivo_raro",
)


def main():
    ejecutor = Path(__file__).resolve().with_name("probar_cambios_local.py")
    return subprocess.run(
        [
            sys.executable,
            str(ejecutor),
            SELECCION,
            *PRUEBAS_COMPLEMENTARIAS,
            "-vv",
            "--color=no",
            *sys.argv[1:],
        ],
        env={**os.environ, "PYTHON_DOTENV_DISABLED": "1"},
    ).returncode


if __name__ == "__main__":
    raise SystemExit(main())
