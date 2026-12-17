# Pruebas de integración

## Qué mide esta carpeta

Si los módulos de LicitaFácil funcionan juntos: el controlador de Flask con el servicio de datos, la autenticación, el agente clasificador con la matriz TF-IDF del catálogo, el analista de mercado con sus reglas, el panorama, las convocatorias, los documentos y los consorcios. Cada caso hace una petición HTTP a la aplicación real y comprueba el código de respuesta.

## Cómo se hizo

El script `metricas_y_pruebas/scripts/pruebas/02_integracion/test_integracion_sistema.py` importa la aplicación de `app/`, activa su modo de pruebas y recorre 12 casos con el cliente de pruebas de Flask, en orden: primero las páginas públicas, luego el registro de una cuenta nueva y las páginas que necesitan sesión, y al final el cierre de sesión. Para cada caso anota el resultado esperado, el obtenido, el estado y el tiempo en milisegundos.

| Caso | Módulos integrados | Petición |
| --- | --- | --- |
| INT-01 | Flask, servicio de datos y plantillas | `GET /` |
| INT-02 | Flask y autenticación | `GET /perfil` sin sesión |
| INT-03 | Flask, autenticación y base de cuentas | `POST /registro` |
| INT-04 | Flask, autenticación y perfil | `GET /perfil` con sesión |
| INT-05 | Flask, clasificador (TF-IDF) y catálogo | `GET /candidatos/directo` con «cemento» |
| INT-06 | Flask y clasificador con o sin modelo | `POST /candidatos` |
| INT-07 | Flask, analista de mercado y reglas | `GET /mercado?cubso=12771` |
| INT-08 | Flask y panorama del mercado | `GET /panorama` con filtros |
| INT-09 | Flask y base de convocatorias | `GET /convocatorias` |
| INT-10 | Flask, documentos y autenticación | `GET /documentos` |
| INT-11 | Flask, consorcios y autenticación | `GET /consorcio` |
| INT-12 | Flask y autenticación | `GET /salir` y luego `GET /perfil` |

## Cómo reproducirlo

Desde la raíz del repositorio:

```bash
python metricas_y_pruebas/scripts/pruebas/02_integracion/test_integracion_sistema.py
```

El script carga la configuración del archivo `.env` del proyecto. Si ese archivo apunta a la base de datos de producción, el registro de INT-03 se intenta contra ella.

`generar_anexos_integracion_word.py`, en la misma carpeta de scripts, arma un documento Word de anexos con estos resultados y con capturas de pantalla tomadas en el equipo de quien lo generó; las rutas de esas capturas están escritas en el script.

## Resultados

Ejecución del 14 de diciembre de 2026: 12 casos, 6 aprobados y 6 fallidos, con una latencia promedio de 102,28 ms.

| Estado | Casos |
| --- | --- |
| Aprobados | INT-01, INT-02, INT-05, INT-06, INT-08, INT-09 |
| Fallidos | INT-03, INT-04, INT-07, INT-10, INT-11, INT-12 |

## Por qué fallan seis casos

Los seis fallos vienen de cómo el script hace las peticiones, no de la aplicación:

- INT-03 (HTTP 400). El script envía el registro sin el token CSRF del formulario. La aplicación genera y valida su propio token (`csrf_token` en `app/auth.py`), así que poner `WTF_CSRF_ENABLED` en `False`, como hace el script, no lo omite: la aplicación rechaza el envío, como debe.
- INT-04, INT-10 e INT-11 (HTTP 302). Como el registro no se completó, no hay sesión y las páginas privadas redirigen al ingreso.
- INT-07 (HTTP 302). La ruta `/mercado` toma el bien confirmado de la sesión, no del parámetro `cubso` de la URL; sin un bien confirmado, redirige a la descripción del producto.
- INT-12 (HTTP 405 y 302). El cierre de sesión es `POST /salir`; el script lo pide con `GET`.

Para que estos casos prueben la integración, el script tendría que leer el token CSRF del formulario antes de cada envío, confirmar un bien antes de abrir `/mercado` y cerrar la sesión con `POST`.

## Archivos de esta carpeta

| Archivo | Contenido |
| --- | --- |
| `resultados_pruebas_integracion.csv` | Un caso por fila: escenario, módulos integrados, petición, resultado esperado, resultado obtenido, estado, tiempo y fecha |
| `resumen_integracion_modulos.csv` | Total de casos, aprobados, fallidos, tasa de éxito, latencia promedio y fecha |