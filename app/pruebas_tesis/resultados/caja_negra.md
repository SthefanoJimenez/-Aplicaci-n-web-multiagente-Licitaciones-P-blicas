# Pruebas de caja negra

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

## CN-01 · Registro de un nuevo usuario — PASE
Caso de uso: UC-06 · Área: Cuenta y empresa · Método: Partición de equivalencia · 1.8 s
Entorno: Formulario de registro: correo, nombre de la empresa, contraseña y confirmación.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Correo vacío | No registra la cuenta y muestra un error en «email» (HTTP 400) | HTTP 400 · Escriba un correo válido, por ejemplo: empresa@ejemplo.com. Revise los puntos y la terminación del dominio. | PASE |
| 2 | Correo sin dominio válido: empresa@ejemplo | No registra la cuenta y muestra un error en «email» (HTTP 400) | HTTP 400 · Escriba un correo válido, por ejemplo: empresa@ejemplo.com. Revise los puntos y la terminación del dominio. | PASE |
| 3 | Contraseña «abcd» (sin mayúscula, número ni símbolo) | No registra la cuenta y muestra un error en «password» (HTTP 400) | HTTP 400 · Use de 4 a 128 caracteres, con mayúscula, minúscula, número y símbolo. | PASE |
| 4 | Contraseña «Abcd1234» (sin símbolo) | No registra la cuenta y muestra un error en «password» (HTTP 400) | HTTP 400 · Use de 4 a 128 caracteres, con mayúscula, minúscula, número y símbolo. | PASE |
| 5 | Confirmación distinta de la contraseña | No registra la cuenta y muestra un error en «password_confirm» (HTTP 400) | HTTP 400 · Las contraseñas no coinciden. | PASE |
| 6 | Nombre de empresa de 1 carácter | No registra la cuenta y muestra un error en «company_name» (HTTP 400) | HTTP 400 · Escriba el nombre de su empresa (de 2 a 200 caracteres). | PASE |
| 7 | Datos válidos (correo correcto y contraseña «Prueba#2026») | Crea la cuenta, inicia sesión y lleva a /perfil (HTTP 302) | HTTP 302 → /perfil | PASE |
| 8 | El mismo correo por segunda vez | No crea otra cuenta y avisa que el correo ya existe | HTTP 400 · Ya existe una cuenta con ese correo. | PASE |

## CN-02 · RUC en el perfil de la empresa — PASE
Caso de uso: UC-07 · Área: Cuenta y empresa · Método: Partición de equivalencia y valores límite (10, 11 y 12 dígitos) · 0.1 s
Entorno: Formulario «Mi empresa»: el RUC es obligatorio salvo para una empresa extranjera no domiciliada (Taller S14).

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | RUC vacío, sin marcar extranjera no domiciliada | No guarda y muestra un error en el RUC (HTTP 400) | HTTP 400 · Escriba el RUC: se necesita para postular, tanto si es persona natural como jurídica. Solo una empresa extranjera no domiciliada en el Perú puede dejarlo vacío. | PASE |
| 2 | RUC de 10 dígitos: 1234567890 | No guarda y muestra un error en el RUC (HTTP 400) | HTTP 400 · Escriba los 11 dígitos del RUC, sin espacios ni guiones. | PASE |
| 3 | RUC de 12 dígitos: 123456789012 | No guarda y muestra un error en el RUC (HTTP 400) | HTTP 400 · Escriba los 11 dígitos del RUC, sin espacios ni guiones. | PASE |
| 4 | RUC con guion: 20-12345678 | No guarda y muestra un error en el RUC (HTTP 400) | HTTP 400 · Escriba los 11 dígitos del RUC, sin espacios ni guiones. | PASE |
| 5 | RUC con una letra: 2012345678A | No guarda y muestra un error en el RUC (HTTP 400) | HTTP 400 · Escriba los 11 dígitos del RUC, sin espacios ni guiones. | PASE |
| 6 | RUC vacío y marcada «extranjera no domiciliada» | Guarda el perfil (HTTP 302) | HTTP 302 | PASE |
| 7 | RUC de 11 dígitos: 20123456789 | Guarda el perfil (HTTP 302) | HTTP 302 | PASE |

## CN-03 · Costo unitario y veredicto de rentabilidad — PASE
Caso de uso: UC-11 · Área: Mercado · Método: Partición de equivalencia y valores límite (P25 y P75) · 10.1 s
Entorno: Bien con evidencia suficiente: cemento portland tipo I (código 12771).

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Costo vacío | Rechaza el costo y pide un número válido (HTTP 400) | HTTP 400 | PASE |
| 2 | Texto «abc» | Rechaza el costo y pide un número válido (HTTP 400) | HTTP 400 | PASE |
| 3 | Cero | Rechaza el costo y pide un número válido (HTTP 400) | HTTP 400 | PASE |
| 4 | Negativo: -5 | Rechaza el costo y pide un número válido (HTTP 400) | HTTP 400 | PASE |
| 5 | P25 − 0.01 = 28.9900 | Veredicto «Participa» | HTTP 200 · veredicto «Participa» | PASE |
| 6 | Igual a P25 = 29.0000 | Veredicto «Participa con cautela» | HTTP 200 · veredicto «Participa con cautela» | PASE |
| 7 | Igual a P75 = 33.9000 | Veredicto «Participa con cautela» | HTTP 200 · veredicto «Participa con cautela» | PASE |
| 8 | P75 + 0.01 = 33.9100 | Veredicto «No rentable» | HTTP 200 · veredicto «No rentable» | PASE |
| 9 | Con coma decimal: «31,10» | Acepta la coma decimal y muestra un veredicto | HTTP 200 | PASE |
| 10 | Revisar la sesión después de enviar costos | El costo no queda guardado (privacidad) | no se encontró el costo | PASE |
- Nota: Rango del bien: P25 = 29.0000 · mediana = 31.1000 · P75 = 33.9000 (1669 adjudicaciones)
Evidencias: evidencias/CN-03_veredicto.html

## CN-04 · Subida de documentos de la empresa — PASE
Caso de uso: UC-08 · Área: Cuenta y empresa · Método: Partición de equivalencia y valor límite (5 MB) · 0.4 s
Entorno: Sección «Documentos de mi empresa»: solo PDF de hasta 5 MB y 200 páginas.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Archivo de texto con extensión .txt | Lo rechaza con un mensaje y no guarda nada | HTTP 400 · documentos: 0 → 0 | PASE |
| 2 | Archivo .pdf cuyo contenido no es PDF | Lo rechaza con un mensaje y no guarda nada | HTTP 400 · documentos: 0 → 0 | PASE |
| 3 | PDF protegido con contraseña | Lo rechaza con un mensaje y no guarda nada | HTTP 400 · documentos: 0 → 0 | PASE |
| 4 | PDF de más de 5 MB (5 MB + 1 KB) | Lo rechaza con un mensaje y no guarda nada | HTTP 400 · documentos: 0 → 0 | PASE |
| 5 | PDF válido de 1 página | Lo guarda y vuelve a la lista (HTTP 302, un documento más) | HTTP 302 · documentos: 0 → 1 | PASE |
Evidencias: evidencias/CN-04_documentos.html

## CN-05 · Descripción libre del bien a evaluar — PASE
Caso de uso: UC-11, UC-12 · Área: Mercado · Método: Partición de equivalencia (descripción directa, coloquial, ajena al catálogo, vacía, demasiado larga) · 8.7 s
Entorno: Pantalla «Evaluar mi producto»: el usuario describe el bien con sus palabras.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Directa: «cemento portland tipo I bolsa de 42.5 kg» | Muestra de 1 a 3 bienes del catálogo para elegir | HTTP 200 · pantalla «candidatos» · códigos ['12771'] | PASE |
| 2 | Coloquial: «fierro de media para construcción» | Muestra de 1 a 3 bienes del catálogo para elegir | HTTP 200 · pantalla «candidatos» · códigos ['130019'] | PASE |
| 3 | Con detalle comercial: «guantes de nitrilo descartables talla M caja x 100» | Muestra de 1 a 3 bienes del catálogo para elegir | HTTP 200 · pantalla «candidatos» · códigos ['388621'] | PASE |
| 4 | Ajena al catálogo de bienes: «animación de fiestas infantiles con payasos» | Indica que no hay evidencia y pide describirlo de otra forma | HTTP 200 · pantalla «sin_evidencia» | PASE |
| 5 | Vacía | No busca y pide corregir la descripción (HTTP 400) | HTTP 400 · pantalla «error» | PASE |
| 6 | De 301 caracteres | No busca y pide corregir la descripción (HTTP 400) | HTTP 400 · pantalla «error» | PASE |
Evidencias: evidencias/CN-05_candidatos.html

## CN-06 · Registro de un contrato de experiencia — PASE
Caso de uso: UC-18 · Área: Cuenta y empresa · Método: Partición de equivalencia · 0.1 s
Entorno: Sección «Mi experiencia»: denominación, entidad, objeto, monto, fecha y sustento.

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Denominación sin objeto: «Contrato» | No lo agrega y marca el error en «description» (HTTP 400) | HTTP 400 · Describa qué vendió o prestó, no solo el tipo de contrato. Por ejemplo: «Instalación de sistema de videovigilancia con 40 cámaras IP». | PASE |
| 2 | Monto con separador de miles: «1,200,000.00» | No lo agrega y marca el error en «amount» (HTTP 400) | HTTP 400 · Escriba el monto en soles, sin separadores de miles y con hasta dos decimales. | PASE |
| 3 | Fecha futura: 2099-01-01 | No lo agrega y marca el error en «contract_date» (HTTP 400) | HTTP 400 · La fecha del contrato no puede ser futura. | PASE |
| 4 | Sin objeto (bienes, servicios u obras) | No lo agrega y marca el error en «category» (HTTP 400) | HTTP 400 · Elija si fue de bienes, servicios u obras. | PASE |
| 5 | Sin tipo de sustento | No lo agrega y marca el error en «evidence_type» (HTTP 400) | HTTP 400 · Elija el documento que sustenta el contrato. | PASE |
| 6 | Contrato válido de bienes por S/ 185,000.50 | Lo agrega a la lista (HTTP 302) | HTTP 302 | PASE |
Evidencias: evidencias/CN-06_experiencia.html

## CN-07 · Preguntas al asistente de postulación — PASE
Caso de uso: UC-15 · Área: Elegibilidad y asistente · Método: Tabla de decisión (tipo de pregunta × RNP cargado o no) · 30.9 s
Entorno: Widget del asistente con una empresa de prueba cuyo rubro es el de una convocatoria vigente real (base de convocatorias en solo lectura).

| # | Entrada | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| 1 | Mensaje vacío | No consulta y responde «vacío» (HTTP 400) | HTTP 400 · empty | PASE |
| 2 | Saludo: «Hola» | Responde un saludo sin buscar convocatorias | HTTP 200 · greeting | PASE |
| 3 | «¿Qué documentos me faltan?» | Resume los documentos de la empresa, sin buscar convocatorias | HTTP 200 · documents | PASE |
| 4 | «¿A qué convocatorias puedo postular?» sin RNP cargado | Muestra convocatorias con su semáforo y advierte que falta el RNP, sin bloquear | HTTP 200 · answered · advertencia: sí | PASE |
| 5 | La misma pregunta con el RNP vigente cargado | Muestra convocatorias sin la advertencia del RNP | HTTP 200 · answered · advertencia: no | PASE |
- Nota: Perfil con el rubro 8110 de la convocatoria 1271726; perfil guardado: HTTP 302
Evidencias: evidencias/CN-07_asistente_sin_rnp.html
