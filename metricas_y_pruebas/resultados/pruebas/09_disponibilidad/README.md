# Prueba de disponibilidad (RNF-05)

## Qué mide esta carpeta

Si LicitaFácil cumple el requerimiento no funcional RNF-05: si Gemini, la API del OECE, el SEACE o la base de datos fallan, la aplicación sigue respondiendo, avisa del fallo y muestra la última actualización.

## Cómo se hizo

El script `metricas_y_pruebas/scripts/pruebas/09_disponibilidad/disponibilidad.py` corre la aplicación real (rutas, plantillas, agentes y servicios) con el cliente de pruebas de Flask, sin navegador, sin internet y sin tocar producción. Las funciones compartidas están en `metricas_y_pruebas/scripts/rnf_comun.py`:

- las cuentas van a un SQLite temporal que se borra al terminar;
- las convocatorias van a otro SQLite temporal con datos de ejemplo;
- Gemini, el SEACE y la API del OECE se reemplazan cuando la verificación lo necesita.

Es una prueba de interrupción. Se provoca cada falla, una a la vez, y se comprueba tres cosas: que la aplicación no responde con un error interno (HTTP 500), que muestra un aviso, y que las partes que no dependen del servicio caído siguen funcionando.

| Falla provocada | Qué se comprueba |
| --- | --- |
| Ninguna (línea base) | Las convocatorias cargan con todos los servicios activos |
| Gemini caído | La clasificación avisa del fallo y ofrece la búsqueda sin IA; la búsqueda en el catálogo, el asistente y el panorama del mercado siguen respondiendo |
| API del OECE caída | La ingesta diaria registra la falla y las convocatorias ya guardadas se siguen mostrando |
| SEACE caído | La descarga de las bases muestra un aviso en lugar de un error interno |
| Base de convocatorias caída | El listado, el estado de la base y el panorama (datos históricos) responden sin error interno |
| Base de cuentas caída | El ingreso y el perfil avisan que el servicio no está disponible; el panorama sin sesión sigue funcionando |
| Recuperación | Cuando la base de cuentas vuelve, el perfil se abre de nuevo |

Cada verificación se registra con lo esperado, lo obtenido y si cumple.

## Cómo reproducirlo

Desde la raíz del repositorio, con el entorno de `app/requirements-dev.txt` instalado:

```bash
python metricas_y_pruebas/scripts/pruebas/09_disponibilidad/disponibilidad.py
```

No necesita claves de Gemini ni de LangSmith, ni conexión a internet.

## Resultados

Ejecución del 12 de diciembre de 2026, commit `49727de`: 16 de 16 verificaciones cumplen.

| Aspecto | Verificaciones | Cumplen |
| --- | ---: | ---: |
| Línea base | 1 | 1 |
| Gemini caído | 4 | 4 |
| API del OECE caída | 3 | 3 |
| SEACE caído | 1 | 1 |
| Base de convocatorias caída | 3 | 3 |
| Base de cuentas caída | 3 | 3 |
| Recuperación | 1 | 1 |
| Total | 16 | 16 |

### Detalle

| N.° | Aspecto | Verificación | Esperado | Obtenido | Cumple |
| ---: | --- | --- | --- | --- | --- |
| 1 | Línea base | Convocatorias con todos los servicios activos | HTTP 200 y fecha de la última actualización | HTTP 200; muestra la fecha | Sí |
| 2 | Gemini caído | Clasificar un bien con el modelo | Aviso del fallo (no HTTP 500) y salida sin IA | HTTP 503; ofrece la búsqueda sin IA; 2 intento(s) de llamada al modelo | Sí |
| 3 | Gemini caído | Búsqueda en el catálogo sin IA | HTTP 200 con candidatos | HTTP 200; 3 candidatos | Sí |
| 4 | Gemini caído | Consulta al asistente de postulación | Respuesta (no HTTP 500) con texto para el usuario | HTTP 200; estado «answered»; 1 intento(s) de llamada al modelo | Sí |
| 5 | Gemini caído | Panorama del mercado (no usa el modelo) | HTTP 200 | HTTP 200 | Sí |
| 6 | API del OECE caída | Ingesta diaria con la fuente sin responder | Ejecución registrada como fallida, sin borrar datos | estado «fallida»; vigentes 3 antes y 3 después | Sí |
| 7 | API del OECE caída | Convocatorias después de la falla | HTTP 200, aviso de la falla y fecha de la última actualización correcta | HTTP 200; aviso sí; fecha sí | Sí |
| 8 | API del OECE caída | Las convocatorias guardadas se siguen mostrando | Las 3 convocatorias de ejemplo | 3 de 3 | Sí |
| 9 | SEACE caído | Descargar las bases de una convocatoria | Aviso del fallo (no HTTP 500) | HTTP 502; muestra el aviso | Sí |
| 10 | Base de convocatorias caída | Listado de convocatorias | HTTP 200 con aviso de que la base no respondió | HTTP 200; avisa | Sí |
| 11 | Base de convocatorias caída | Estado de la base (JSON) | HTTP 503 con el motivo | HTTP 503; motivo «sin_conexion» | Sí |
| 12 | Base de convocatorias caída | Panorama del mercado (datos históricos) | HTTP 200 | HTTP 200 | Sí |
| 13 | Base de cuentas caída | Ingresar con una cuenta | Aviso de servicio no disponible (HTTP 503, no 500) | HTTP 503; avisa | Sí |
| 14 | Base de cuentas caída | Abrir el perfil con la sesión iniciada | Aviso de servicio no disponible (HTTP 503, no 500) | HTTP 503 | Sí |
| 15 | Base de cuentas caída | Panorama del mercado sin sesión | HTTP 200 | HTTP 200 | Sí |
| 16 | Recuperación | Perfil cuando la base de cuentas vuelve | HTTP 200 con la misma sesión | HTTP 200 | Sí |

Equipo: Darwin 27.2.0, arm, 8 núcleos, Python 3.13.16.

## Archivos de esta carpeta

| Archivo | Contenido |
| --- | --- |
| `verificaciones.csv` | Una fila por verificación: requisito, aspecto, verificación, esperado, obtenido y si cumple |
| `resumen.csv` | Verificaciones y cumplimiento por aspecto, con el total |
| `metadatos.json` | Fecha, commit, equipo, versiones y huella de los datos de entrada |