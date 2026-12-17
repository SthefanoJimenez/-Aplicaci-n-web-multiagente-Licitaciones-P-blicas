# Prueba de integridad (RNF-06)

## Qué mide esta carpeta

Si LicitaFácil cumple el requerimiento no funcional RNF-06: la aplicación resiste la inyección SQL y el XSS mediante consultas parametrizadas y protección CSRF.

## Cómo se hizo

El script `metricas_y_pruebas/scripts/pruebas/10_integridad/integridad.py` corre la aplicación real (rutas, plantillas, agentes y servicios) con el cliente de pruebas de Flask, sin navegador, sin internet y sin tocar producción. Las funciones compartidas están en `metricas_y_pruebas/scripts/rnf_comun.py`:

- las cuentas van a un SQLite temporal que se borra al terminar;
- las convocatorias van a otro SQLite temporal con datos de ejemplo;
- Gemini, el SEACE y la API del OECE se reemplazan cuando la verificación lo necesita.

Se envían a la aplicación cargas de ataque conocidas y se comprueba su efecto, no solo el código de respuesta:

| Ataque | Dónde se intenta | Qué se comprueba |
| --- | --- | --- |
| CSRF | Registro, ingreso, consorcio, asistente y cierre de sesión, sin token o con un token ajeno | El envío se rechaza, la base no cambia y la sesión de la víctima sigue activa |
| Inyección SQL | Ingreso, registro, búsqueda y filtros de convocatorias, panorama, rubros y código en la URL | No da acceso, no produce errores internos y las tablas siguen intactas al final |
| XSS | Nombre de la empresa, búsqueda de convocatorias y mensaje al asistente | La página muestra el código como texto, sin ejecutarlo |

Esta prueba complementa el análisis estático con Bandit de `pruebas/08_seguridad`: Bandit revisa el código sin ejecutarlo, y esta prueba ataca la aplicación en ejecución.

Cada verificación se registra con lo esperado, lo obtenido y si cumple.

## Cómo reproducirlo

Desde la raíz del repositorio, con el entorno de `app/requirements-dev.txt` instalado:

```bash
python metricas_y_pruebas/scripts/pruebas/10_integridad/integridad.py
```

No necesita claves de Gemini ni de LangSmith, ni conexión a internet.

## Resultados

Ejecución del 12 de diciembre de 2026, commit `49727de`: 23 de 23 verificaciones cumplen.

| Aspecto | Verificaciones | Cumplen |
| --- | ---: | ---: |
| CSRF | 7 | 7 |
| Inyección SQL | 13 | 13 |
| XSS | 3 | 3 |
| Total | 23 | 23 |

### Detalle

| N.° | Aspecto | Verificación | Esperado | Obtenido | Cumple |
| ---: | --- | --- | --- | --- | --- |
| 1 | CSRF | POST /registro sin token | Rechazado (HTTP 400) y sin cambios en la base | HTTP 400; sin cambios | Sí |
| 2 | CSRF | POST /ingresar sin token | Rechazado (HTTP 400) y sin cambios en la base | HTTP 400; sin cambios | Sí |
| 3 | CSRF | POST /consorcio sin token | Rechazado (HTTP 400) y sin cambios en la base | HTTP 400; sin cambios | Sí |
| 4 | CSRF | POST /asistente/mensaje sin token | Rechazado (HTTP 400) y sin cambios en la base | HTTP 400; sin cambios | Sí |
| 5 | CSRF | POST /salir sin token | Rechazado (HTTP 400) y sin cambios en la base | HTTP 400; sin cambios | Sí |
| 6 | CSRF | POST /consorcio con un token ajeno | Rechazado (HTTP 400) | HTTP 400 | Sí |
| 7 | CSRF | La sesión de la víctima sigue activa tras los intentos | Sesión iniciada | sí | Sí |
| 8 | Inyección SQL | Ingreso con correo y clave «' OR '1'='1' --» | Sin acceso y sin error interno | HTTP 400; sin sesión | Sí |
| 9 | Inyección SQL | Ingreso con correo y clave «admin@prueba.test' --» | Sin acceso y sin error interno | HTTP 400; sin sesión | Sí |
| 10 | Inyección SQL | Ingreso con correo y clave «' UNION SELECT email, password_hash FROM usuarios --» | Sin acceso y sin error interno | HTTP 400; sin sesión | Sí |
| 11 | Inyección SQL | Ingreso con correo y clave «'; DROP TABLE usuarios; --» | Sin acceso y sin error interno | HTTP 400; sin sesión | Sí |
| 12 | Inyección SQL | Ingreso con el correo real y clave «' OR '1'='1» | Sin acceso | HTTP 400; sin sesión | Sí |
| 13 | Inyección SQL | Registro con nombre de empresa «Robert'); DROP TABLE usuarios;--» | Se guarda como texto y la tabla de usuarios sigue intacta | guardado igual; usuarios 1 -> 2 | Sí |
| 14 | Inyección SQL | GET /convocatorias con {'q': "' OR 1=1; DROP TABLE convocatorias; --"} | Sin error interno y sin listar todo | HTTP 200; convocatorias listadas: 0 | Sí |
| 15 | Inyección SQL | GET /convocatorias con {'departamento': "' OR '1'='1"} | Sin error interno y sin listar todo | HTTP 200; convocatorias listadas: 0 | Sí |
| 16 | Inyección SQL | GET /convocatorias con {'metodo': "' OR '1'='1' --"} | Sin error interno y sin listar todo | HTTP 200; convocatorias listadas: 0 | Sí |
| 17 | Inyección SQL | GET /panorama con {'bien': "' OR 1=1 --", 'lugar': "' OR '1'='1"} | Sin error interno y sin listar todo | HTTP 200; convocatorias listadas: 0 | Sí |
| 18 | Inyección SQL | GET /rubros con {'q': "' UNION SELECT * FROM usuarios --"} | Sin error interno y sin listar todo | HTTP 200; convocatorias listadas: 0 | Sí |
| 19 | Inyección SQL | Ficha con código «' OR '1'='1» en la URL | No encontrada (sin error interno) | HTTP 404 | Sí |
| 20 | Inyección SQL | Tablas intactas después de los intentos | Mismas convocatorias y la tabla de usuarios existe | convocatorias 3 -> 3; usuarios 2 | Sí |
| 21 | XSS | Nombre de empresa con «<script>» en el perfil | Se muestra escapado, no como código | escapado | Sí |
| 22 | XSS | Búsqueda de convocatorias con «<script>» | Se muestra escapado, no como código | escapado | Sí |
| 23 | XSS | Mensaje al asistente con «<img onerror>» | La respuesta no devuelve la etiqueta ejecutable | HTTP 200; sin etiqueta | Sí |

Equipo: Darwin 27.2.0, arm, 8 núcleos, Python 3.13.16.

## Archivos de esta carpeta

| Archivo | Contenido |
| --- | --- |
| `verificaciones.csv` | Una fila por verificación: requisito, aspecto, verificación, esperado, obtenido y si cumple |
| `resumen.csv` | Verificaciones y cumplimiento por aspecto, con el total |
| `metadatos.json` | Fecha, commit, equipo, versiones y huella de los datos de entrada |