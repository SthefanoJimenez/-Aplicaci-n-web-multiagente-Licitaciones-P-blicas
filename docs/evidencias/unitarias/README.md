# Pruebas unitarias de LicitaFácil · G16

La entrega por módulos está en [Díaz Arturo › Pruebas unitarias](../Diaz_Arturo/unitarias/README.md). Este directorio conserva la ejecución inicial publicada.

## Ejecución y resultados

El 12 de diciembre de 2026 se ejecutaron **142 casos y 35 subpruebas**, todos aprobados, sin fallos ni omisiones. Una segunda ejecución obtuvo los mismos casos, estados y totales. Las duraciones fueron 3,67 s y 3,25 s. El reporte JUnit cuenta los casos y subpruebas en el total de 177.

- [Salida de la primera ejecución](salida.txt).
- [Reporte JUnit](resultado.xml).
- [Selección exacta de casos que se ejecutaron](seleccion.txt).

Se usó Python 3.12.16 y pytest 9.1.1 en Linux, sobre `ce0a7c2` con los dos módulos de prueba de esta entrega. La selección llama a métodos de negocio con objetos de prueba, datos versionados o respuestas simuladas. El ejecutor aísla la configuración de producción, y los casos de detección de archivos y de análisis consultan únicamente datos locales. La validación del flujo web, la persistencia de registros, la ejecución programada y la capacidad de Railway corresponden a sus respectivas pruebas de integración, end-to-end o carga.

## Reproducción

Desde la raíz del repositorio, con un entorno virtual de Python 3.12 activo:

```powershell
python -m pip install -r app/requirements-dev.txt
$env:PYTHON_DOTENV_DISABLED = '1'
python scripts/probar_cambios_local.py '@docs/evidencias/unitarias/seleccion.txt' -vv --color=no --junitxml=resultado-unitarias.xml
```

En Linux o macOS, use `export PYTHON_DOTENV_DISABLED=1` para fijar esa variable. La salida esperada es `142 passed, 35 subtests passed`. El archivo de salida nuevo queda en la raíz del repositorio. Los tiempos y la fecha del reporte varían entre ejecuciones.

## Escenarios, métodos, datos y resultado esperado

Los códigos UC se refieren a los casos de uso del diagrama funcional del equipo. Los archivos de prueba contienen los insumos concretos y las aserciones de cada caso. El reporte JUnit identifica el resultado por nombre de prueba.

