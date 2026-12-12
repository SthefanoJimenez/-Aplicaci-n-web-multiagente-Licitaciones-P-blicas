# Pruebas end-to-end

Fecha: 2026-12-05 03:33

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

## E2E-01 · Evaluar la rentabilidad de un bien — PASE
Caso de uso: UC-11, UC-12, UC-13 · Área: Mercado · Método: Recorrido completo del usuario (escenarios por tipo de bien) · 17.7 s
Entorno: Aplicación local con el .env; cuenta de prueba temporal.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Escenario 1: «cemento portland tipo I bolsa de 42.5 kg» | Llega a una pantalla final sin error: veredicto, mercado sin veredicto o sin evidencia | pantalla final «veredicto» · código 12771 · 9.1 s · evaluar:200 describir:200 confirmar:302 mercado:200 costo:200 veredicto:200 | PASE |
| 2 | Escenario 2: «malla de alambre galvanizado para cerco» | Llega a una pantalla final sin error: veredicto, mercado sin veredicto o sin evidencia | pantalla final «veredicto» · código 1414 · 4.0 s · evaluar:200 describir:200 confirmar:302 mercado:200 costo:200 veredicto:200 | PASE |
| 3 | Escenario 3: «guantes de nitrilo descartables talla M» | Llega a una pantalla final sin error: veredicto, mercado sin veredicto o sin evidencia | pantalla final «veredicto» · código 388621 · 2.6 s · evaluar:200 describir:200 confirmar:302 mercado:200 costo:200 veredicto:200 | PASE |
Evidencias: evidencias/E2E-01_1_mercado.html, evidencias/E2E-01_1_final.html, evidencias/E2E-01_2_mercado.html, evidencias/E2E-01_2_final.html, evidencias/E2E-01_3_mercado.html, evidencias/E2E-01_3_final.html

## E2E-02 · Preparar la empresa y consultar a qué convocatorias postular — PASE
Caso de uso: UC-06, UC-07, UC-08, UC-18, UC-02, UC-03, UC-14, UC-15 · Área: Cuenta y empresa / Elegibilidad y asistente · Método: Recorrido completo del usuario (camino principal) · 38.2 s
Entorno: Aplicación local con el .env; cuenta temporal; convocatoria vigente real.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Registrarse | Cuenta creada y sesión iniciada (302 a /perfil) | HTTP 302 | PASE |
| 2 | Completar Mi empresa | Perfil guardado (302) | HTTP 302 | PASE |
| 3 | Subir la constancia del RNP | Documento guardado (302) | HTTP 302 | PASE |
| 4 | Registrar un contrato de experiencia | Contrato agregado (302) | HTTP 302 | PASE |
| 5 | Ver «Solo a las que puedo postular» | Lista con semáforo (200) | HTTP 200 · ¿incluye 1271726? sí | PASE |
| 6 | Abrir la ficha de la convocatoria | Ficha con etapa, requisitos y semáforo (200) | HTTP 200 | PASE |
| 7 | Preguntar al asistente «¿A qué convocatorias puedo postular?» | Respuesta con convocatorias y su semáforo | HTTP 200 · estado answered · 13.1 s | PASE |
- Nota: Convocatoria de referencia: 1271726 · CONTRATACION DEL SERVICIO DE CONSULTORIA DE OBRA PARA LA SUPERVISION DE LA EJECUCION DE LA
Evidencias: evidencias/E2E-02_perfil.html, evidencias/E2E-02_documentos.html, evidencias/E2E-02_experiencia.html, evidencias/E2E-02_convocatorias.html, evidencias/E2E-02_ficha.html, evidencias/E2E-02_asistente.html

## E2E-03 · Visitante: panorama, convocatorias, ficha y bases — PASE
Caso de uso: UC-01, UC-02, UC-03, UC-04 · Área: Convocatorias / Mercado · Método: Recorrido completo sin iniciar sesión · 20.3 s
Entorno: Aplicación local con el .env.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Abrir / | HTTP 200 | HTTP 200 · 0.1 s | PASE |
| 2 | Abrir /panorama | HTTP 200 | HTTP 200 · 0.1 s | PASE |
| 3 | Abrir /convocatorias | HTTP 200 | HTTP 200 · 15.0 s | PASE |
| 4 | Abrir la ficha de 1271726 | HTTP 200 con etapa y requisitos | HTTP 200 | PASE |
| 5 | Descargar las bases | Archivo con su extensión real (200) o aviso claro si el SEACE no responde | HTTP 200 · attachment; filename="bases_1271726.pdf" | PASE |
Evidencias: evidencias/E2E-03_inicio.html, evidencias/E2E-03_panorama.html, evidencias/E2E-03_convocatorias.html, evidencias/E2E-03_ficha.html
