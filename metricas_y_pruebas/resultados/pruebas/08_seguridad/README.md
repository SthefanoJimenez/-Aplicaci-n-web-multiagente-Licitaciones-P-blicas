# Pruebas de seguridad de LicitaFácil · análisis estático y de dependencias

## Ejecución y resultados

El 12 de diciembre de 2026 se ejecutaron dos análisis de seguridad sobre `391b687`: **Bandit 1.9.4** sobre el código propio de la aplicación y **pip-audit 2.10.1** sobre sus dependencias declaradas.

| Análisis | Alcance | Resultado |
| --- | --- | --- |
| Bandit (SAST) | 12 378 líneas de `app/`, excluyendo `app/tests/` | 23 avisos: 1 alto, 2 medios, 20 bajos |
| pip-audit (SCA) | 68 dependencias resueltas desde `app/requirements.txt` | 29 vulnerabilidades conocidas en 2 paquetes |

Ninguna de las dos herramientas requiere la aplicación en ejecución: Bandit analiza los archivos fuente sin ejecutarlos y pip-audit consulta la base de avisos de seguridad de Python.

Los resultados están separados en dos carpetas, una por herramienta:

| Carpeta | Contenido |
| --- | --- |
| `Bandit/` | [Informe navegable](Bandit/bandit.html) · [PDF](Bandit/Bandit%20Report.pdf) · [datos](Bandit/bandit.json) · [texto plano](Bandit/bandit.txt) |
| `audit/` | [Informe navegable](audit/pip_audit.html) · [tabla](audit/pip_audit.md) · [datos](audit/pip_audit.json) · [texto plano](audit/pip_audit.txt) · [generador del HTML](../../../scripts/pruebas/08_seguridad/informe_pip_audit.py) |

## Reproducción

Desde la raíz del repositorio, con un entorno virtual de Python activo. No hace falta levantar la aplicación.

```powershell
python -m pip install bandit pip-audit

$dest = "metricas_y_pruebas/resultados/pruebas/08_seguridad"

bandit -r app -x app/tests -f html -o "$dest/Bandit/bandit.html"
bandit -r app -x app/tests -f json -o "$dest/Bandit/bandit.json"
bandit -r app -x app/tests -f txt  -o "$dest/Bandit/bandit.txt"

pip-audit -r app/requirements.txt --desc -f markdown -o "$dest/audit/pip_audit.md"
pip-audit -r app/requirements.txt -f json     -o "$dest/audit/pip_audit.json"
pip-audit -r app/requirements.txt --desc      > "$dest/audit/pip_audit.txt"

python metricas_y_pruebas/scripts/pruebas/08_seguridad/informe_pip_audit.py
```

La última línea regenera `audit/pip_audit.html` a partir del JSON, porque pip-audit no produce HTML por sí mismo. Los dos informes navegables se convierten a PDF abriéndolos en el navegador y usando Ctrl+P con la opción de gráficos de fondo activada, para que se conserven los colores de severidad.

pip-audit necesita conexión a internet y tarda entre uno y tres minutos, porque instala las dependencias en un entorno temporal para resolverlas. Si termina con el mensaje `Found N known vulnerabilities`, no es un fallo del comando: son los hallazgos. Sus resultados dependen de la fecha, porque la base de avisos se actualiza de forma continua.

## Bandit · distribución de los avisos

| Severidad | Avisos | Reglas |
| --- | --- | --- |
| Alta | 1 | B201 |
| Media | 2 | B608, B704 |
| Baja | 20 | B105 (6), B404 (3), B603 (10), B607 (1) |

Por nivel de confianza: 15 altos, 7 medios y 1 bajo.

## Bandit · triaje de los 23 avisos

Una herramienta de análisis estático señala patrones, no defectos confirmados. Cada aviso se revisó contra el código.