| Escenario | Código de prueba y métodos | Datos y resultado esperado |
| --- | --- | --- |
| UC-01 · Panorama del mercado | [test_panorama.py](../../../app/tests/test_panorama.py) · `analytics.clean_filters`, `analytics.overview` | Años y lugares fuera del catálogo se ignoran. Con La Libertad se acota el total y las agrupaciones conservan los conteos del conjunto filtrado. |
| UC-02 · Vigencia y búsqueda de convocatorias | [test_en007.py](../../../app/tests/test_en007.py), [test_entrevista_ajustes.py](../../../app/tests/test_entrevista_ajustes.py) y [test_taller_s14.py](../../../app/tests/test_taller_s14.py) · `ocds_source.is_open`, `ocds_source.is_postulable`, `experience.matches_query` | Un proceso con ítem convocado sigue vigente aunque otro ítem esté adjudicado. Se comprueban modalidades y coincidencias en títulos o descripciones. |
| UC-03 · Etapa y cronograma | [test_hu018_etapa_cronograma.py](../../../app/tests/test_hu018_etapa_cronograma.py) y [test_dates_lima.py](../../../app/tests/test_dates_lima.py) · `schedule.stage_of`, `schedule.stage_steps`, `schedule.dates_in`, `bases_reader.read_schedule`, `format_date` | Bases y actas sintéticas determinan la etapa. Las bases que remiten al SEACE devuelven la página y una lista vacía de eventos. Los instantes se presentan en hora de Lima. |
| UC-04 · Formato de las bases para descarga | [test_hu007.py](../../../app/tests/test_hu007.py) · `bases_download.detect_kind` | Se identifican las firmas de PDF, DOCX, ZIP y RAR. La respuesta HTML y el cuerpo vacío carecen de formato de archivo reconocido. |
| UC-05 · Catálogo para solicitar un rubro | [test_hu012.py](../../../app/tests/test_hu012.py) · `rubros.catalog_from_rows` | Para la familia 5310, un artículo cuya descripción replica el título genérico aporta al conteo, y el catálogo deja el nombre sugerido vacío. El registro de la solicitud tiene su propia prueba de integración en el mismo archivo. |
| UC-06 · Política de contraseña | [test_validaciones_empresa_unitarias.py](../../../app/tests/test_validaciones_empresa_unitarias.py) · `auth.password_errors` | Una contraseña válida de cuatro caracteres pasa la política configurada. La falta de símbolo y una confirmación distinta producen errores en el campo que corresponde. |
| UC-07 · Perfil y consulta de RUC | [test_profile_fields.py](../../../app/tests/test_profile_fields.py) y [test_miapi_ruc_unitario.py](../../../app/tests/test_miapi_ruc_unitario.py) · `profile_fields.experience_error`, `profile_fields.rubros_error`, `ruc_lookup.lookup` | Se validan experiencia entera de 0 a 200 años y rubros mixtos. Con el proveedor simulado, se comprueba la petición, la lectura de razón social y el manejo de RUC inválido, cuota agotada o respuesta incoherente. |
| UC-08 · Fechas de los documentos | [test_validaciones_empresa_unitarias.py](../../../app/tests/test_validaciones_empresa_unitarias.py) · `company_documents.validate_metadata`, `company_documents.document_status` | Se rechaza un vencimiento anterior al inicio. La fecha de vencimiento todavía se cuenta como vigente. |
| UC-09 · Sustento de personal clave | [test_personal_fichas.py](../../../app/tests/test_personal_fichas.py) · `eligibility.evaluate`, `staff.missing_support` | Se distinguen un cargo sin sustento, uno con CV y constancia vigente, una profesión distinta y una constancia vencida. |
| UC-10 · Evaluación de consorcio | [test_hu012_consorcio.py](../../../app/tests/test_hu012_consorcio.py) · `consortia.evaluate`, `consortia.combine`, `consortia.parse_pen`, `consortia.parse_required` | Aportes de S/ 30 000, S/ 30 000 y S/ 50 000 alcanzan juntos un requisito de S/ 100 000. Se verifican formatos de importes y las reglas de suma de capacidades. |
| UC-11 · Rentabilidad de un bien | [test_hu005_hu006.py](../../../app/tests/test_hu005_hu006.py) · `evaluator.parse_cost`, `evaluator.evaluate`, `writer.explain` | Se aceptan costos válidos y se rechazan entradas inválidas. El costo por debajo de P25, entre P25 y P75 o por encima de P75 produce el veredicto previsto y su explicación. |
| UC-12 · Identificación CUBSO | [test_hu001.py](../../../app/tests/test_hu001.py) · `classifier.validate`, `classifier.classify`, `orchestrator.identify_good` | El catálogo descarta códigos inexistentes y repetidos y devuelve hasta tres candidatos. Las descripciones vacías o extensas se rechazan. El clasificador usa respuestas simuladas. |
| UC-13 · Precios históricos y competencia | [test_hu002.py](../../../app/tests/test_hu002.py) y [test_hu003.py](../../../app/tests/test_hu003.py) · `market_analyst.analyze` | El intervalo usa percentiles con interpolación lineal y descarta otra unidad. Con 1, 1, 3 y 4 postores y un dato ausente, la mediana es 2 y el porcentaje de postor único es 50 %. |
| UC-14 · Elegibilidad | [test_requisitos_analizados.py](../../../app/tests/test_requisitos_analizados.py) y [test_hu010_personal.py](../../../app/tests/test_hu010_personal.py) · `eligibility.evaluate`, `eligibility.use_facts` | El motor compara experiencia, RNP y habilitaciones. Una mención al Reglamento Técnico, como en el caso 1265895, no genera un requisito de personal por sí sola. |
| UC-15 · Asistente | [test_assistant_presentation.py](../../../app/tests/test_assistant_presentation.py) y [test_experience_query_codes.py](../../../app/tests/test_experience_query_codes.py) · `assistant.ask_assistant`, `assistant._query_experience`, `render_assistant_text` | Una consulta general devuelve orientación sin consultar convocatorias. El código del proceso no se toma como monto declarado y el texto se muestra con el formato permitido. |
| UC-16 · Preparación de datos de ingesta | [test_en007.py](../../../app/tests/test_en007.py) · `ocds_source.read_ocds_file`, `ocds_source.compiled_releases`, `ocds_source.normalize_release`, `ocds_source.bases_document` | Se leen archivos sintéticos y se conserva la versión más reciente de un proceso. Se comprueba la prioridad de bases integradas sobre administrativas. |
| UC-17 · Análisis de requisitos de las bases | [test_requisitos_analizados.py](../../../app/tests/test_requisitos_analizados.py) · `bases_facts.analyze`, `bases_facts.numbers_in`, `bases_facts.marked_section`, `bases_facts.build_prompt` | Se conservan montos y referencias que están sustentados por el texto. Se descartan cifras, páginas y tipos que no se pueden respaldar. |
| UC-18 · Experiencia relacionada con la convocatoria | [test_taller_s14.py](../../../app/tests/test_taller_s14.py) · `experience.search_terms`, `experience.best_match`, `experience.for_tender` | Se reconocen convocatorias semejantes al perfil y solo se acumulan importes de contratos similares del mismo objeto. |

Los casos de descarga completa desde el SEACE, registro de solicitudes de rubro, inicio de sesión, carga de PDF, guardado del perfil y ejecución programada necesitan pruebas complementarias de sus flujos. El resultado de esta selección respalda los métodos indicados.
