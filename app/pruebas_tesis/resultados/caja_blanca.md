# Pruebas de caja blanca

Fecha: 2026-12-05 03:30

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

## CB-01 · Tabla de reglas del veredicto (rules.py) — PASE
Caso de uso: UC-11, UC-13 · Área: Mercado · Método: Cobertura de caminos (V(G) por función) · 0.0 s
Entorno: Llamada directa a las funciones, sin red ni base de datos.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | dispersion_level · camino iqr ≤ 0.25 (límite) · iqr = 0.25 | low | low | PASE |
| 2 | dispersion_level · camino 0.25 < iqr ≤ 0.50 · iqr = 0.26 | medium | medium | PASE |
| 3 | dispersion_level · camino iqr = 0.50 (límite) · iqr = 0.5 | medium | medium | PASE |
| 4 | dispersion_level · camino iqr > 0.50 · iqr = 0.51 | high | high | PASE |
| 5 | confidence_level · rama n ≥ 30 · n = 30, iqr = 0.1 | high | high | PASE |
| 6 | confidence_level · rama n ≥ 30 · n = 30, iqr = 0.4 | medium | medium | PASE |
| 7 | confidence_level · rama n ≥ 30 · n = 30, iqr = 0.8 | low | low | PASE |
| 8 | confidence_level · rama n < 30 · n = 29, iqr = 0.1 | medium | medium | PASE |
| 9 | confidence_level · rama n < 30 · n = 29, iqr = 0.4 | low | low | PASE |
| 10 | confidence_level · rama n < 30 · n = 29, iqr = 0.8 | low | low | PASE |
| 11 | evidence_result · n = 4 | no_evidence | no_evidence | PASE |
| 12 | evidence_result · n = 5 | insufficient_evidence | insufficient_evidence | PASE |
| 13 | evidence_result · n = 9 | insufficient_evidence | insufficient_evidence | PASE |
| 14 | evidence_result · n = 10 | with_verdict | with_verdict | PASE |
| 15 | verdict · costo = 9.99 con P25 = 10 y P75 = 20 | participate | participate | PASE |
| 16 | verdict · costo = 10 con P25 = 10 y P75 = 20 | participate_with_caution | participate_with_caution | PASE |
| 17 | verdict · costo = 20 con P25 = 10 y P75 = 20 | participate_with_caution | participate_with_caution | PASE |
| 18 | verdict · costo = 20.01 con P25 = 10 y P75 = 20 | not_profitable | not_profitable | PASE |
- Nota: V(G): dispersion_level = 3, confidence_level = 2 (con 3 niveles de dispersión en cada rama), evidence_result = 3, verdict = 3.

## CB-02 · Validación de los códigos que propone el modelo (classifier.validate) — PASE
Caso de uso: UC-12 · Área: Mercado · Método: Cobertura de caminos (V(G) = 5) · 0.1 s
Entorno: Lista de códigos simulada; el catálogo CUBSO real del repositorio.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Camino 1: el código no es un número («texto») · entrada ['texto'] | válidos [] · descartados ['texto'] | válidos [] · descartados ['texto'] | PASE |
| 2 | Camino 2: el código no existe en el catálogo (1) · entrada [1] | válidos [] · descartados [1] | válidos [] · descartados [1] | PASE |
| 3 | Camino 3: código válido repetido · entrada [1399, 1399] | válidos [1399] · descartados [] | válidos [1399] · descartados [] | PASE |
| 4 | Camino 4: código válido · entrada [1399] | válidos [1399] · descartados [] | válidos [1399] · descartados [] | PASE |
| 5 | Camino 5: más de 3 válidos (se recortan a 3) · entrada [1399, 1414, 1710, 1717] | válidos [1399, 1414, 1710] · descartados [] | válidos [1399, 1414, 1710] · descartados [] | PASE |

## CB-03 · Aristas condicionales del orquestador (LangGraph) — PASE
Caso de uso: UC-11 · Área: Mercado · Método: Cobertura de decisiones (cada arista del grafo) · 0.0 s
Entorno: Estados del grafo simulados.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | has_candidates · {'candidates': [1]} | with_candidates | with_candidates | PASE |
| 2 | has_candidates · {'candidates': []} | without_candidates | without_candidates | PASE |
| 3 | evidence_level · evidencia «with_verdict» | sufficient | sufficient | PASE |
| 4 | evidence_level · evidencia «insufficient_evidence» | insufficient | insufficient | PASE |
| 5 | evidence_level · evidencia «no_evidence» | no_evidence | no_evidence | PASE |

