# Pruebas de rendimiento · entorno desplegado en Railway

## Qué mide esta carpeta

El **rendimiento** del producto tal como lo percibe el usuario: cuánto tarda cada página en responder y cuántas peticiones por segundo atiende el servidor. A diferencia de la concurrencia y la carga, que se fijan en la herramienta, el rendimiento es lo que el sistema devuelve y es lo único que el usuario nota.

Esta es la medición que describe el comportamiento real de LicitaFácil. Las corridas de la carpeta `pruebas/07_carga_local` se hicieron contra el servidor de desarrollo en un equipo personal y sirven para caracterizar el código, no para hablar del producto.

## Cómo se ejecutó

| Elemento | Configuración |
| --- | --- |
| Destino | `https://web-production-95f45836.up.railway.app` |
| Fecha | 12 de diciembre de 2026, 06:24 (commit `49727de`) |
| Servidor | Gunicorn con 1 worker, 4 hilos, tiempo máximo de 120 s y `--preload` |
| Generador | Locust 2.48.0, desde macOS con 8 núcleos y Python 3.13.16 |
| Escalones | 2, 10, 20 y 50 usuarios, tres minutos cada uno |
| Calentamiento | `/healthz` en 305 ms y la portada en 311 ms |

**Los tiempos incluyen la red hasta Railway.** El calentamiento sitúa ese costo en unos 305 ms: es el suelo por debajo del cual ninguna petición puede bajar.

## Resultado frente al RNF-01

El requisito exige un percentil 95 de 3 000 ms o menos en las páginas que no usan el modelo, y de 15 000 ms o menos en el asistente.

| Usuarios | Peticiones | Errores | Peticiones/s | Mediana | p95 | Veredicto |
| ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 2 | 211 | 0,00 % | 1,18 | 400 ms | 3 600 ms | **No cumple** |
| 10 | 525 | 0,00 % | 2,95 | 1 000 ms | 7 200 ms | **No cumple** |
| 20 | 463 | 0,00 % | 2,78 | 4 900 ms | 14 000 ms | **No cumple** |
| 50 | 408 | 0,25 % | 2,55 | 15 000 ms | 34 000 ms | **No cumple** |

**El umbral se incumple desde el primer escalón.** Con apenas dos usuarios el percentil 95 ya alcanza 3 600 ms. No es un problema que aparezca bajo carga: está presente desde el principio.

El rendimiento se estanca en unas 3 peticiones por segundo y **retrocede** al pasar de 10 a 50 usuarios, de 2,95 a 2,55. Añadir usuarios no aumenta el trabajo atendido: solo alarga la cola.

## Dónde está el cuello de botella

El dato decisivo está en el desglose por ruta del primer escalón. Con solo dos usuarios no hay prácticamente contención, de modo que el tiempo medido es el que cada página cuesta por sí misma.

| Ruta | Mediana | p95 |
| --- | ---: | ---: |
| `/convocatorias?para_mi=1` | **6 500 ms** | **6 600 ms** |
| `/convocatorias` con filtros | **3 600 ms** | **4 380 ms** |
| `/ingresar` (POST) | 1 181 ms | 1 180 ms |
| `/confirmar` | 680 ms | 940 ms |
| `/evaluar/mi-producto` | 580 ms | 680 ms |
| `/healthz` (calentamiento) | 305 ms | — |

**Dos páginas son lentas por sí mismas**, con independencia de la carga: el listado personalizado de convocatorias y el listado con filtros. El resto del sistema responde por debajo del segundo en ese mismo escalón. Como el servidor atiende con un solo worker, todo lo demás acaba encolándose detrás de esas dos páginas, y eso explica por qué el conjunto se degrada tan deprisa.

**Consecuencia práctica: aumentar los recursos del servidor no resolvería el incumplimiento en el primer escalón**, porque con dos usuarios no hay competencia por el procesador. Lo que hay que revisar es el filtro de elegibilidad de esa ruta: la consulta que ejecuta, los índices disponibles en la base y si el resultado puede guardarse en caché entre peticiones.

## El asistente

Medido por separado con veinte consultas reales espaciadas cuatro segundos entre sí.

| Medida | Valor | Umbral | Veredicto |
| --- | ---: | ---: | --- |
| Percentil 50 | 7 663 ms | — | — |
| Percentil 95 | **8 614 ms** | 15 000 ms | **Cumple** |
| Máximo | 8 794 ms | — | — |
| Tasa de error | 0,00 % | — | Sin fallos |

Dieciocho consultas se resolvieron como respuesta del asistente y dos derivaron en la vista de documentos. El contraste merece señalarse porque es contraintuitivo: **la parte del sistema que llama a un modelo de lenguaje externo cumple su umbral, y las páginas que solo consultan la base de datos no cumplen el suyo.**

## Comparación con el entorno local

| Medida | Local | Railway |
| --- | --- | --- |
| Rendimiento máximo | 107,71 pet/s con 400 usuarios | 2,95 pet/s con 10 usuarios |
| Concurrencia sin superar umbrales | 250 usuarios | Ninguna: falla desde el escalón de 2 |
| Configuración | Servidor de desarrollo, 8 núcleos | Gunicorn, 1 worker y 4 hilos |

La diferencia no se explica solo por la red, que aporta unos 305 ms, ni solo por el número de workers. La causa principal es que el escenario local nunca ejercitó las rutas que resultaron lentas: recorría el flujo de evaluación, mientras que el listado personalizado de convocatorias, que es la ruta más costosa, solo aparece en el escenario ejecutado contra Railway.

## Qué queda sin medir

Esta corrida **no instrumentó la memoria ni el procesador del contenedor**. El RNF-03 debe evidenciarse con una captura del panel de métricas de Railway tomada durante la corrida, que no forma parte de esta entrega.

## Archivos

| Archivo | Contenido |
| --- | --- |
| `resumen_etapas.csv` | Resultados agregados de los cuatro escalones |
| `resumen_rutas.csv` | Tiempos por ruta y escalón: origen del diagnóstico anterior |
| `cumplimiento_umbrales.csv` | Contraste de cada medición con los umbrales del RNF-01 y el RNF-02 |
| `asistente.csv` | Las 20 consultas al asistente con su tiempo y estado |
| `calentamiento.csv` | Tiempos de despertado, origen del suelo de red |
| `metadatos.json` | Host, commit, configuración de Gunicorn, versiones y huellas de las entradas |
| `u{2,10,20,50}_informe.html` | Informe completo de cada escalón, con gráficas |
| `u*_stats.csv`, `u*_failures.csv`, `u*_exceptions.csv` | Datos crudos de Locust por escalón |

## Reproducción

```bash
curl https://web-production-95f45836.up.railway.app/healthz   # despertar la instancia

locust -f metricas_y_pruebas/scripts/pruebas/06_carga_railway/locustfile.py \
  --host https://web-production-95f45836.up.railway.app \
  --headless -u 20 -r 5 -t 3m \
  --csv resultados/railway_20u --html resultados/railway_20u.html
```

El escenario crea cuentas de prueba **en la base de datos de producción**. Elimínelas al terminar, revisando antes las tablas que dependen de la de usuarios. No conviene ejecutar estas corridas durante una demostración o una sustentación.
