# Pruebas unitarias

Fecha: 2026-12-05 03:29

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

## PU-01 · Lectura del costo unitario (evaluator.parse_cost) — PASE
Caso de uso: UC-11 · Área: Mercado · Método: Prueba unitaria con datos tabulados · 0.0 s
Entorno: Llamada directa a la función con datos preparados; sin red, base de datos ni modelo de lenguaje.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | «30.5» | 30.5 | 30.5 | PASE |
| 2 | «30,50» | 30.5 | 30.5 | PASE |
| 3 | «12,503» | 12.503 | 12.503 | PASE |
| 4 | «1,234.50» | 1234.5 | 1234.5 | PASE |
| 5 | «S/ 28.10» | 28.1 | 28.1 | PASE |
| 6 | « 7 » | 7.0 | 7.0 | PASE |
| 7 | «» | Lanza InvalidCost con un mensaje para el usuario | InvalidCost: Escriba su costo por unidad para compararlo con el mercado. | PASE |
| 8 | «abc» | Lanza InvalidCost con un mensaje para el usuario | InvalidCost: Escriba solo el número, por ejemplo 28.50. | PASE |
| 9 | «0» | Lanza InvalidCost con un mensaje para el usuario | InvalidCost: El costo debe ser un número mayor que cero. | PASE |
| 10 | «-5» | Lanza InvalidCost con un mensaje para el usuario | InvalidCost: El costo debe ser un número mayor que cero. | PASE |
| 11 | «1e12» | Lanza InvalidCost con un mensaje para el usuario | InvalidCost: El costo debe ser un número mayor que cero. | PASE |
| 12 | «12..5» | Lanza InvalidCost con un mensaje para el usuario | InvalidCost: Escriba solo el número, por ejemplo 28.50. | PASE |

## PU-02 · Validación de códigos CUBSO (classifier.validate) — PASE
Caso de uso: UC-12 · Área: Mercado · Método: Prueba unitaria · 0.1 s
Entorno: Llamada directa a la función con datos preparados; sin red, base de datos ni modelo de lenguaje.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | [12771, 99999999, 12771, «texto»] | válidos [12771] · descartados [99999999, 'texto'] | válidos [12771] · descartados [99999999, 'texto'] | PASE |

## PU-03 · Formato real de las bases (bases_download.detect_kind) — PASE
Caso de uso: UC-04 · Área: Convocatorias · Método: Prueba unitaria · 0.1 s
Entorno: Llamada directa a la función con datos preparados; sin red, base de datos ni modelo de lenguaje.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Primeros bytes de un PDF | pdf | pdf | PASE |
| 2 | ZIP con «word/» (DOCX) | docx | docx | PASE |
| 3 | ZIP con «xl/» (XLSX) | xlsx | xlsx | PASE |
| 4 | ZIP común | zip | zip | PASE |
| 5 | RAR | rar | rar | PASE |
| 6 | Word 97-2003 (.doc) | doc | doc | PASE |
| 7 | Página HTML | None | None | PASE |

## PU-04 · Raíces de palabras de la experiencia (experience.stem) — PASE
Caso de uso: UC-18 · Área: Cuenta y empresa · Método: Prueba unitaria · 0.0 s
Entorno: Llamada directa a la función con datos preparados; sin red, base de datos ni modelo de lenguaje.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | «monitoreo» | monitore | monitore | PASE |
| 2 | «monitores» | monitor | monitor | PASE |
| 3 | «cámaras» | cámar | cámar | PASE |
| 4 | «servidores» | servidor | servidor | PASE |
| 5 | «fotovoltaicos» | fotovoltaic | fotovoltaic | PASE |
| 6 | «monitoreo» frente a «monitores» | Raíces distintas (no se confunden) | distintas | PASE |

## PU-05 · Parecido entre un contrato y una convocatoria (experience.best_match) — PASE
Caso de uso: UC-14, UC-18 · Área: Elegibilidad y asistente · Método: Prueba unitaria · 0.0 s
Entorno: Llamada directa a la función con datos preparados; sin red, base de datos ni modelo de lenguaje.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Contrato «monitoreo vehicular GPS» frente a «SERVICIO DE MONITOREO SATELITAL GPS DE UNIDADES» | se parece | se parece | PASE |
| 2 | Contrato «monitoreo vehicular GPS» frente a «CONTRATACION DEL SERVICIO DE MONITOREO VEHICULAR» | se parece | se parece | PASE |
| 3 | Contrato «monitoreo vehicular GPS» frente a «ADQUISICION DE MONITORES DE FUNCIONES VITALES» | no se parece | no se parece | PASE |
| 4 | Contrato «monitoreo vehicular GPS» frente a «ADQUISICION DE COMBUSTIBLE DIESEL B5» | no se parece | no se parece | PASE |