## CB-04 · Estado de los requisitos de una convocatoria (requirements.from_chunks) — PASE
Caso de uso: UC-03 · Área: Convocatorias · Método: Cobertura de caminos (V(G) = 4) · 0.0 s
Entorno: Fragmentos de bases simulados.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Sin fragmentos y la entidad no publicó bases · estado «pendiente», publica bases: False | estado «sin_bases», disponible: False | estado «sin_bases», disponible: False | PASE |
| 2 | Lectura terminada con fragmentos · estado «extraido», publica bases: True | estado «extraido», disponible: True | estado «extraido», disponible: True | PASE |
| 3 | Marcada como leída pero sin fragmentos · estado «extraido», publica bases: True | estado «no_legible», disponible: False | estado «no_legible», disponible: False | PASE |
| 4 | Bases publicadas y aún no leídas · estado «pendiente», publica bases: True | estado «pendiente», disponible: False | estado «pendiente», disponible: False | PASE |
| 5 | Sección no encontrada · estado «seccion_no_encontrada», publica bases: True | estado «seccion_no_encontrada», disponible: False | estado «seccion_no_encontrada», disponible: False | PASE |

## CB-05 · Motivo del semáforo gris (eligibility._bases_reason) — PASE
Caso de uso: UC-14 · Área: Elegibilidad y asistente · Método: Cobertura de caminos (V(G) = 5) · 0.0 s
Entorno: Convocatorias simuladas en cada estado de lectura de bases.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Sin enlace de bases · {'bases_url': None} | El motivo dice «…todavía no publica las bases…» | La entidad todavía no publica las bases en el SEACE, así que aún no hay requisitos de calificación que compara… | PASE |
| 2 | Bases pendientes de lectura · {'bases_url': 'x', 'requirements_status': 'pendiente'} | El motivo dice «…próxima actualización…» | Las bases ya están publicadas y se leerán en la próxima actualización diaria; entonces se compararán sus requi… | PASE |
| 3 | Error de descarga · {'bases_url': 'x', 'requirements_status': 'error'} | El motivo dice «…No se pudieron descargar…» | No se pudieron descargar las bases en la última actualización; se volverá a intentar en la próxima. Este semáf… | PASE |
| 4 | Bases ilegibles · {'bases_url': 'x', 'requirements_status': 'no_legible'} | El motivo dice «…no tienen texto…» | Las bases publicadas no tienen texto que se pueda leer (por ejemplo, un escaneo de mala calidad), así que sus … | PASE |
| 5 | Sección no encontrada · {'bases_url': 'x', 'requirements_status': 'seccion_no_encontrada'} | El motivo dice «…no encontramos la sección…» | Leímos las bases, pero no encontramos la sección «Requisitos de calificación» (puede tener otro nombre o venir… | PASE |

## CB-06 · Validación de la redacción del modelo (assistant._valid_payload) — PASE
Caso de uso: UC-15 · Área: Elegibilidad y asistente · Método: Cobertura de caminos (V(G) = 6) · 0.0 s
Entorno: Respuestas de Gemini simuladas; dos convocatorias evaluadas (2001 y 2002).

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | La respuesta no es un objeto JSON | rechazada | rechazada | PASE |
| 2 | Cita solo una convocatoria que no se evaluó (9999) | rechazada | rechazada | PASE |
| 3 | Escribe un número de 7 cifras que no está en los datos | rechazada | rechazada | PASE |
| 4 | Dice «5 convocatorias» cuando se muestran 2 | aceptada sin la introducción | aceptada sin la introducción | PASE |
| 5 | Respuesta correcta | aceptada | aceptada | PASE |

## CB-07 · Verificación de cifras del análisis de bases (bases_facts.clean) — PASE
Caso de uso: UC-17 · Área: Actualización de convocatorias · Método: Cobertura de decisiones por campo · 0.0 s
Entorno: Texto de bases y respuesta del modelo simulados.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Monto escrito en las bases (150000) y página existente (3) | monto 150000.0 · años 8 · página 3 | monto 150000.0 · años 8 · página 3 | PASE |
| 2 | Monto que no aparece en las bases (999999) | monto None · años 8 · página 3 | monto None · años 8 · página 3 | PASE |
| 3 | Años que no aparecen (15) y página inexistente (99) | monto 150000.0 · años None · página None | monto 150000.0 · años None · página None | PASE |

## CB-08 · Cobertura de sentencias y ramas de la suite de pruebas — NO EJECUTADO
Caso de uso:  · Área: Todo el sistema · Método: Cobertura de sentencias y de ramas (pytest-cov) · 0.0 s
Entorno: python -m pytest --cov --cov-branch sobre app/tests (bases SQLite temporales, Gemini simulado).

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|

```
Falta pytest-cov: instálelo con «pip install pytest-cov» y vuelva a ejecutar.
```
