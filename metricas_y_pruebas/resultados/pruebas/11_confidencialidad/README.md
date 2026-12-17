# Prueba de confidencialidad (RNF-07)

## Qué mide esta carpeta

Si LicitaFácil cumple el requerimiento no funcional RNF-07: las contraseñas se guardan con hash, las claves están solo en variables de entorno, y el perfil, los documentos y los consorcios son visibles solo para su propia empresa.

## Cómo se hizo

El script `metricas_y_pruebas/scripts/pruebas/11_confidencialidad/confidencialidad.py` corre la aplicación real (rutas, plantillas, agentes y servicios) con el cliente de pruebas de Flask, sin navegador, sin internet y sin tocar producción. Las funciones compartidas están en `metricas_y_pruebas/scripts/rnf_comun.py`:

- las cuentas van a un SQLite temporal que se borra al terminar;
- las convocatorias van a otro SQLite temporal con datos de ejemplo;
- Gemini, el SEACE y la API del OECE se reemplazan cuando la verificación lo necesita.

La prueba tiene tres partes:

1. Claves en el entorno. Se revisan todos los archivos versionados en git buscando claves reales de Gemini o LangSmith y URL de base de datos con contraseña. Se comprueba que no hay ningún `.env` versionado (solo `.env.example`) y que `config.py` lee las claves de variables de entorno.
2. Contraseñas. Se registra una cuenta desde el formulario y se lee la base: la contraseña no aparece en texto plano, se guarda con hash scrypt y con sal, de modo que dos cuentas con la misma contraseña tienen hashes distintos.
3. Aislamiento entre empresas. La empresa A sube un documento y crea un consorcio. La empresa B intenta verlos, editarlos o borrarlos escribiendo su número en la URL, y revisa sus propias páginas. Un visitante sin sesión intenta entrar a las páginas privadas.

Cada verificación se registra con lo esperado, lo obtenido y si cumple.

## Cómo reproducirlo

Desde la raíz del repositorio, con el entorno de `app/requirements-dev.txt` instalado:

```bash
python metricas_y_pruebas/scripts/pruebas/11_confidencialidad/confidencialidad.py
```

No necesita claves de Gemini ni de LangSmith, ni conexión a internet.

## Resultados

Ejecución del 12 de diciembre de 2026, commit `49727de`: 23 de 23 verificaciones cumplen.

| Aspecto | Verificaciones | Cumplen |
| --- | ---: | ---: |
| Claves en el entorno | 3 | 3 |
| Contraseñas | 3 | 3 |
| Aislamiento | 17 | 17 |
| Total | 23 | 23 |

### Detalle

| N.° | Aspecto | Verificación | Esperado | Obtenido | Cumple |
| ---: | --- | --- | --- | --- | --- |
| 1 | Claves en el entorno | Archivos versionados en git revisados (494) | Ninguna clave real de Gemini, LangSmith ni URL de base con contraseña | 0 hallazgos | Sí |
| 2 | Claves en el entorno | Archivo .env fuera del repositorio | Ningún .env versionado (solo .env.example) | 0 .env versionados | Sí |
| 3 | Claves en el entorno | config.py lee las claves de variables de entorno | Las 4 claves desde os.environ | 4 de 4: GEMINI_API_KEY, SECRET_KEY, DATABASE_URL, ACCOUNTS_DATABASE_URL | Sí |
| 4 | Contraseñas | La contraseña no se guarda en texto plano | La base no contiene la contraseña | no aparece | Sí |
| 5 | Contraseñas | Algoritmo del hash | scrypt | scrypt:32768:8:1 | Sí |
| 6 | Contraseñas | Hash con sal: dos cuentas con la misma contraseña | Hashes distintos | distintos | Sí |
| 7 | Aislamiento | La empresa A sube un documento | Documento guardado | HTTP 302; id 1 | Sí |
| 8 | Aislamiento | La empresa A descarga su documento | HTTP 200 (control) | HTTP 200 | Sí |
| 9 | Aislamiento | La empresa B pide GET /documentos/1/archivo | No encontrado (HTTP 404) | HTTP 404 | Sí |
| 10 | Aislamiento | La empresa B pide GET /documentos/1/editar | No encontrado (HTTP 404) | HTTP 404 | Sí |
| 11 | Aislamiento | La empresa B pide POST /documentos/1/eliminar | No encontrado (HTTP 404) | HTTP 404 | Sí |
| 12 | Aislamiento | El documento de A sigue tras el intento de borrado de B | 1 documento | 1 | Sí |
| 13 | Aislamiento | Lista de documentos de la empresa B | No muestra el documento de A | no lo muestra | Sí |
| 14 | Aislamiento | La empresa A crea un consorcio | Consorcio creado | HTTP 302; id 1 | Sí |
| 15 | Aislamiento | La empresa B abre /consorcio/1 | No encontrado (HTTP 404) | HTTP 404 | Sí |
| 16 | Aislamiento | La empresa B intenta eliminar el consorcio de A | No encontrado y el consorcio sigue | HTTP 404; consorcios de A: 1 | Sí |
| 17 | Aislamiento | Página de consorcios de la empresa B | No muestra el consorcio de A | no lo muestra | Sí |
| 18 | Aislamiento | Perfil de la empresa B | Muestra B y no A | B sí; A no | Sí |
| 19 | Aislamiento | Visitante sin sesión pide /perfil | Redirige al ingreso (HTTP 302) | HTTP 302 -> /ingresar?next=/perfil | Sí |
| 20 | Aislamiento | Visitante sin sesión pide /documentos | Redirige al ingreso (HTTP 302) | HTTP 302 -> /ingresar?next=/documentos | Sí |
| 21 | Aislamiento | Visitante sin sesión pide /documentos/1/archivo | Redirige al ingreso (HTTP 302) | HTTP 302 -> /ingresar?next=/documentos/1/archivo | Sí |
| 22 | Aislamiento | Visitante sin sesión pide /consorcio | Redirige al ingreso (HTTP 302) | HTTP 302 -> /ingresar?next=/consorcio | Sí |
| 23 | Aislamiento | Visitante sin sesión pide /consorcio/1 | Redirige al ingreso (HTTP 302) | HTTP 302 -> /ingresar?next=/consorcio/1 | Sí |

Equipo: Darwin 27.2.0, arm, 8 núcleos, Python 3.13.16.

## Archivos de esta carpeta

| Archivo | Contenido |
| --- | --- |
| `verificaciones.csv` | Una fila por verificación: requisito, aspecto, verificación, esperado, obtenido y si cumple |
| `resumen.csv` | Verificaciones y cumplimiento por aspecto, con el total |
| `metadatos.json` | Fecha, commit, equipo, versiones y huella de los datos de entrada |