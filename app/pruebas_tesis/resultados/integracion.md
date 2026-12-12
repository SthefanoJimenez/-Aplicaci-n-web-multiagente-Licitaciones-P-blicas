# Pruebas de integración

Fecha: 2026-12-05 03:31

- sistema: Darwin 27.2.0 (arm64)
- python: 3.13.16
- commit: 0bb2a37
- modelo_texto: gemini-3.1-flash-lite
- modelo_vectores: gemini-embedding-001
- gemini_configurado: sí
- base_convocatorias: Neon (PostgreSQL)
- base_cuentas_de_prueba: SQLite temporal (se borra al terminar)
- langsmith: activo
- ocr: tesseract

## PI-01 · Conexión a la base de convocatorias en solo lectura — PASE
Caso de uso: UC-02, UC-16 · Área: Convocatorias · Método: Integración aplicación ↔ base de datos (PostgreSQL/Neon) · 6.6 s
Entorno: DATABASE_URL del .env; escritura bloqueada por el script.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Contar convocatorias vigentes | Responde con un número mayor que cero | 3428 vigentes en 700 ms | PASE |
| 2 | Agrupar por estado de lectura de bases | Devuelve los estados (extraido, pendiente, …) | pendiente: 3247, extraido: 170, seccion_no_encontrada: 10, error: 1 | PASE |
| 3 | Intentar escribir (UPDATE que no cambia nada) | El script lo bloquea: la base queda intacta | RuntimeError: bloqueada | PASE |

## PI-02 · Google Gemini: generación de JSON — PASE
Caso de uso:  · Área: Servicios externos · Método: Integración aplicación ↔ API de Gemini · 1.8 s
Entorno: Modelo gemini-3.1-flash-lite.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Pedir un JSON fijo | Devuelve {ok: true} | {'ok': True, 'palabra': 'licitación'} en 1.8 s | PASE |

## PI-03 · Google Gemini: vectores (embeddings) — PASE
Caso de uso:  · Área: Servicios externos · Método: Integración aplicación ↔ API de Gemini · 1.0 s
Entorno: Modelo gemini-embedding-001, dimensión esperada 768.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Vectores de 3 textos | Dimensión 768 | dimensión {768} | PASE |
| 2 | «garantía» frente a «carta fianza» y a «pollos» | Más parecido a «carta fianza» | carta fianza 0.915 · pollos 0.675 | PASE |

## PI-04 · Orquestador, tramo 1: identificar el bien — PASE
Caso de uso: UC-12 · Área: Mercado · Método: Integración LangGraph ↔ agente clasificador ↔ Gemini ↔ catálogo CUBSO · 3.6 s
Entorno: Descripciones reales; Gemini real.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | «cemento portland tipo I bolsa de 42.5 kg» | Resultado «candidatos» con 1 a 3 códigos que existen en el catálogo | candidates · [12771] | PASE |
| 2 | «fierro corrugado de media pulgada» | Resultado «candidatos» con 1 a 3 códigos que existen en el catálogo | candidates · [130023] | PASE |

## PI-05 · Orquestador, tramo 2: analizar el mercado — PASE
Caso de uso: UC-13 · Área: Mercado · Método: Integración LangGraph ↔ agente analista ↔ datos históricos (CSV) · 0.2 s
Entorno: Datos históricos de adjudicaciones del repositorio; sin Gemini.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Cemento portland tipo I (12771) | Rango con veredicto posible (10 o más adjudicaciones) | range_with_evidence · 1669 adjudicaciones | PASE |
| 2 | Malla de alambre galvanizada (315597) | Rango solo como referencia (5 a 9) | range_for_reference · 7 adjudicaciones | PASE |
- Nota: El catálogo solo incluye bienes con 5 o más adjudicaciones; el camino «sin evidencia» del tramo 2 se prueba en caja blanca (CB-03).

