# Pruebas unitarias de LicitaFácil

**Responsable.** Arturo José Díaz Pretell, grupo 16, Taller Integrador I, UPAO.

## Entrega del 16 de diciembre de 2026

- [Plan de pruebas unitarias](plan-de-pruebas.md).
- [Galería de evidencias por módulo](galeria-de-evidencias.md). Incluye 248 capturas de la web, del recorrido de prueba y de PowerShell, con acceso al resultado de las 177 fichas.
- [Evidencias visuales por módulo](plan-de-pruebas.md#evidencias-visuales-por-módulo).
- [Guía HTML con resultados de las 177 fichas](guia.html).
- [Salida de la revisión `5f8c57f`](salida-2026-12-16.txt).
- [Reporte JUnit de la revisión `5f8c57f`](resultado-2026-12-16.xml).

## Descripción del caso de prueba

Se comprueban funciones y reglas del código de LicitaFácil con entradas fijas. El entorno de prueba usa archivos versionados, objetos de prueba y respuestas simuladas. La revisión registra la salida de cada caso, incluidas las variantes de entrada y las subpruebas. Cada módulo se puede ejecutar de forma independiente.

## Matriz de pruebas

| Módulo | Casos de uso | Funciones de prueba | Aprobados | Subpruebas |
| --- | --- | ---: | ---: | ---: |
| [Mercado](01_mercado/README.md) | UC-01, UC-11, UC-12 y UC-13 | 39 | 52 | 0 |
| [Convocatorias](02_convocatorias/README.md) | UC-02, UC-03, UC-04 y UC-05 | 12 | 37 | 0 |
| [Cuenta y empresa](03_cuenta_empresa/README.md) | UC-06, UC-07, UC-08, UC-09, UC-10 y UC-18 | 35 | 65 | 35 |
| [Elegibilidad y asistente](04_elegibilidad_asistente/README.md) | UC-14 y UC-15 | 47 | 68 | 0 |
| [Actualización de convocatorias](05_actualizacion_convocatorias/README.md) | UC-16 y UC-17 | 44 | 59 | 0 |
| **Total** | **18 casos de uso** | **177** | **281** | **35** |

Cada README contiene los escenarios, entradas, pasos, resultados, código y evidencias de su módulo. La matriz CSV de cada módulo registra el identificador de cada variante y su resultado.

## Preparación y ejecución

1. Abra PowerShell en la raíz de LicitaFácil, donde están `app`, `docs` y `scripts`. Use `git status -sb` para comprobar que está en `main`. Para ponerse al día, ejecute `git pull --ff-only origin main`.
2. Con Python 3.12 instalado, cree el entorno e instale las dependencias.

```powershell
py -3.12 -m venv .venv
$pythonPruebas = ".\.venv\Scripts\python.exe"
& $pythonPruebas -m pip install -r app/requirements-dev.txt
$env:PYTHON_DOTENV_DISABLED = '1'
```

3. Ejecute los cinco módulos con el [script único de la entrega](../../../scripts/pruebas/01_unitarias/probar_unitarias.py). Incluye las 177 fichas del plan y las dos pruebas complementarias de lectura paralela. El ejecutor prepara bases SQLite temporales y deja en blanco las credenciales de servicios externos.

```powershell
& $pythonPruebas metricas_y_pruebas/scripts/pruebas/01_unitarias/probar_unitarias.py --junitxml=resultado-unitarias.xml
```

Después de instalar las dependencias, puede usar `python metricas_y_pruebas/scripts/pruebas/01_unitarias/probar_unitarias.py` desde un entorno activo. Para ejecutar un solo módulo, use el archivo de selección indicado en su README con `metricas_y_pruebas/scripts/pruebas/01_unitarias/probar_cambios_local.py`.

4. Para reproducir solo una prueba, copie su selector. El siguiente ejemplo evalúa si el filtro La Libertad conserva los conteos del panorama.

```powershell
$caso = 'app/tests/test_panorama.py::test_overview_totals_match_filters'
& $pythonPruebas metricas_y_pruebas/scripts/pruebas/01_unitarias/probar_cambios_local.py $caso -vv -rA
```

5. Compruebe el estado `PASSED` y el resumen. Para ver los identificadores parametrizados antes de ejecutarlos, agregue `--collect-only`. Puede copiar la ruta completa de cualquier variante desde la matriz CSV de su módulo. En Windows se omite UT-065 por la dependencia del módulo `resource`.

Para ejecutar este paso en una terminal nueva, vuelva a asignar `$pythonPruebas = ".\.venv\Scripts\python.exe"` desde la raíz del proyecto. El reporte JUnit se genera en esa carpeta.

En Linux o macOS, cree el entorno con `python3.12 -m venv .venv`, actívelo con `source .venv/bin/activate` y use `python` en lugar de `& $pythonPruebas`. Antes de ejecutar pytest, defina `export PYTHON_DOTENV_DISABLED=1`. Puede pasar el selector o el argumento `'@metricas_y_pruebas/resultados/pruebas/01_unitarias/seleccion.txt'` directamente entre comillas.

## Resultados consolidados

El 13 de diciembre de 2026 se ejecutaron **281 casos y 35 subpruebas** en Linux, Python 3.12.16 y pytest 9.1.1, sobre la base `993b900` y los cambios de esta entrega. La ejecución consolidada terminó en 38.07 s. La suma de los cinco módulos coincide con los mismos 281 casos y 35 subpruebas. JUnit informa 316 en el encabezado de la ejecución consolidada porque incluye las subpruebas.

- [Salida de pytest](salida.txt).
- [Resultado consolidado JUnit](resultado.xml).
- [Lista de selectores](seleccion.txt).
- [Pruebas de consulta de RUC con un proveedor simulado](../../../scripts/pruebas/01_unitarias/pruebas/test_miapi_ruc_unitario.py).

Las salidas y los reportes JUnit de la ejecución original conservan los nombres de archivo registrados ese día. Los archivos de selección indican las rutas que se usan actualmente. Las capturas corresponden a las comprobaciones manuales descritas en cada módulo.