## PU-06 · Unión de fragmentos de las bases sin texto repetido (requirements.merge_chunks) — PASE
Caso de uso: UC-03 · Área: Convocatorias · Método: Prueba unitaria · 0.0 s
Entorno: Llamada directa a la función con datos preparados; sin red, base de datos ni modelo de lenguaje.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Dos fragmentos que comparten ~90 caracteres | La cifra S/ 150,000.00 aparece una sola vez | aparece 1 vez/veces | PASE |

## PU-07 · Procedimientos en los que se puede postular (ocds_source.is_postulable) — PASE
Caso de uso: UC-16 · Área: Actualización de convocatorias · Método: Prueba unitaria · 0.0 s
Entorno: Llamada directa a la función con datos preparados; sin red, base de datos ni modelo de lenguaje.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Procedimiento «Licitación Pública» | postulable | postulable | PASE |
| 2 | Procedimiento «Concurso Público Abreviado» | postulable | postulable | PASE |
| 3 | Procedimiento «Subasta Inversa Electrónica» | postulable | postulable | PASE |
| 4 | Procedimiento «Contratación Directa» | no postulable | no postulable | PASE |
| 5 | Procedimiento «Comparación de Precios» | no postulable | no postulable | PASE |
| 6 | Procedimiento «Adjudicación Simplificada» | no postulable | no postulable | PASE |
| 7 | Procedimiento «Acuerdo Marco» | no postulable | no postulable | PASE |
| 8 | Procedimiento «None» | postulable | postulable | PASE |

## PU-08 · Formato del RUC (accounts.valid_ruc) — PASE
Caso de uso: UC-07 · Área: Cuenta y empresa · Método: Prueba unitaria · 0.0 s
Entorno: Llamada directa a la función con datos preparados; sin red, base de datos ni modelo de lenguaje.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | «20123456789» | válido | válido | PASE |
| 2 | «10456789012» | válido | válido | PASE |
| 3 | «2012345678» | inválido | inválido | PASE |
| 4 | «201234567890» | inválido | inválido | PASE |
| 5 | «20-12345678» | inválido | inválido | PASE |
| 6 | «２０１２３４５６７８９» | inválido | inválido | PASE |

## PU-09 · Cifras escritas en el texto de las bases (bases_facts.numbers_in) — PASE
Caso de uso: UC-17 · Área: Actualización de convocatorias · Método: Prueba unitaria · 0.0 s
Entorno: Llamada directa a la función con datos preparados; sin red, base de datos ni modelo de lenguaje.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Buscar 1250000 en «Monto facturado: S/ 1 250 000.00 en los últimos ocho años; personal: dos ingenieros; 1.250,50 soles.» | Lo encuentra | lo encuentra | PASE |
| 2 | Buscar 2 en «Monto facturado: S/ 1 250 000.00 en los últimos ocho años; personal: dos ingenieros; 1.250,50 soles.» | Lo encuentra | lo encuentra | PASE |
| 3 | Buscar 1250.5 en «Monto facturado: S/ 1 250 000.00 en los últimos ocho años; personal: dos ingenieros; 1.250,50 soles.» | Lo encuentra | lo encuentra | PASE |

## PU-10 · Pruebas automáticas del repositorio sobre estas funciones (pytest) — PASE
Caso de uso:  · Área: Todo el sistema · Método: Ejecución automática con pytest · 44.8 s
Entorno: python -m pytest sobre los archivos indicados.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | pytest test_hu005_hu006.py | Todas pasan | 26 passed | PASE |
| 2 | pytest test_hu001.py | Todas pasan | 21 passed | PASE |
| 3 | pytest test_hu007.py | Todas pasan | 15 passed | PASE |
| 4 | pytest test_requisitos.py | Todas pasan | 27 passed | PASE |
| 5 | pytest test_taller_s14.py | Todas pasan | 42 passed | PASE |
