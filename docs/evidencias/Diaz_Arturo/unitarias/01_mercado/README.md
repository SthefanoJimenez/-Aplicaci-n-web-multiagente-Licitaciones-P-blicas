# Pruebas unitarias de Mercado

[Ver las capturas y los resultados por ficha](galeria.md).

**Responsable.** Arturo Díaz Pretell, grupo 16, Taller Integrador I.

## Descripción del caso de prueba

**Escenario.** Panorama del mercado, selección de CUBSO, estadísticas de compras históricas y veredicto de rentabilidad.

**Casos de uso.** UC-01, UC-11, UC-12 y UC-13.

**Datos de entrada y entorno.** Usa el catálogo y registros versionados, conjuntos reducidos de adjudicaciones y respuestas fijas del clasificador. Python 3.12.16 y pytest 9.1.1. El ejecutor prepara SQLite temporal.

## Procedimiento de reproducción

1. Siga la [preparación del entorno](../README.md#preparación-y-ejecución) y permanezca en la raíz del proyecto.
2. Ejecute el comando del módulo.

```powershell
python scripts/probar_cambios_local.py '@docs/evidencias/Diaz_Arturo/unitarias/01_mercado/seleccion.txt' -vv --color=no
```

3. Compruebe los estados y el resumen de la consola. Para una prueba individual, use el selector de su ficha en lugar del archivo de selección. Las variantes se detallan en la matriz de resultados.

## Resultados entregados

El 13 de diciembre de 2026 pasaron 52 casos, con 0 subpruebas y sin fallos ni omisiones. La ejecución independiente duró 43.20 s.

[Selección](seleccion.txt) · [Matriz de resultados](casos.csv) · [Salida de pytest](salida.txt) · [JUnit](resultado.xml).

## Evidencias visuales de la aplicación

Capturas aportadas por Arturo Díaz. Ilustran la operación o la fuente que motivó la prueba. El registro de pytest documenta la ejecución automatizada.

### Candidatos CUBSO sugeridos desde el perfil

**Fecha de la evidencia.** 4 de diciembre de 2026.

Abrir «Evaluar mi producto» con el perfil de prueba guardado. Leer los códigos de los bienes sugeridos y sus conteos de compras. Se muestran barras de construcción CUBSO 130018, 130024 y 130020. La captura se tomó antes de elegir el bien.

![Candidatos CUBSO sugeridos desde el perfil](capturas/seleccion-cubso.webp)

## Fichas por función de prueba

| Caso | Código | Casos aprobados |
| --- | --- | ---: |
| UT-001 | [test_company_product.py#L163](../../../../../app/tests/test_company_product.py#L163-L169) | 1 |
| UT-002 | [test_hu001.py#L44](../../../../../app/tests/test_hu001.py#L44-L47) | 1 |
| UT-003 | [test_hu001.py#L57](../../../../../app/tests/test_hu001.py#L57-L59) | 1 |
| UT-004 | [test_hu001.py#L50](../../../../../app/tests/test_hu001.py#L50-L54) | 1 |
| UT-005 | [test_hu001.py#L62](../../../../../app/tests/test_hu001.py#L62-L65) | 1 |
| UT-006 | [test_hu001.py#L70](../../../../../app/tests/test_hu001.py#L70-L72) | 3 |
| UT-007 | [test_hu001.py#L75](../../../../../app/tests/test_hu001.py#L75-L77) | 1 |
| UT-008 | [test_hu001.py#L36](../../../../../app/tests/test_hu001.py#L36-L41) | 1 |
| UT-009 | [test_hu001.py#L30](../../../../../app/tests/test_hu001.py#L30-L33) | 1 |
| UT-010 | [test_hu001.py#L80](../../../../../app/tests/test_hu001.py#L80-L83) | 1 |
| UT-011 | [test_hu002.py#L27](../../../../../app/tests/test_hu002.py#L27-L32) | 1 |
| UT-012 | [test_hu002.py#L131](../../../../../app/tests/test_hu002.py#L131-L136) | 1 |
| UT-013 | [test_hu002.py#L43](../../../../../app/tests/test_hu002.py#L43-L51) | 1 |
| UT-014 | [test_hu002.py#L54](../../../../../app/tests/test_hu002.py#L54-L58) | 1 |
| UT-015 | [test_hu002.py#L61](../../../../../app/tests/test_hu002.py#L61-L65) | 1 |
| UT-016 | [test_hu002.py#L35](../../../../../app/tests/test_hu002.py#L35-L40) | 1 |
| UT-017 | [test_hu002.py#L68](../../../../../app/tests/test_hu002.py#L68-L69) | 1 |
| UT-018 | [test_hu003.py#L50](../../../../../app/tests/test_hu003.py#L50-L52) | 1 |
| UT-019 | [test_hu003.py#L71](../../../../../app/tests/test_hu003.py#L71-L74) | 1 |
| UT-020 | [test_hu003.py#L55](../../../../../app/tests/test_hu003.py#L55-L68) | 1 |
| UT-021 | [test_hu003.py#L36](../../../../../app/tests/test_hu003.py#L36-L40) | 1 |
| UT-022 | [test_hu003.py#L77](../../../../../app/tests/test_hu003.py#L77-L80) | 1 |
| UT-023 | [test_hu003.py#L118](../../../../../app/tests/test_hu003.py#L118-L122) | 1 |
| UT-024 | [test_hu003.py#L43](../../../../../app/tests/test_hu003.py#L43-L47) | 1 |
| UT-025 | [test_hu005_hu006.py#L76](../../../../../app/tests/test_hu005_hu006.py#L76-L86) | 1 |
| UT-026 | [test_hu005_hu006.py#L39](../../../../../app/tests/test_hu005_hu006.py#L39-L40) | 6 |
| UT-027 | [test_hu005_hu006.py#L44](../../../../../app/tests/test_hu005_hu006.py#L44-L46) | 7 |
| UT-028 | [test_hu005_hu006.py#L50](../../../../../app/tests/test_hu005_hu006.py#L50-L55) | 1 |
| UT-029 | [test_hu005_hu006.py#L58](../../../../../app/tests/test_hu005_hu006.py#L58-L66) | 1 |
| UT-030 | [test_panorama.py#L49](../../../../../app/tests/test_panorama.py#L49-L53) | 1 |
| UT-031 | [test_panorama.py#L25](../../../../../app/tests/test_panorama.py#L25-L29) | 1 |
| UT-032 | [test_panorama.py#L56](../../../../../app/tests/test_panorama.py#L56-L62) | 1 |
| UT-033 | [test_panorama.py#L186](../../../../../app/tests/test_panorama.py#L186-L191) | 1 |
| UT-034 | [test_panorama.py#L32](../../../../../app/tests/test_panorama.py#L32-L36) | 1 |
| UT-035 | [test_panorama.py#L39](../../../../../app/tests/test_panorama.py#L39-L46) | 1 |
| UT-036 | [test_rn002.py#L49](../../../../../app/tests/test_rn002.py#L49-L60) | 1 |
| UT-037 | [test_rn002.py#L35](../../../../../app/tests/test_rn002.py#L35-L40) | 1 |
| UT-038 | [test_rn002.py#L43](../../../../../app/tests/test_rn002.py#L43-L46) | 1 |
| UT-039 | [test_servicios_unitarios.py#L88](../pruebas/test_servicios_unitarios.py#L88-L97) | 1 |

### UT-001 Local profile search rejects empty generic and no overlap

**Código.** [test_company_product.py#L163](../../../../../app/tests/test_company_product.py#L163-L169)
**Selector.** `app/tests/test_company_product.py::test_local_profile_search_rejects_empty_generic_and_no_overlap`

1. **Preparación.** Defina perfiles vacío, genérico, sin coincidencias y de venta de cemento.
2. **Ejecución.** Busque candidatos locales en el catálogo con la actividad y el rubro de cada perfil.
3. **Comprobación.** Los tres primeros quedan vacíos. Cemento devuelve hasta tres códigos válidos y al menos un nombre de cemento.

**Resultado.** 1 caso aprobado.

### UT-002 All candidates exist in catalog

**Código.** [test_hu001.py#L44](../../../../../app/tests/test_hu001.py#L44-L47)
**Selector.** `app/tests/test_hu001.py::test_all_candidates_exist_in_catalog`

1. **Preparación.** Simule una lista del modelo con códigos existentes e inexistentes.
2. **Ejecución.** Clasifique una descripción y recorra los candidatos devueltos.
3. **Comprobación.** Cada código devuelto pertenece al catálogo.

**Resultado.** 1 caso aprobado.

### UT-003 If choosing fails the error is raised

**Código.** [test_hu001.py#L57](../../../../../app/tests/test_hu001.py#L57-L59)
**Selector.** `app/tests/test_hu001.py::test_if_choosing_fails_the_error_is_raised`

1. **Preparación.** Simule un modelo que falla al elegir el producto.
2. **Ejecución.** Clasifique la descripción «cemento».
3. **Comprobación.** La clasificación propaga ModelError.

**Resultado.** 1 caso aprobado.

### UT-004 If rephrasing fails continues with original description

**Código.** [test_hu001.py#L50](../../../../../app/tests/test_hu001.py#L50-L54)
**Selector.** `app/tests/test_hu001.py::test_if_rephrasing_fails_continues_with_original_description`

1. **Preparación.** Simule un fallo al reformular y un código de cemento válido al elegir.
2. **Ejecución.** Clasifique la descripción original de cemento Portland tipo I.
3. **Comprobación.** Se conserva el código de cemento y el campo de descripción reformulada queda vacío.

**Resultado.** 1 caso aprobado.

### UT-005 Preselection recovers colloquial descriptions thanks to rephrasing

**Código.** [test_hu001.py#L62](../../../../../app/tests/test_hu001.py#L62-L65)
**Selector.** `app/tests/test_hu001.py::test_preselection_recovers_colloquial_descriptions_thanks_to_rephrasing`

1. **Preparación.** Prepare «fierro corrugado de media pulgada» y su equivalente técnico.
2. **Ejecución.** Compare la preselección con y sin la reformulación.
3. **Comprobación.** La barra de media pulgada aparece al aportar la reformulación técnica.

**Resultado.** 1 caso aprobado.

### UT-006 Rejects empty descriptions

**Código.** [test_hu001.py#L70](../../../../../app/tests/test_hu001.py#L70-L72)
**Selector.** `app/tests/test_hu001.py::test_rejects_empty_descriptions`

1. **Preparación.** Use una cadena vacía, espacios y un valor ausente como descripciones.
2. **Ejecución.** Ejecute la identificación del bien con cada variante.
3. **Comprobación.** Las tres variantes provocan InvalidDescription.

**Resultado.** 3 casos aprobados.

### UT-007 Rejects too long descriptions

**Código.** [test_hu001.py#L75](../../../../../app/tests/test_hu001.py#L75-L77)
**Selector.** `app/tests/test_hu001.py::test_rejects_too_long_descriptions`

1. **Preparación.** Genere una descripción de 301 caracteres.
2. **Ejecución.** Pásela al identificador del bien.
3. **Comprobación.** Se produce InvalidDescription por exceder el límite.

**Resultado.** 1 caso aprobado.

### UT-008 Returns up to three candidates in order with code name and unit

**Código.** [test_hu001.py#L36](../../../../../app/tests/test_hu001.py#L36-L41)
**Selector.** `app/tests/test_hu001.py::test_returns_up_to_three_candidates_in_order_with_code_name_and_unit`

1. **Preparación.** Simule cinco códigos, uno inexistente, en un orden fijo.
2. **Ejecución.** Clasifique «cemento en bolsa» con esa respuesta simulada.
3. **Comprobación.** Se devuelven hasta tres candidatos válidos en orden, con código, nombre y unidad. El inexistente queda descartado.

**Resultado.** 1 caso aprobado.

### UT-009 Validates and discards nonexistent and repeated codes

**Código.** [test_hu001.py#L30](../../../../../app/tests/test_hu001.py#L30-L33)
**Selector.** `app/tests/test_hu001.py::test_validates_and_discards_nonexistent_and_repeated_codes`

1. **Preparación.** Mezcle dos códigos válidos con un duplicado, uno inexistente y texto libre.
2. **Ejecución.** Valide la lista contra el catálogo.
3. **Comprobación.** Quedan los dos válidos en orden, una sola vez. Se descartan el inexistente y el texto.

**Resultado.** 1 caso aprobado.

### UT-010 Without valid candidates returns no evidence

**Código.** [test_hu001.py#L80](../../../../../app/tests/test_hu001.py#L80-L83)
**Selector.** `app/tests/test_hu001.py::test_without_valid_candidates_returns_no_evidence`

1. **Preparación.** Sustituya el clasificador por una respuesta sin candidatos.
2. **Ejecución.** Identifique el bien con una descripción de limpieza.
3. **Comprobación.** El orquestador devuelve el estado NO_EVIDENCE.

**Resultado.** 1 caso aprobado.

### UT-011 Computes p25 median and p75 with linear interpolation

**Código.** [test_hu002.py#L27](../../../../../app/tests/test_hu002.py#L27-L32)
**Selector.** `app/tests/test_hu002.py::test_computes_p25_median_and_p75_with_linear_interpolation`

1. **Preparación.** Obtenga los precios del cemento tipo I y calcule sus percentiles por interpolación lineal.
2. **Ejecución.** Analice el bien y recupere P25, mediana y P75.
3. **Comprobación.** Los tres valores coinciden con el cálculo independiente y permanecen ordenados.

**Resultado.** 1 caso aprobado.

### UT-012 Currency and unit formats

**Código.** [test_hu002.py#L131](../../../../../app/tests/test_hu002.py#L131-L136)
**Selector.** `app/tests/test_hu002.py::test_currency_and_unit_formats`

1. **Preparación.** Prepare dos montos y unidades de galón, metro cúbico y kilogramo.
2. **Ejecución.** Formatee los montos en soles y convierta las etiquetas de unidad.
3. **Comprobación.** Se respetan separadores y decimales. Las unidades se muestran como galón, m³ y kilogramo.

**Resultado.** 1 caso aprobado.

### UT-013 Filters by code and unit

**Código.** [test_hu002.py#L43](../../../../../app/tests/test_hu002.py#L43-L51)
**Selector.** `app/tests/test_hu002.py::test_filters_by_code_and_unit`

1. **Preparación.** Calcule primero el mercado del cemento. Añada una adjudicación del mismo código con unidad kilogramo y precio atípico.
2. **Ejecución.** Repita el análisis con los datos modificados temporalmente.
3. **Comprobación.** El conteo de adjudicaciones y el P75 se mantienen.

**Resultado.** 1 caso aprobado.

### UT-014 Good below minimum has insufficient evidence

**Código.** [test_hu002.py#L54](../../../../../app/tests/test_hu002.py#L54-L58)
**Selector.** `app/tests/test_hu002.py::test_good_below_minimum_has_insufficient_evidence`

1. **Preparación.** Seleccione una malla con historial por debajo del mínimo para emitir un veredicto.
2. **Ejecución.** Analice su mercado.
3. **Comprobación.** Se devuelve evidencia insuficiente y una mediana disponible.

**Resultado.** 1 caso aprobado.

### UT-015 Good without awards has no range

**Código.** [test_hu002.py#L61](../../../../../app/tests/test_hu002.py#L61-L65)
**Selector.** `app/tests/test_hu002.py::test_good_without_awards_has_no_range`

1. **Preparación.** Seleccione un código sin adjudicaciones.
2. **Ejecución.** Analice su mercado.
3. **Comprobación.** El conteo es cero, los tres percentiles quedan ausentes y se devuelve el estado sin evidencia.

**Resultado.** 1 caso aprobado.

### UT-016 Reports unit number of awards and period

**Código.** [test_hu002.py#L35](../../../../../app/tests/test_hu002.py#L35-L40)
**Selector.** `app/tests/test_hu002.py::test_reports_unit_number_of_awards_and_period`

1. **Preparación.** Cargue las adjudicaciones históricas del diésel.
2. **Ejecución.** Analice su mercado y compare con las filas fuente.
3. **Comprobación.** La unidad es galón y coinciden el conteo y los años mínimo y máximo.

**Resultado.** 1 caso aprobado.

### UT-017 Same result on repeated calls

**Código.** [test_hu002.py#L68](../../../../../app/tests/test_hu002.py#L68-L69)
**Selector.** `app/tests/test_hu002.py::test_same_result_on_repeated_calls`

1. **Preparación.** Mantenga fijos el código de cemento tipo I y los datos del mercado.
2. **Ejecución.** Repita dos veces el mismo análisis.
3. **Comprobación.** Los dos resultados son idénticos.

**Resultado.** 1 caso aprobado.

### UT-018 Awards from la libertad entities

**Código.** [test_hu003.py#L50](../../../../../app/tests/test_hu003.py#L50-L52)
**Selector.** `app/tests/test_hu003.py::test_awards_from_la_libertad_entities`

1. **Preparación.** Filtre en los datos históricos las filas de cemento adjudicadas en La Libertad.
2. **Ejecución.** Analice el código y compare el conteo departamental.
3. **Comprobación.** El total informado coincide con el conteo directo de la fuente.

**Resultado.** 1 caso aprobado.

### UT-019 Good without bidder data

**Código.** [test_hu003.py#L71](../../../../../app/tests/test_hu003.py#L71-L74)
**Selector.** `app/tests/test_hu003.py::test_good_without_bidder_data`

1. **Preparación.** Seleccione un bien con adjudicaciones y sin dato de postores.
2. **Ejecución.** Calcule los indicadores de mercado.
3. **Comprobación.** Hay adjudicaciones y cero registros con postores. La mediana y el porcentaje de postor único quedan ausentes.

**Resultado.** 1 caso aprobado.

### UT-020 Hand built case gives expected indicators

**Código.** [test_hu003.py#L55](../../../../../app/tests/test_hu003.py#L55-L68)
**Selector.** `app/tests/test_hu003.py::test_hand_built_case_gives_expected_indicators`

1. **Preparación.** Cree cinco adjudicaciones con 1, 1, 3, 4 y un dato ausente de postores. Tres son de La Libertad.
2. **Ejecución.** Sustituya el historial por esas filas y analice el cemento.
3. **Comprobación.** Se cuentan cuatro datos, mediana de 2 postores, 50 % de postor único y 3 adjudicaciones en La Libertad.

**Resultado.** 1 caso aprobado.

### UT-021 Median bidders per process excluding missing data

**Código.** [test_hu003.py#L36](../../../../../app/tests/test_hu003.py#L36-L40)
**Selector.** `app/tests/test_hu003.py::test_median_bidders_per_process_excluding_missing_data`

1. **Preparación.** Tome el historial de cemento y retire los valores ausentes de postores.
2. **Ejecución.** Calcule el análisis del bien y la mediana de la lista limpia en forma independiente.
3. **Comprobación.** Coinciden el conteo de registros con postores y su mediana.

**Resultado.** 1 caso aprobado.

### UT-022 Nonexistent good has no competition

**Código.** [test_hu003.py#L77](../../../../../app/tests/test_hu003.py#L77-L80)
**Selector.** `app/tests/test_hu003.py::test_nonexistent_good_has_no_competition`

1. **Preparación.** Use un código sin historial.
2. **Ejecución.** Consulte sus indicadores de competencia.
3. **Comprobación.** Los conteos son cero y los indicadores de postores quedan ausentes.

**Resultado.** 1 caso aprobado.

### UT-023 Number and percent formats

**Código.** [test_hu003.py#L118](../../../../../app/tests/test_hu003.py#L118-L122)
**Selector.** `app/tests/test_hu003.py::test_number_and_percent_formats`

1. **Preparación.** Prepare un entero, un decimal y dos porcentajes con decimales.
2. **Ejecución.** Ejecute las funciones de formato de números y porcentajes.
3. **Comprobación.** El entero se muestra sin decimal. Los porcentajes se redondean a un decimal.

**Resultado.** 1 caso aprobado.

### UT-024 Percentage of single bidder processes

**Código.** [test_hu003.py#L43](../../../../../app/tests/test_hu003.py#L43-L47)
**Selector.** `app/tests/test_hu003.py::test_percentage_of_single_bidder_processes`

1. **Preparación.** Cuente los registros de cemento con exactamente un postor entre las filas con dato.
2. **Ejecución.** Ejecute el análisis y compare el conteo y la proporción.
3. **Comprobación.** El número y el porcentaje de postor único se ajustan al cálculo independiente.

**Resultado.** 1 caso aprobado.

### UT-025 Explanation mentions verdict cases and confidence

**Código.** [test_hu005_hu006.py#L76](../../../../../app/tests/test_hu005_hu006.py#L76-L86)
**Selector.** `app/tests/test_hu005_hu006.py::test_explanation_mentions_verdict_cases_and_confidence`

1. **Preparación.** Prepare el historial de cemento y costos por debajo, dentro y por encima del rango.
2. **Ejecución.** Evalúe cada costo y genere una explicación del resultado.
3. **Comprobación.** La explicación incorpora el número de compras, la confianza y los lugares sugeridos. La Libertad aparece si corresponde.

**Resultado.** 1 caso aprobado.

### UT-026 Parse cost accepts common formats

**Código.** [test_hu005_hu006.py#L39](../../../../../app/tests/test_hu005_hu006.py#L39-L40)
**Selector.** `app/tests/test_hu005_hu006.py::test_parse_cost_accepts_common_formats`

1. **Preparación.** Prepare seis costos escritos con distintos separadores, moneda o espacios.
2. **Ejecución.** Convierta cada cadena con el analizador de costos.
3. **Comprobación.** Los seis valores numéricos coinciden con los montos esperados.

**Resultado.** 6 casos aprobados.

### UT-027 Parse cost rejects invalid values

**Código.** [test_hu005_hu006.py#L44](../../../../../app/tests/test_hu005_hu006.py#L44-L46)
**Selector.** `app/tests/test_hu005_hu006.py::test_parse_cost_rejects_invalid_values`

1. **Preparación.** Prepare costos vacíos, texto, cero, negativo y formatos numéricos inválidos.
2. **Ejecución.** Intente convertir cada una de las siete variantes.
3. **Comprobación.** Cada entrada provoca InvalidCost.

**Resultado.** 7 casos aprobados.

### UT-028 Verdict follows sp002 table

**Código.** [test_hu005_hu006.py#L50](../../../../../app/tests/test_hu005_hu006.py#L50-L55)
**Selector.** `app/tests/test_hu005_hu006.py::test_verdict_follows_sp002_table`

1. **Preparación.** Calcule P25 y P75 del cemento. Prepare un costo justo debajo de P25, ambos límites y uno justo por encima de P75.
2. **Ejecución.** Evalúe los cuatro costos contra el mercado.
3. **Comprobación.** Debajo se indica participar, en ambos límites se indica precaución y por encima se indica que no resulta rentable.

**Resultado.** 1 caso aprobado.

### UT-029 Verdict includes confidence and marker

**Código.** [test_hu005_hu006.py#L58](../../../../../app/tests/test_hu005_hu006.py#L58-L66)
**Selector.** `app/tests/test_hu005_hu006.py::test_verdict_includes_confidence_and_marker`

1. **Preparación.** Prepare un resultado de mercado y costos en la mediana y en ambos extremos.
2. **Ejecución.** Evalúe cada costo y revise la confianza y la posición del marcador.
3. **Comprobación.** La confianza corresponde a la muestra. El marcador es central en la mediana, inferior por costo bajo y superior por costo alto.

**Resultado.** 1 caso aprobado.

### UT-030 Clean filters ignores unknown values

**Código.** [test_panorama.py#L49](../../../../../app/tests/test_panorama.py#L49-L53)
**Selector.** `app/tests/test_panorama.py::test_clean_filters_ignores_unknown_values`

1. **Preparación.** Prepare filtros desconocidos y otros válidos con el término diésel y espacios sobrantes.
2. **Ejecución.** Limpie ambos juegos de filtros.
3. **Comprobación.** Los desconocidos quedan vacíos. Los válidos conservan sus valores y el término se normaliza.

**Resultado.** 1 caso aprobado.

### UT-031 Detail has same rows as analysis table

**Código.** [test_panorama.py#L25](../../../../../app/tests/test_panorama.py#L25-L29)
**Selector.** `app/tests/test_panorama.py::test_detail_has_same_rows_as_analysis_table`

1. **Preparación.** Cargue la tabla completa de adjudicaciones y el subconjunto del catálogo.
2. **Ejecución.** Compare los conteos del flujo de limpieza y filtre los códigos válidos.
3. **Comprobación.** El último conteo coincide con el detalle y el subconjunto coincide con la tabla de catálogo.

**Resultado.** 1 caso aprobado.

### UT-032 Good detail is consistent

**Código.** [test_panorama.py#L56](../../../../../app/tests/test_panorama.py#L56-L62)
**Selector.** `app/tests/test_panorama.py::test_good_detail_is_consistent`

1. **Preparación.** Seleccione el cemento y su unidad registrada.
2. **Ejecución.** Abra el cálculo del detalle del bien y sume sus agrupaciones.
3. **Comprobación.** Los totales por lugar y tamaño coinciden con el total. Las últimas compras son hasta 12 y están en orden descendente.

**Resultado.** 1 caso aprobado.

### UT-033 Large purchase markets are flagged

**Código.** [test_panorama.py#L186](../../../../../app/tests/test_panorama.py#L186-L191)
**Selector.** `app/tests/test_panorama.py::test_large_purchase_markets_are_flagged`

1. **Preparación.** Busque entre los códigos un bien marcado como compra grande y use cemento como control.
2. **Ejecución.** Obtenga el detalle de ambos bienes.
3. **Comprobación.** El primer bien supera el umbral mediano de compras grandes y el cemento no lleva esa marca.

**Resultado.** 1 caso aprobado.

### UT-034 Natural persons are not named

**Código.** [test_panorama.py#L32](../../../../../app/tests/test_panorama.py#L32-L36)
**Selector.** `app/tests/test_panorama.py::test_natural_persons_are_not_named`

1. **Preparación.** Cargue el historial que contiene registros identificados como persona natural.
2. **Ejecución.** Consulte el detalle de proveedores de cemento.
3. **Comprobación.** Los registros individuales quedan excluidos de la lista de nombres mostrados.

**Resultado.** 1 caso aprobado.

### UT-035 Overview totals match filters

**Código.** [test_panorama.py#L39](../../../../../app/tests/test_panorama.py#L39-L46)
**Selector.** `app/tests/test_panorama.py::test_overview_totals_match_filters`

1. **Preparación.** Prepare una consulta al panorama sin filtro y otra con La Libertad.
2. **Ejecución.** Obtenga el panorama y sume los conteos por año y tamaño.
3. **Comprobación.** El total general coincide con la fuente. El filtro reduce el conteo y muestra solo La Libertad.

**Resultado.** 1 caso aprobado.

### UT-036 Invalid key does not use fallback

**Código.** [test_rn002.py#L49](../../../../../app/tests/test_rn002.py#L49-L60)
**Selector.** `app/tests/test_rn002.py::test_invalid_key_does_not_use_fallback`

1. **Preparación.** Simule un error 400 del modelo principal con un modelo de respaldo configurado.
2. **Ejecución.** Pida una respuesta JSON al modelo principal.
3. **Comprobación.** Se informa el código 400 y la llamada queda limitada al modelo principal.

**Resultado.** 1 caso aprobado.

### UT-037 Retries and reports the code without fallback

**Código.** [test_rn002.py#L35](../../../../../app/tests/test_rn002.py#L35-L40)
**Selector.** `app/tests/test_rn002.py::test_retries_and_reports_the_code_without_fallback`

1. **Preparación.** Simule indisponibilidad 503 del modelo principal y desactive el respaldo.
2. **Ejecución.** Solicite una respuesta JSON y cuente las llamadas.
3. **Comprobación.** Los intentos coinciden con la configuración de reintentos más la llamada inicial. Se devuelve el error 503.

**Resultado.** 1 caso aprobado.

### UT-038 Uses fallback model when primary is unavailable

**Código.** [test_rn002.py#L43](../../../../../app/tests/test_rn002.py#L43-L46)
**Selector.** `app/tests/test_rn002.py::test_uses_fallback_model_when_primary_is_unavailable`

1. **Preparación.** Use el modelo principal no disponible y configure un respaldo simulado que responda.
2. **Ejecución.** Solicite una respuesta JSON.
3. **Comprobación.** El resultado simulado se obtiene desde el modelo de respaldo.

**Resultado.** 1 caso aprobado.

### UT-039 Grafico mensual conserva el pico y el mes seleccionado

**Código.** [test_servicios_unitarios.py#L88](../pruebas/test_servicios_unitarios.py#L88-L97)
**Selector.** `docs/evidencias/Diaz_Arturo/unitarias/pruebas/test_servicios_unitarios.py::test_grafico_mensual_conserva_el_pico_y_el_mes_seleccionado`

1. **Preparación.** Prepare dos meses con 4 y 11 convocatorias, con enero seleccionado. Incluya una lista vacía.
2. **Ejecución.** Genere ambos gráficos y revise su geometría.
3. **Comprobación.** La lista vacía no genera gráfico. Febrero es el pico, enero sigue seleccionado y el área se cierra.

**Resultado.** 1 caso aprobado.
