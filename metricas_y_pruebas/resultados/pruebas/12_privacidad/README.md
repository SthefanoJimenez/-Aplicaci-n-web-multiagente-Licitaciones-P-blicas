# Prueba de privacidad (RNF-08)

## Qué mide esta carpeta

Si LicitaFácil cumple el requerimiento no funcional RNF-08: el costo que ingresa el usuario no se guarda ni se envía al modelo o a LangSmith, y los PDF de la empresa nunca se envían al modelo.

## Cómo se hizo

El script `metricas_y_pruebas/scripts/pruebas/12_privacidad/privacidad.py` corre la aplicación real (rutas, plantillas, agentes y servicios) con el cliente de pruebas de Flask, sin navegador, sin internet y sin tocar producción. Las funciones compartidas están en `metricas_y_pruebas/scripts/rnf_comun.py`:

- las cuentas van a un SQLite temporal que se borra al terminar;
- las convocatorias van a otro SQLite temporal con datos de ejemplo;
- Gemini, el SEACE y la API del OECE se reemplazan cuando la verificación lo necesita.

Se recorre el flujo real con dos espías activos:

- Gemini: un cliente falso guarda todo lo que la aplicación intenta enviar al modelo, texto y archivos, y responde con una falla para que la aplicación siga su camino sin modelo.
- LangSmith: la traza se activa con un cliente falso que guarda cada ejecución que la aplicación registraría.

Se ingresa un costo único (28.4371) y se sube un PDF con un texto marcado. Luego se buscan ambos en la cookie de sesión, en todas las tablas de la base de cuentas, en lo enviado al modelo y en las trazas.

Los controles prueban que los espías sí estaban en el camino: en el mismo recorrido, el modelo recibe un intento de llamada del asistente y LangSmith registra el análisis de mercado. Sin estos controles, no encontrar el costo podría deberse a que nada llegó a los espías.

Cada verificación se registra con lo esperado, lo obtenido y si cumple.

## Cómo reproducirlo

Desde la raíz del repositorio, con el entorno de `app/requirements-dev.txt` instalado:

```bash
python metricas_y_pruebas/scripts/pruebas/12_privacidad/privacidad.py
```

No necesita claves de Gemini ni de LangSmith, ni conexión a internet.

## Resultados

Ejecución del 12 de diciembre de 2026, commit `49727de`: 11 de 11 verificaciones cumplen.

| Aspecto | Verificaciones | Cumplen |
| --- | ---: | ---: |
| Costo | 5 | 5 |
| Control | 3 | 3 |
| PDF | 3 | 3 |
| Total | 11 | 11 |

### Detalle

| N.° | Aspecto | Verificación | Esperado | Obtenido | Cumple |
| ---: | --- | --- | --- | --- | --- |
| 1 | Costo | Veredicto con el costo ingresado (control) | HTTP 200 con el veredicto | HTTP 200; con veredicto | Sí |
| 2 | Control | La página del veredicto muestra el costo ingresado | El costo aparece en la respuesta al usuario | aparece | Sí |
| 3 | Costo | Cookie de sesión después del veredicto | No contiene el costo | no lo contiene | Sí |
| 4 | Costo | Base de cuentas completa (todas las tablas) | No contiene el costo | no lo contiene | Sí |
| 5 | Costo | Lo enviado al modelo en el recorrido (veredicto y asistente) | No contiene el costo | 1 llamada(s) al modelo; no contiene el costo | Sí |
| 6 | Costo | Lo registrado en LangSmith en el recorrido | No contiene el costo | 80 registros; no contiene el costo | Sí |
| 7 | Control | LangSmith estaba activo (registra el análisis de mercado) | Al menos 1 registro con el código del bien | 80 registros; código 12771 presente | Sí |
| 8 | Control | El modelo estaba en el camino (el asistente intentó llamarlo) | Al menos 1 intento | 1 intento(s) | Sí |
| 9 | PDF | La empresa sube un PDF con un texto marcado (control) | Documento guardado | HTTP 302; 1 documento(s) | Sí |
| 10 | PDF | Lo enviado al modelo después de subir el PDF | Ningún archivo PDF ni su texto | 3 llamada(s) al modelo; texto del PDF ausente; 0 envío(s) con un PDF | Sí |
| 11 | PDF | Lo registrado en LangSmith después de subir el PDF | Ni el PDF ni su texto | ausente | Sí |

Equipo: Darwin 27.2.0, arm, 8 núcleos, Python 3.13.16.

## Archivos de esta carpeta

| Archivo | Contenido |
| --- | --- |
| `verificaciones.csv` | Una fila por verificación: requisito, aspecto, verificación, esperado, obtenido y si cumple |
| `resumen.csv` | Verificaciones y cumplimiento por aspecto, con el total |
| `metadatos.json` | Fecha, commit, equipo, versiones y huella de los datos de entrada |