| Regla | Severidad | Ubicación | Hallazgo | Veredicto |
| --- | --- | --- | --- | --- |
| B201 | Alta | `app/app.py:748` | `app.run(debug=True)` activa el depurador de Werkzeug, que permite ejecutar código arbitrario. | **Defecto real, impacto bajo en producción.** Solo se ejecuta si alguien lanza `python app.py`; en Railway el arranque es por Gunicorn según el `Procfile`. Corregir leyendo el modo de una variable de entorno, con valor falso por defecto. |
| B704 | Media | `app/services/chat_formatting.py:76` | Uso de `Markup` sobre datos potencialmente no confiables, posible XSS. | **Falso positivo confirmado.** La función `_inline()` aplica `escape()` a todos los fragmentos antes de construir el marcado. |
| B608 | Media | `app/ingest_job.py:673` | Consulta SQL construida por interpolación de cadena, posible inyección. | **Falso positivo confirmado.** Los nombres de tabla proceden de la constante `SPACE_TABLES`, fija en el código; no hay entrada del usuario. |
| B603, B607, B404 | Baja | `bases_reader.py` (9), `company_documents.py` (3), `ingest_job.py` (2) | Invocación de procesos externos para OCR y extracción de texto de PDF. | **Riesgo aceptado.** Las llamadas pasan listas de argumentos fijos y no usan shell. Se recomienda fijar la ruta absoluta del ejecutable señalado por B607. |
| B105 | Baja | `app/auth.py` (6) | Posibles contraseñas escritas en el código. | **Falso positivo.** Son mensajes de error en español que contienen la palabra «contraseña». |

**Síntesis:** de los 23 avisos, 1 corresponde a un defecto real de severidad baja en el entorno de producción, 2 son falsos positivos confirmados por lectura del código y 20 son riesgos aceptados o falsos positivos de severidad baja. No se identificó ninguna vulnerabilidad explotable en el código propio de la aplicación mediante este análisis.

## pip-audit · vulnerabilidades en dependencias

| Paquete | Versión | Vulnerabilidades | Versión de corrección | Acción |
| --- | --- | --- | --- | --- |
| `pypdf` | 6.17.0 | 25 | de 6.18.0 a 6.21.4 | **Actualizar.** |
| `orjson` | 3.13.0 | 4 | ninguna publicada | **Riesgo aceptado mientras no exista parche.** |

### pypdf

Es la dependencia con la que la aplicación lee las bases de las convocatorias descargadas del SEACE y los documentos PDF que suben las empresas. Procesa archivos de origen externo, que es el escenario en el que una vulnerabilidad de análisis de PDF puede explotarse. Se recomienda actualizar por etapas y ejecutar la suite completa después de cada paso, porque el salto a la serie 7.x puede introducir cambios incompatibles en la interfaz.

No se verificó, vulnerabilidad por vulnerabilidad, si el código del proyecto ejecuta la ruta afectada. Esa verificación no es necesaria para tomar la decisión: actualizar la librería es, en cualquier caso, la acción correcta.

### orjson

Apareció entre el 28 de noviembre y el 12 de diciembre de 2026. Tiene dos particularidades que condicionan la respuesta:

1. **No está declarada en `app/requirements.txt`.** Es una dependencia transitiva, arrastrada por otro paquete.
2. **No existe versión corregida.** La 3.13.0 es la más reciente publicada, de modo que actualizar no resuelve nada.

Mientras no se publique un parche, lo correcto es registrarla como riesgo aceptado con esta justificación y repetir la auditoría periódicamente, en lugar de presentarla como un hallazgo subsanable.

## Evolución entre ejecuciones

| Fecha | Commit | Bandit | pip-audit |
| --- | --- | --- | --- |
| 28/11/2026 | `aeb51e0` | 23 avisos (1 alto, 2 medios, 20 bajos) sobre 11 078 líneas | 25 vulnerabilidades en 1 paquete |
| 12/12/2026 | `391b687` | 23 avisos (1 alto, 2 medios, 20 bajos) sobre 12 378 líneas | 29 vulnerabilidades en 2 paquetes |

El código creció en 1 300 líneas sin introducir ningún patrón peligroso nuevo: los 23 avisos son los mismos, con las líneas desplazadas por el crecimiento de los archivos. El aumento en pip-audit no procede del proyecto sino de la publicación de nuevos avisos sobre `orjson`.

## Alcance y limitaciones

Estos dos análisis examinan artefactos estáticos: el código fuente y la lista de dependencias. **No prueban la aplicación en funcionamiento.** Queda pendiente el análisis dinámico (DAST) con ZAP sobre la aplicación en ejecución, que es el único capaz de detectar fallos que solo se manifiestan en tiempo de ejecución. Hasta cerrar ese frente, esta evidencia no permite afirmar que no existan vulnerabilidades explotables.

Con independencia de estas dos herramientas, la suite de pytest contiene alrededor de cuarenta pruebas cuyo objeto es directamente un control de seguridad: sesión obligatoria en rutas privadas, CSRF en todos los formularios, política de contraseñas, límite de intentos, tokens de recuperación de un solo uso y aislamiento de documentos entre empresas. Se ejecutan en cada envío a través del flujo de integración continua.