## PI-06 · Web + cuentas + motor de elegibilidad + base de convocatorias — PASE
Caso de uso: UC-07, UC-08, UC-14, UC-18 · Área: Elegibilidad y asistente · Método: Integración Flask ↔ base de cuentas ↔ motor de elegibilidad ↔ base de convocatorias · 9.0 s
Entorno: Empresa de prueba en SQLite temporal; convocatoria vigente real (solo lectura).

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Registrar la cuenta | HTTP 302 a /perfil | HTTP 302 | PASE |
| 2 | Guardar el perfil de la empresa | HTTP 302 y perfil guardado | HTTP 302 · RUC guardado: 20123456789 | PASE |
| 3 | Subir la constancia del RNP | HTTP 302 y un documento guardado | HTTP 302 · documentos: 1 | PASE |
| 4 | Registrar un contrato parecido a la convocatoria | HTTP 302 y un contrato registrado | HTTP 302 · contratos: 1 | PASE |
| 5 | Abrir la ficha de la convocatoria con la sesión iniciada | HTTP 200 con el semáforo de la empresa | HTTP 200 · semáforo: Cumple por sí sola | PASE |
| 6 | Evaluar la elegibilidad con el motor | Un color y un control por requisito; la experiencia registrada se usa en la comparación | color verde · 7 controles · experiencia: Se parece a 1 de sus contratos de servicios: «CONTRATACION DEL SERVICIO DE CONSULTORIA DE OBRA PARA LA SUPERVISION DE LA | PASE |
- Nota: Convocatoria usada: 1271726 · CONTRATACION DEL SERVICIO DE CONSULTORIA DE OBRA PARA LA SUPERVISION DE LA EJECUCION DE LA IOARR: RE · requisitos: extraido
Evidencias: evidencias/PI-06_ficha.html

## PI-07 · Asistente de postulación completo — PASE
Caso de uso: UC-15 · Área: Elegibilidad y asistente · Método: Integración LangGraph ↔ motor de elegibilidad ↔ base de convocatorias ↔ Gemini · 20.3 s
Entorno: Empresa de prueba en SQLite temporal con el rubro de una convocatoria real.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Preguntar «¿A qué convocatorias puedo postular?» | Responde con convocatorias y su semáforo | estado answered · 8 convocatorias · 13.1 s | PASE |
| 2 | Comprobar en la base cada convocatoria citada | Todas existen (ninguna inventada) | 8 de 8 existen | PASE |
| 3 | Redacción con Gemini | Gemini responde y su redacción se acepta, o se usa el texto determinista | llamadas: ['ok'] · redacción aceptada: sí | PASE |

## PI-08 · API de Contrataciones Abiertas (OECE) — PASE
Caso de uso: UC-16 · Área: Actualización de convocatorias · Método: Integración ingesta ↔ API OCDS · 3.5 s
Entorno: Cliente identificado como «Mozilla/5.0 (Macintosh; Intel Mac OS X 1»; solo encabezados.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Consultar listado /files (página 1) | HTTP 200 | 200 · application/json | PASE |
| 2 | Consultar archivo 2026-12 (figura en /files) | HTTP 200 (o 404 si el mes aún no se publica) | 200 · application/zip | PASE |
| 3 | Consultar archivo 2026-11 (figura en /files) | HTTP 200 (o 404 si el mes aún no se publica) | 200 · application/zip | PASE |

## PI-09 · Descarga de bases desde el SEACE — PASE
Caso de uso: UC-04 · Área: Convocatorias · Método: Integración aplicación ↔ SEACE · 6.2 s
Entorno: Bases de una convocatoria vigente real; se leen solo los primeros bytes.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Descargar las bases de 1271726 | Un archivo reconocible (PDF, Word o comprimido) | formato pdf · 262144 bytes iniciales en 2.9 s | PASE |
| 2 | Descargar por la aplicación (/convocatorias/<código>/bases) | HTTP 200 con el nombre y la extensión real del archivo | HTTP 200 · attachment; filename="bases_1271726.pdf" | PASE |

## PI-10 · Lectura de bases: descarga, texto, sección, vectores y análisis — PASE
Caso de uso: UC-17 · Área: Actualización de convocatorias · Método: Integración lector de bases ↔ OCR ↔ Gemini (vectores y análisis), sin guardar · 46.0 s
Entorno: Bases reales de una convocatoria vigente; nada se guarda en la base.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Leer las bases y ubicar la sección de requisitos | Estado «extraido» con la sección y su página | estado extraido · 12000 caracteres · documento bases.pdf · fuente ocr | PASE |
| 2 | Dividir en fragmentos y generar vectores | Un vector por fragmento | 15 fragmentos · 15 vectores | PASE |
| 3 | Analizar los requisitos con Gemini y verificar las cifras | Requisitos en JSON; solo se conservan cifras escritas en las bases | 4 requisitos · 1 con monto mínimo verificado | PASE |
- Nota: Convocatoria 1271726 · 44.7 s en total

## PI-11 · Trazas en LangSmith — PASE
Caso de uso:  · Área: Servicios externos · Método: Integración aplicación ↔ LangSmith · 8.7 s
Entorno: Proyecto de LangSmith del .env.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Buscar trazas de los últimos 30 minutos en el proyecto «licitafacil» | Aparecen las trazas del clasificador y del analista de esta ejecución | 20 trazas: Analyze the market, Assistant: Tender Qualification, Compute competition, Compute price range, Describe market, Filter awards, Gemini, Gemini embeddin | PASE |
