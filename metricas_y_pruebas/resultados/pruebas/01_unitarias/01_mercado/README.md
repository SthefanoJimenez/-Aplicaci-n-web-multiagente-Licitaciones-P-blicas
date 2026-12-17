# Pruebas unitarias de Mercado

Las capturas se muestran junto a cada ficha. La pantalla de la aplicación ilustra el recorrido y el registro de pytest acredita la ejecución de la prueba. [Ir a las fichas](#fichas-por-función-de-prueba) · [Ver la galería del módulo](galeria.md).

**Responsable.** Arturo Díaz Pretell, grupo 16, Taller Integrador I.

## Descripción del caso de prueba

**Escenario.** Panorama del mercado, selección de CUBSO, estadísticas de compras históricas y veredicto de rentabilidad.

**Casos de uso.** UC-01, UC-11, UC-12 y UC-13.

**Datos de entrada y entorno.** Usa el catálogo y registros versionados, conjuntos reducidos de adjudicaciones y respuestas fijas del clasificador. Python 3.12.16 y pytest 9.1.1. El ejecutor prepara SQLite temporal.

## Procedimiento de reproducción

1. Siga la [preparación del entorno](../README.md#preparación-y-ejecución) y permanezca en la raíz del proyecto.
2. Ejecute el comando del módulo.

```powershell
python metricas_y_pruebas/scripts/pruebas/01_unitarias/probar_cambios_local.py '@metricas_y_pruebas/resultados/pruebas/01_unitarias/01_mercado/seleccion.txt' -vv --color=no
```

3. Compruebe los estados y el resumen de la consola. Para una prueba individual, use el selector de su ficha en lugar del archivo de selección. Las variantes se detallan en la matriz de resultados.

## Resultados entregados

El 13 de diciembre de 2026 pasaron 52 casos, con 0 subpruebas y sin fallos ni omisiones. La ejecución independiente duró 43.20 s.

[Selección](seleccion.txt) · [Matriz de resultados](casos.csv) · [Salida de pytest](salida.txt) · [JUnit](resultado.xml).

## Evidencia de la ejecución del módulo

Extracto del registro de pytest del 16 de diciembre de 2026.

![Ejecución consolidada de Mercado](pytest-01-mercado.png)

Resumen Modulo - Mercado - p1.

![Resumen Modulo - Mercado - p1](capturas/modulo-powershell-01.webp)

Resumen Modulo - Mercado - p2.

![Resumen Modulo - Mercado - p2](capturas/modulo-powershell-02.webp)

## Fichas por función de prueba

| Caso | Código | Casos aprobados |
| --- | --- | ---: |
| [UT-001](#ut-001) | [test_company_product.py#L163](../../../../../app/tests/test_company_product.py#L163-L169) | 1 |
| [UT-002](#ut-002) | [test_hu001.py#L44](../../../../../app/tests/test_hu001.py#L44-L47) | 1 |
| [UT-003](#ut-003) | [test_hu001.py#L57](../../../../../app/tests/test_hu001.py#L57-L59) | 1 |
| [UT-004](#ut-004) | [test_hu001.py#L50](../../../../../app/tests/test_hu001.py#L50-L54) | 1 |
| [UT-005](#ut-005) | [test_hu001.py#L62](../../../../../app/tests/test_hu001.py#L62-L65) | 1 |
| [UT-006](#ut-006) | [test_hu001.py#L70](../../../../../app/tests/test_hu001.py#L70-L72) | 3 |
| [UT-007](#ut-007) | [test_hu001.py#L75](../../../../../app/tests/test_hu001.py#L75-L77) | 1 |
| [UT-008](#ut-008) | [test_hu001.py#L36](../../../../../app/tests/test_hu001.py#L36-L41) | 1 |
| [UT-009](#ut-009) | [test_hu001.py#L30](../../../../../app/tests/test_hu001.py#L30-L33) | 1 |
| [UT-010](#ut-010) | [test_hu001.py#L80](../../../../../app/tests/test_hu001.py#L80-L83) | 1 |
| [UT-011](#ut-011) | [test_hu002.py#L27](../../../../../app/tests/test_hu002.py#L27-L32) | 1 |
| [UT-012](#ut-012) | [test_hu002.py#L131](../../../../../app/tests/test_hu002.py#L131-L136) | 1 |
| [UT-013](#ut-013) | [test_hu002.py#L43](../../../../../app/tests/test_hu002.py#L43-L51) | 1 |
| [UT-014](#ut-014) | [test_hu002.py#L54](../../../../../app/tests/test_hu002.py#L54-L58) | 1 |
| [UT-015](#ut-015) | [test_hu002.py#L61](../../../../../app/tests/test_hu002.py#L61-L65) | 1 |
| [UT-016](#ut-016) | [test_hu002.py#L35](../../../../../app/tests/test_hu002.py#L35-L40) | 1 |
| [UT-017](#ut-017) | [test_hu002.py#L68](../../../../../app/tests/test_hu002.py#L68-L69) | 1 |
| [UT-018](#ut-018) | [test_hu003.py#L50](../../../../../app/tests/test_hu003.py#L50-L52) | 1 |
| [UT-019](#ut-019) | [test_hu003.py#L71](../../../../../app/tests/test_hu003.py#L71-L74) | 1 |
| [UT-020](#ut-020) | [test_hu003.py#L55](../../../../../app/tests/test_hu003.py#L55-L68) | 1 |
| [UT-021](#ut-021) | [test_hu003.py#L36](../../../../../app/tests/test_hu003.py#L36-L40) | 1 |
| [UT-022](#ut-022) | [test_hu003.py#L77](../../../../../app/tests/test_hu003.py#L77-L80) | 1 |
| [UT-023](#ut-023) | [test_hu003.py#L118](../../../../../app/tests/test_hu003.py#L118-L122) | 1 |
| [UT-024](#ut-024) | [test_hu003.py#L43](../../../../../app/tests/test_hu003.py#L43-L47) | 1 |
| [UT-025](#ut-025) | [test_hu005_hu006.py#L76](../../../../../app/tests/test_hu005_hu006.py#L76-L86) | 1 |
| [UT-026](#ut-026) | [test_hu005_hu006.py#L39](../../../../../app/tests/test_hu005_hu006.py#L39-L40) | 6 |
| [UT-027](#ut-027) | [test_hu005_hu006.py#L44](../../../../../app/tests/test_hu005_hu006.py#L44-L46) | 7 |
| [UT-028](#ut-028) | [test_hu005_hu006.py#L50](../../../../../app/tests/test_hu005_hu006.py#L50-L55) | 1 |
| [UT-029](#ut-029) | [test_hu005_hu006.py#L58](../../../../../app/tests/test_hu005_hu006.py#L58-L66) | 1 |
| [UT-030](#ut-030) | [test_panorama.py#L49](../../../../../app/tests/test_panorama.py#L49-L53) | 1 |
| [UT-031](#ut-031) | [test_panorama.py#L25](../../../../../app/tests/test_panorama.py#L25-L29) | 1 |
| [UT-032](#ut-032) | [test_panorama.py#L56](../../../../../app/tests/test_panorama.py#L56-L62) | 1 |
| [UT-033](#ut-033) | [test_panorama.py#L186](../../../../../app/tests/test_panorama.py#L186-L191) | 1 |
| [UT-034](#ut-034) | [test_panorama.py#L32](../../../../../app/tests/test_panorama.py#L32-L36) | 1 |
| [UT-035](#ut-035) | [test_panorama.py#L39](../../../../../app/tests/test_panorama.py#L39-L46) | 1 |
| [UT-036](#ut-036) | [test_rn002.py#L49](../../../../../app/tests/test_rn002.py#L49-L60) | 1 |
| [UT-037](#ut-037) | [test_rn002.py#L35](../../../../../app/tests/test_rn002.py#L35-L40) | 1 |
| [UT-038](#ut-038) | [test_rn002.py#L43](../../../../../app/tests/test_rn002.py#L43-L46) | 1 |
| [UT-039](#ut-039) | [test_servicios_unitarios.py#L88](../../../../scripts/pruebas/01_unitarias/pruebas/test_servicios_unitarios.py#L88-L97) | 1 |

<a name="ut-001"></a>

### UT-001 Local profile search rejects empty generic and no overlap

**Código.** [test_company_product.py#L163](../../../../../app/tests/test_company_product.py#L163-L169)
**Selector.** `app/tests/test_company_product.py::test_local_profile_search_rejects_empty_generic_and_no_overlap`

1. **Preparación.** Defina perfiles vacío, genérico, sin coincidencias y de venta de cemento.
2. **Ejecución.** Busque candidatos locales en el catálogo con la actividad y el rubro de cada perfil.
3. **Comprobación.** Los tres primeros quedan vacíos. Cemento devuelve hasta tres códigos válidos y al menos un nombre de cemento.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

#### Candidatos CUBSO sugeridos desde el perfil

**Fecha de la evidencia.** 4 de diciembre de 2026.

Abrir «Evaluar mi producto» con el perfil de prueba guardado. Leer los códigos de los bienes sugeridos y sus conteos de compras. Se muestran barras de construcción CUBSO 130018, 130024 y 130020. La captura se tomó antes de elegir el bien.

![Candidatos CUBSO sugeridos desde el perfil](capturas/seleccion-cubso.webp)

Mercado - Búsqueda de un bien - Entrada a Evaluar mi producto.

![UT-001 · Mercado - Búsqueda de un bien - Entrada a Evaluar mi producto](capturas/ut-001-web-01.webp)

UT-001 - Contexto - Sugerencias locales según el perfil.

![UT-001 · UT-001 - Contexto - Sugerencias locales según el perfil](capturas/ut-001-web-02.webp)

UT-001 - Perfil vacío pide descripción del bien.

![UT-001 · UT-001 - Perfil vacío pide descripción del bien](capturas/ut-001-web-03.webp)

Formulario de registro de la cuenta de prueba «Vacio», antes de completar el perfil. Se cubrieron los campos de acceso en la captura.

![UT-001 · Registro de la cuenta de prueba con los campos de acceso cubiertos](capturas/ut-001-registro-cuenta-vacia.webp)

<details>
<summary>Ver 3 capturas más de contexto</summary>

Evaluación de producto de cuenta sin datos.

![UT-001 · Evaluación de producto de cuenta sin datos](capturas/ut-001-web-04.webp)

Evaluar Producto - Forma 1.

![UT-001 · Evaluar Producto - Forma 1](capturas/ut-001-web-05.webp)

Evaluar Producto - Forma 2.

![UT-001 · Evaluar Producto - Forma 2](capturas/ut-001-web-06.webp)

</details>

**Ejecución en PowerShell.**

UT-001 - Contexto - Sugerencias locales según el perfil - Auto.

![UT-001 · UT-001 - Contexto - Sugerencias locales según el perfil - Auto](capturas/ut-001-powershell-01.webp)

<a name="ut-002"></a>

### UT-002 All candidates exist in catalog

**Código.** [test_hu001.py#L44](../../../../../app/tests/test_hu001.py#L44-L47)
**Selector.** `app/tests/test_hu001.py::test_all_candidates_exist_in_catalog`

1. **Preparación.** Simule una lista del modelo con códigos existentes e inexistentes.
2. **Ejecución.** Clasifique una descripción y recorra los candidatos devueltos.
3. **Comprobación.** Cada código devuelto pertenece al catálogo.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La selección muestra los candidatos del catálogo con su código CUBSO, nombre y unidad.

![UT-002 · Pantalla del recorrido asociado](capturas/ut-008-web-03.webp)

**Ejecución en PowerShell.**

UT-002 - Resultado - Candidatos válidos del catálogo.

![UT-002 · UT-002 - Resultado - Candidatos válidos del catálogo](capturas/ut-002-powershell-01.webp)

<a name="ut-003"></a>

### UT-003 If choosing fails the error is raised

**Código.** [test_hu001.py#L57](../../../../../app/tests/test_hu001.py#L57-L59)
**Selector.** `app/tests/test_hu001.py::test_if_choosing_fails_the_error_is_raised`

1. **Preparación.** Simule un modelo que falla al elegir el producto.
2. **Ejecución.** Clasifique la descripción «cemento».
3. **Comprobación.** La clasificación propaga ModelError.

**Resultado.** 1 caso aprobado.

**Ejecución en PowerShell.**

UT-003 - Resultado - Error al elegir candidatos.

![UT-003 · UT-003 - Resultado - Error al elegir candidatos](capturas/ut-003-powershell-01.webp)

<a name="ut-004"></a>

### UT-004 If rephrasing fails continues with original description

**Código.** [test_hu001.py#L50](../../../../../app/tests/test_hu001.py#L50-L54)
**Selector.** `app/tests/test_hu001.py::test_if_rephrasing_fails_continues_with_original_description`

1. **Preparación.** Simule un fallo al reformular y un código de cemento válido al elegir.
2. **Ejecución.** Clasifique la descripción original de cemento Portland tipo I.
3. **Comprobación.** Se conserva el código de cemento y el campo de descripción reformulada queda vacío.

**Resultado.** 1 caso aprobado.

**Ejecución en PowerShell.**

UT-004 - Resultado - Conservar la descripción si falla la reformulación.

![UT-004 · UT-004 - Resultado - Conservar la descripción si falla la reformulación](capturas/ut-004-powershell-01.webp)

<a name="ut-005"></a>

### UT-005 Preselection recovers colloquial descriptions thanks to rephrasing

**Código.** [test_hu001.py#L62](../../../../../app/tests/test_hu001.py#L62-L65)
**Selector.** `app/tests/test_hu001.py::test_preselection_recovers_colloquial_descriptions_thanks_to_rephrasing`

1. **Preparación.** Prepare «fierro corrugado de media pulgada» y su equivalente técnico.
2. **Ejecución.** Compare la preselección con y sin la reformulación.
3. **Comprobación.** La barra de media pulgada aparece al aportar la reformulación técnica.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El formulario permite describir el bien y consultar los candidatos del catálogo.

![UT-005 · Pantalla del recorrido asociado](capturas/ut-008-web-01.webp)

**Ejecución en PowerShell.**

UT-005 - Resultado - Búsqueda con expresiones coloquiales.

![UT-005 · UT-005 - Resultado - Búsqueda con expresiones coloquiales](capturas/ut-005-powershell-01.webp)

<a name="ut-006"></a>

### UT-006 Rejects empty descriptions

**Código.** [test_hu001.py#L70](../../../../../app/tests/test_hu001.py#L70-L72)
**Selector.** `app/tests/test_hu001.py::test_rejects_empty_descriptions`

1. **Preparación.** Use una cadena vacía, espacios y un valor ausente como descripciones.
2. **Ejecución.** Ejecute la identificación del bien con cada variante.
3. **Comprobación.** Las tres variantes provocan InvalidDescription.

**Resultado.** 3 casos aprobados.

**Contexto visual en la web.** El formulario permite describir el bien y consultar los candidatos del catálogo.

![UT-006 · Pantalla del recorrido asociado](capturas/ut-008-web-01.webp)

**Ejecución en PowerShell.**

UT-006 - Resultado - Rechazo de descripciones vacías.

![UT-006 · UT-006 - Resultado - Rechazo de descripciones vacías](capturas/ut-006-powershell-01.webp)

UT-006 - Resultado - Rechazo de descripciones vacías - 1.

![UT-006 · UT-006 - Resultado - Rechazo de descripciones vacías - 1](capturas/ut-006-powershell-02.webp)

<details>
<summary>Ver 2 capturas más de PowerShell</summary>

UT-006 - Resultado - Rechazo de descripciones vacías - 2.

![UT-006 · UT-006 - Resultado - Rechazo de descripciones vacías - 2](capturas/ut-006-powershell-03.webp)

UT-006 - Resultado - Rechazo de descripciones vacías - 3.

![UT-006 · UT-006 - Resultado - Rechazo de descripciones vacías - 3](capturas/ut-006-powershell-04.webp)

</details>

<a name="ut-007"></a>

### UT-007 Rejects too long descriptions

**Código.** [test_hu001.py#L75](../../../../../app/tests/test_hu001.py#L75-L77)
**Selector.** `app/tests/test_hu001.py::test_rejects_too_long_descriptions`

1. **Preparación.** Genere una descripción de 301 caracteres.
2. **Ejecución.** Pásela al identificador del bien.
3. **Comprobación.** Se produce InvalidDescription por exceder el límite.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El formulario permite describir el bien y consultar los candidatos del catálogo.

![UT-007 · Pantalla del recorrido asociado](capturas/ut-008-web-01.webp)

**Ejecución en PowerShell.**

UT-007 - Resultado - Rechazo de descripciones demasiado largas.

![UT-007 · UT-007 - Resultado - Rechazo de descripciones demasiado largas](capturas/ut-007-powershell-01.webp)

<a name="ut-008"></a>

### UT-008 Returns up to three candidates in order with code name and unit

**Código.** [test_hu001.py#L36](../../../../../app/tests/test_hu001.py#L36-L41)
**Selector.** `app/tests/test_hu001.py::test_returns_up_to_three_candidates_in_order_with_code_name_and_unit`

1. **Preparación.** Simule cinco códigos, uno inexistente, en un orden fijo.
2. **Ejecución.** Clasifique «cemento en bolsa» con esa respuesta simulada.
3. **Comprobación.** Se devuelven hasta tres candidatos válidos en orden, con código, nombre y unidad. El inexistente queda descartado.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Mercado - Búsqueda de un bien - Descripción y resultados de la búsqueda - p1.

![UT-008 · Mercado - Búsqueda de un bien - Descripción y resultados de la búsqueda - p1](capturas/ut-008-web-01.webp)

Mercado - Búsqueda de un bien - Descripción y resultados de la búsqueda - p2.

![UT-008 · Mercado - Búsqueda de un bien - Descripción y resultados de la búsqueda - p2](capturas/ut-008-web-02.webp)

Mercado - Precios y competencia - Selección de candidato.

![UT-008 · Mercado - Precios y competencia - Selección de candidato](capturas/ut-008-web-03.webp)

**Ejecución en PowerShell.**

UT-008 - Resultado - Hasta tres candidatos válidos y ordenados.

![UT-008 · UT-008 - Resultado - Hasta tres candidatos válidos y ordenados](capturas/ut-008-powershell-01.webp)

<a name="ut-009"></a>

### UT-009 Validates and discards nonexistent and repeated codes

**Código.** [test_hu001.py#L30](../../../../../app/tests/test_hu001.py#L30-L33)
**Selector.** `app/tests/test_hu001.py::test_validates_and_discards_nonexistent_and_repeated_codes`

1. **Preparación.** Mezcle dos códigos válidos con un duplicado, uno inexistente y texto libre.
2. **Ejecución.** Valide la lista contra el catálogo.
3. **Comprobación.** Quedan los dos válidos en orden, una sola vez. Se descartan el inexistente y el texto.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La selección muestra los candidatos del catálogo con su código CUBSO, nombre y unidad.

![UT-009 · Pantalla del recorrido asociado](capturas/ut-008-web-03.webp)

**Ejecución en PowerShell.**

UT-009 - Resultado - Descarte de códigos inexistentes o duplicados.

![UT-009 · UT-009 - Resultado - Descarte de códigos inexistentes o duplicados](capturas/ut-009-powershell-01.webp)

<a name="ut-010"></a>

### UT-010 Without valid candidates returns no evidence

**Código.** [test_hu001.py#L80](../../../../../app/tests/test_hu001.py#L80-L83)
**Selector.** `app/tests/test_hu001.py::test_without_valid_candidates_returns_no_evidence`

1. **Preparación.** Sustituya el clasificador por una respuesta sin candidatos.
2. **Ejecución.** Identifique el bien con una descripción de limpieza.
3. **Comprobación.** El orquestador devuelve el estado NO_EVIDENCE.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El formulario permite describir el bien y consultar los candidatos del catálogo.

![UT-010 · Pantalla del recorrido asociado](capturas/ut-008-web-01.webp)

**Ejecución en PowerShell.**

UT-010 - Resultado - Búsqueda sin candidatos válidos.

![UT-010 · UT-010 - Resultado - Búsqueda sin candidatos válidos](capturas/ut-010-powershell-01.webp)

<a name="ut-011"></a>

### UT-011 Computes p25 median and p75 with linear interpolation

**Código.** [test_hu002.py#L27](../../../../../app/tests/test_hu002.py#L27-L32)
**Selector.** `app/tests/test_hu002.py::test_computes_p25_median_and_p75_with_linear_interpolation`

1. **Preparación.** Obtenga los precios del cemento tipo I y calcule sus percentiles por interpolación lineal.
2. **Ejecución.** Analice el bien y recupere P25, mediana y P75.
3. **Comprobación.** Los tres valores coinciden con el cálculo independiente y permanecen ordenados.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Mercado - Precios y competencia - Rango de precios y postores.

![UT-011 · Mercado - Precios y competencia - Rango de precios y postores](capturas/ut-011-web-01.webp)

**Ejecución en PowerShell.**

UT-011 - Resultado - Cálculo de percentiles del rango de precios.

![UT-011 · UT-011 - Resultado - Cálculo de percentiles del rango de precios](capturas/ut-011-powershell-01.webp)

<a name="ut-012"></a>

### UT-012 Currency and unit formats

**Código.** [test_hu002.py#L131](../../../../../app/tests/test_hu002.py#L131-L136)
**Selector.** `app/tests/test_hu002.py::test_currency_and_unit_formats`

1. **Preparación.** Prepare dos montos y unidades de galón, metro cúbico y kilogramo.
2. **Ejecución.** Formatee los montos en soles y convierta las etiquetas de unidad.
3. **Comprobación.** Se respetan separadores y decimales. Las unidades se muestran como galón, m³ y kilogramo.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La ficha identifica la unidad de compra y muestra las estadísticas del bien seleccionado.

![UT-012 · Pantalla del recorrido asociado](capturas/ut-013-web-02.webp)

**Ejecución en PowerShell.**

UT-012 - Resultado - Formato de moneda y unidad.

![UT-012 · UT-012 - Resultado - Formato de moneda y unidad](capturas/ut-012-powershell-01.webp)

<a name="ut-013"></a>

### UT-013 Filters by code and unit

**Código.** [test_hu002.py#L43](../../../../../app/tests/test_hu002.py#L43-L51)
**Selector.** `app/tests/test_hu002.py::test_filters_by_code_and_unit`

1. **Preparación.** Calcule primero el mercado del cemento. Añada una adjudicación del mismo código con unidad kilogramo y precio atípico.
2. **Ejecución.** Repita el análisis con los datos modificados temporalmente.
3. **Comprobación.** El conteo de adjudicaciones y el P75 se mantienen.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Mercado - Búsqueda de un bien - Código y unidad del candidato.

![UT-013 · Mercado - Búsqueda de un bien - Código y unidad del candidato](capturas/ut-013-web-01.webp)

Mercado - Precios y competencia - Datos del producto en el mercado.

![UT-013 · Mercado - Precios y competencia - Datos del producto en el mercado](capturas/ut-013-web-02.webp)

**Ejecución en PowerShell.**

UT-013 - Resultado - Filtro por código y unidad de compra.

![UT-013 · UT-013 - Resultado - Filtro por código y unidad de compra](capturas/ut-013-powershell-01.webp)

<a name="ut-014"></a>

### UT-014 Good below minimum has insufficient evidence

**Código.** [test_hu002.py#L54](../../../../../app/tests/test_hu002.py#L54-L58)
**Selector.** `app/tests/test_hu002.py::test_good_below_minimum_has_insufficient_evidence`

1. **Preparación.** Seleccione una malla con historial por debajo del mínimo para emitir un veredicto.
2. **Ejecución.** Analice su mercado.
3. **Comprobación.** Se devuelve evidencia insuficiente y una mediana disponible.

**Resultado.** 1 caso aprobado.

**Ejecución en PowerShell.**

UT-014 - Resultado - Historial insuficiente.

![UT-014 · UT-014 - Resultado - Historial insuficiente](capturas/ut-014-powershell-01.webp)

<a name="ut-015"></a>

### UT-015 Good without awards has no range

**Código.** [test_hu002.py#L61](../../../../../app/tests/test_hu002.py#L61-L65)
**Selector.** `app/tests/test_hu002.py::test_good_without_awards_has_no_range`

1. **Preparación.** Seleccione un código sin adjudicaciones.
2. **Ejecución.** Analice su mercado.
3. **Comprobación.** El conteo es cero, los tres percentiles quedan ausentes y se devuelve el estado sin evidencia.

**Resultado.** 1 caso aprobado.

**Ejecución en PowerShell.**

UT-015 - Resultado - Bien sin adjudicaciones.

![UT-015 · UT-015 - Resultado - Bien sin adjudicaciones](capturas/ut-015-powershell-01.webp)

<a name="ut-016"></a>

### UT-016 Reports unit number of awards and period

**Código.** [test_hu002.py#L35](../../../../../app/tests/test_hu002.py#L35-L40)
**Selector.** `app/tests/test_hu002.py::test_reports_unit_number_of_awards_and_period`

1. **Preparación.** Cargue las adjudicaciones históricas del diésel.
2. **Ejecución.** Analice su mercado y compare con las filas fuente.
3. **Comprobación.** La unidad es galón y coinciden el conteo y los años mínimo y máximo.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La ficha identifica la unidad de compra y muestra las estadísticas del bien seleccionado.

![UT-016 · Pantalla del recorrido asociado](capturas/ut-013-web-02.webp)

**Ejecución en PowerShell.**

UT-016 - Resultado - Unidad, cantidad y periodo del historial.

![UT-016 · UT-016 - Resultado - Unidad, cantidad y periodo del historial](capturas/ut-016-powershell-01.webp)

<a name="ut-017"></a>

### UT-017 Same result on repeated calls

**Código.** [test_hu002.py#L68](../../../../../app/tests/test_hu002.py#L68-L69)
**Selector.** `app/tests/test_hu002.py::test_same_result_on_repeated_calls`

1. **Preparación.** Mantenga fijos el código de cemento tipo I y los datos del mercado.
2. **Ejecución.** Repita dos veces el mismo análisis.
3. **Comprobación.** Los dos resultados son idénticos.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La ficha muestra el rango de precios y el resumen del número de postores.

![UT-017 · Pantalla del recorrido asociado](capturas/ut-011-web-01.webp)

**Ejecución en PowerShell.**

UT-017 - Resultado - Resultado estable con la misma entrada.

![UT-017 · UT-017 - Resultado - Resultado estable con la misma entrada](capturas/ut-017-powershell-01.webp)

<a name="ut-018"></a>

### UT-018 Awards from la libertad entities

**Código.** [test_hu003.py#L50](../../../../../app/tests/test_hu003.py#L50-L52)
**Selector.** `app/tests/test_hu003.py::test_awards_from_la_libertad_entities`

1. **Preparación.** Filtre en los datos históricos las filas de cemento adjudicadas en La Libertad.
2. **Ejecución.** Analice el código y compare el conteo departamental.
3. **Comprobación.** El total informado coincide con el conteo directo de la fuente.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El mapa y el listado permiten consultar los lugares de entrega, incluida La Libertad.

![UT-018 · Pantalla del recorrido asociado](capturas/ut-035-web-03.webp)

**Ejecución en PowerShell.**

UT-018 - Resultado - Adjudicaciones de entidades de La Libertad.

![UT-018 · UT-018 - Resultado - Adjudicaciones de entidades de La Libertad](capturas/ut-018-powershell-01.webp)

<a name="ut-019"></a>

### UT-019 Good without bidder data

**Código.** [test_hu003.py#L71](../../../../../app/tests/test_hu003.py#L71-L74)
**Selector.** `app/tests/test_hu003.py::test_good_without_bidder_data`

1. **Preparación.** Seleccione un bien con adjudicaciones y sin dato de postores.
2. **Ejecución.** Calcule los indicadores de mercado.
3. **Comprobación.** Hay adjudicaciones y cero registros con postores. La mediana y el porcentaje de postor único quedan ausentes.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La ficha muestra el rango de precios y el resumen del número de postores.

![UT-019 · Pantalla del recorrido asociado](capturas/ut-011-web-01.webp)

**Ejecución en PowerShell.**

UT-019 - Resultado - Bien sin datos de postores.

![UT-019 · UT-019 - Resultado - Bien sin datos de postores](capturas/ut-019-powershell-01.webp)

<a name="ut-020"></a>

### UT-020 Hand built case gives expected indicators

**Código.** [test_hu003.py#L55](../../../../../app/tests/test_hu003.py#L55-L68)
**Selector.** `app/tests/test_hu003.py::test_hand_built_case_gives_expected_indicators`

1. **Preparación.** Cree cinco adjudicaciones con 1, 1, 3, 4 y un dato ausente de postores. Tres son de La Libertad.
2. **Ejecución.** Sustituya el historial por esas filas y analice el cemento.
3. **Comprobación.** Se cuentan cuatro datos, mediana de 2 postores, 50 % de postor único y 3 adjudicaciones en La Libertad.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La ficha muestra el rango de precios y el resumen del número de postores.

![UT-020 · Pantalla del recorrido asociado](capturas/ut-011-web-01.webp)

**Ejecución en PowerShell.**

UT-020 - Resultado - Indicadores con una muestra calculada a mano.

![UT-020 · UT-020 - Resultado - Indicadores con una muestra calculada a mano](capturas/ut-020-powershell-01.webp)

<a name="ut-021"></a>

### UT-021 Median bidders per process excluding missing data

**Código.** [test_hu003.py#L36](../../../../../app/tests/test_hu003.py#L36-L40)
**Selector.** `app/tests/test_hu003.py::test_median_bidders_per_process_excluding_missing_data`

1. **Preparación.** Tome el historial de cemento y retire los valores ausentes de postores.
2. **Ejecución.** Calcule el análisis del bien y la mediana de la lista limpia en forma independiente.
3. **Comprobación.** Coinciden el conteo de registros con postores y su mediana.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La ficha muestra el rango de precios y el resumen del número de postores.

![UT-021 · Pantalla del recorrido asociado](capturas/ut-011-web-01.webp)

**Ejecución en PowerShell.**

UT-021 - Resultado - Mediana de postores con datos disponibles.

![UT-021 · UT-021 - Resultado - Mediana de postores con datos disponibles](capturas/ut-021-powershell-01.webp)

<a name="ut-022"></a>

### UT-022 Nonexistent good has no competition

**Código.** [test_hu003.py#L77](../../../../../app/tests/test_hu003.py#L77-L80)
**Selector.** `app/tests/test_hu003.py::test_nonexistent_good_has_no_competition`

1. **Preparación.** Use un código sin historial.
2. **Ejecución.** Consulte sus indicadores de competencia.
3. **Comprobación.** Los conteos son cero y los indicadores de postores quedan ausentes.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La ficha muestra el rango de precios y el resumen del número de postores.

![UT-022 · Pantalla del recorrido asociado](capturas/ut-011-web-01.webp)

**Ejecución en PowerShell.**

UT-022 - Resultado - Competencia de un bien inexistente.

![UT-022 · UT-022 - Resultado - Competencia de un bien inexistente](capturas/ut-022-powershell-01.webp)

<a name="ut-023"></a>

### UT-023 Number and percent formats

**Código.** [test_hu003.py#L118](../../../../../app/tests/test_hu003.py#L118-L122)
**Selector.** `app/tests/test_hu003.py::test_number_and_percent_formats`

1. **Preparación.** Prepare un entero, un decimal y dos porcentajes con decimales.
2. **Ejecución.** Ejecute las funciones de formato de números y porcentajes.
3. **Comprobación.** El entero se muestra sin decimal. Los porcentajes se redondean a un decimal.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La ficha identifica la unidad de compra y muestra las estadísticas del bien seleccionado.

![UT-023 · Pantalla del recorrido asociado](capturas/ut-013-web-02.webp)

**Ejecución en PowerShell.**

UT-023 - Resultado - Formato de números y porcentajes.

![UT-023 · UT-023 - Resultado - Formato de números y porcentajes](capturas/ut-023-powershell-01.webp)

<a name="ut-024"></a>

### UT-024 Percentage of single bidder processes

**Código.** [test_hu003.py#L43](../../../../../app/tests/test_hu003.py#L43-L47)
**Selector.** `app/tests/test_hu003.py::test_percentage_of_single_bidder_processes`

1. **Preparación.** Cuente los registros de cemento con exactamente un postor entre las filas con dato.
2. **Ejecución.** Ejecute el análisis y compare el conteo y la proporción.
3. **Comprobación.** El número y el porcentaje de postor único se ajustan al cálculo independiente.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La ficha muestra el rango de precios y el resumen del número de postores.

![UT-024 · Pantalla del recorrido asociado](capturas/ut-011-web-01.webp)

**Ejecución en PowerShell.**

UT-024 - Resultado - Porcentaje de procesos con un solo postor.

![UT-024 · UT-024 - Resultado - Porcentaje de procesos con un solo postor](capturas/ut-024-powershell-01.webp)

<a name="ut-025"></a>

### UT-025 Explanation mentions verdict cases and confidence

**Código.** [test_hu005_hu006.py#L76](../../../../../app/tests/test_hu005_hu006.py#L76-L86)
**Selector.** `app/tests/test_hu005_hu006.py::test_explanation_mentions_verdict_cases_and_confidence`

1. **Preparación.** Prepare el historial de cemento y costos por debajo, dentro y por encima del rango.
2. **Ejecución.** Evalúe cada costo y genere una explicación del resultado.
3. **Comprobación.** La explicación incorpora el número de compras, la confianza y los lugares sugeridos. La Libertad aparece si corresponde.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Mercado - Costo y veredicto - Veredicto y explicación-1.

![UT-025 · Mercado - Costo y veredicto - Veredicto y explicación-1](capturas/ut-025-web-01.webp)

Mercado - Costo y veredicto - Veredicto y explicación-2.

![UT-025 · Mercado - Costo y veredicto - Veredicto y explicación-2](capturas/ut-025-web-02.webp)

**Ejecución en PowerShell.**

UT-025 - Resultado - Explicación del veredicto y de su confianza.

![UT-025 · UT-025 - Resultado - Explicación del veredicto y de su confianza](capturas/ut-025-powershell-01.webp)

<a name="ut-026"></a>

### UT-026 Parse cost accepts common formats

**Código.** [test_hu005_hu006.py#L39](../../../../../app/tests/test_hu005_hu006.py#L39-L40)
**Selector.** `app/tests/test_hu005_hu006.py::test_parse_cost_accepts_common_formats`

1. **Preparación.** Prepare seis costos escritos con distintos separadores, moneda o espacios.
2. **Ejecución.** Convierta cada cadena con el analizador de costos.
3. **Comprobación.** Los seis valores numéricos coinciden con los montos esperados.

**Resultado.** 6 casos aprobados.

**Contexto en la aplicación o en los datos.**

Producto a usar.

![UT-026 · Producto a usar](capturas/ut-026-web-01.webp)

Mercado - Costo y veredicto - Entrada a Ingrese su costo.

![UT-026 · Mercado - Costo y veredicto - Entrada a Ingrese su costo](capturas/ut-026-web-02.webp)

Mercado - Costo y veredicto - Ingrese su costo.

![UT-026 · Mercado - Costo y veredicto - Ingrese su costo](capturas/ut-026-web-03.webp)

**Ejecución en PowerShell.**

UT-026 - Resultado - Costos aceptados con formatos habituales.

![UT-026 · UT-026 - Resultado - Costos aceptados con formatos habituales](capturas/ut-026-powershell-01.webp)

UT-026 - Resultado - Costos aceptados con formatos habituales-1.

![UT-026 · UT-026 - Resultado - Costos aceptados con formatos habituales-1](capturas/ut-026-powershell-02.webp)

<details>
<summary>Ver 5 capturas más de PowerShell</summary>

UT-026 - Resultado - Costos aceptados con formatos habituales-2.

![UT-026 · UT-026 - Resultado - Costos aceptados con formatos habituales-2](capturas/ut-026-powershell-03.webp)

UT-026 - Resultado - Costos aceptados con formatos habituales-3.

![UT-026 · UT-026 - Resultado - Costos aceptados con formatos habituales-3](capturas/ut-026-powershell-04.webp)

UT-026 - Resultado - Costos aceptados con formatos habituales-4.

![UT-026 · UT-026 - Resultado - Costos aceptados con formatos habituales-4](capturas/ut-026-powershell-05.webp)

UT-026 - Resultado - Costos aceptados con formatos habituales-5.

![UT-026 · UT-026 - Resultado - Costos aceptados con formatos habituales-5](capturas/ut-026-powershell-06.webp)

UT-026 - Resultado - Costos aceptados con formatos habituales-6.

![UT-026 · UT-026 - Resultado - Costos aceptados con formatos habituales-6](capturas/ut-026-powershell-07.webp)

</details>

<a name="ut-027"></a>

### UT-027 Parse cost rejects invalid values

**Código.** [test_hu005_hu006.py#L44](../../../../../app/tests/test_hu005_hu006.py#L44-L46)
**Selector.** `app/tests/test_hu005_hu006.py::test_parse_cost_rejects_invalid_values`

1. **Preparación.** Prepare costos vacíos, texto, cero, negativo y formatos numéricos inválidos.
2. **Ejecución.** Intente convertir cada una de las siete variantes.
3. **Comprobación.** Cada entrada provoca InvalidCost.

**Resultado.** 7 casos aprobados.

**Contexto visual en la web.** Este es el campo donde el usuario declara el costo por unidad antes de pedir el veredicto.

![UT-027 · Pantalla del recorrido asociado](capturas/ut-026-web-03.webp)

**Ejecución en PowerShell.**

UT-027 - Resultado - Rechazo de costos inválidos.

![UT-027 · UT-027 - Resultado - Rechazo de costos inválidos](capturas/ut-027-powershell-01.webp)

UT-027 - Resultado - Rechazo de costos inválidos-1.

![UT-027 · UT-027 - Resultado - Rechazo de costos inválidos-1](capturas/ut-027-powershell-02.webp)

<details>
<summary>Ver 6 capturas más de PowerShell</summary>

UT-027 - Resultado - Rechazo de costos inválidos-2.

![UT-027 · UT-027 - Resultado - Rechazo de costos inválidos-2](capturas/ut-027-powershell-03.webp)

UT-027 - Resultado - Rechazo de costos inválidos-3.

![UT-027 · UT-027 - Resultado - Rechazo de costos inválidos-3](capturas/ut-027-powershell-04.webp)

UT-027 - Resultado - Rechazo de costos inválidos-4.

![UT-027 · UT-027 - Resultado - Rechazo de costos inválidos-4](capturas/ut-027-powershell-05.webp)

UT-027 - Resultado - Rechazo de costos inválidos-5.

![UT-027 · UT-027 - Resultado - Rechazo de costos inválidos-5](capturas/ut-027-powershell-06.webp)

UT-027 - Resultado - Rechazo de costos inválidos-6.

![UT-027 · UT-027 - Resultado - Rechazo de costos inválidos-6](capturas/ut-027-powershell-07.webp)

UT-027 - Resultado - Rechazo de costos inválidos-7.

![UT-027 · UT-027 - Resultado - Rechazo de costos inválidos-7](capturas/ut-027-powershell-08.webp)

</details>

<a name="ut-028"></a>

### UT-028 Verdict follows sp002 table

**Código.** [test_hu005_hu006.py#L50](../../../../../app/tests/test_hu005_hu006.py#L50-L55)
**Selector.** `app/tests/test_hu005_hu006.py::test_verdict_follows_sp002_table`

1. **Preparación.** Calcule P25 y P75 del cemento. Prepare un costo justo debajo de P25, ambos límites y uno justo por encima de P75.
2. **Ejecución.** Evalúe los cuatro costos contra el mercado.
3. **Comprobación.** Debajo se indica participar, en ambos límites se indica precaución y por encima se indica que no resulta rentable.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Mercado - Costo y veredicto - Costo unitario ingresado-1.

![UT-028 · Mercado - Costo y veredicto - Costo unitario ingresado-1](capturas/ut-028-web-01.webp)

Mercado - Costo y veredicto - Costo unitario ingresado-2.

![UT-028 · Mercado - Costo y veredicto - Costo unitario ingresado-2](capturas/ut-028-web-02.webp)

Mercado - Costo y veredicto - Costo unitario ingresado-3.

![UT-028 · Mercado - Costo y veredicto - Costo unitario ingresado-3](capturas/ut-028-web-03.webp)

<details>
<summary>Ver 3 capturas más de contexto</summary>

Mercado - Costo y veredicto - Costo unitario ingresado-4.

![UT-028 · Mercado - Costo y veredicto - Costo unitario ingresado-4](capturas/ut-028-web-04.webp)

Mercado - Costo y veredicto - Costo unitario ingresado-5.

![UT-028 · Mercado - Costo y veredicto - Costo unitario ingresado-5](capturas/ut-028-web-05.webp)

Mercado - Costo y veredicto - Costo unitario ingresado-6.

![UT-028 · Mercado - Costo y veredicto - Costo unitario ingresado-6](capturas/ut-028-web-06.webp)

</details>

**Ejecución en PowerShell.**

UT-028 - Resultado - Veredicto según la tabla SP-002.

![UT-028 · UT-028 - Resultado - Veredicto según la tabla SP-002](capturas/ut-028-powershell-01.webp)

<a name="ut-029"></a>

### UT-029 Verdict includes confidence and marker

**Código.** [test_hu005_hu006.py#L58](../../../../../app/tests/test_hu005_hu006.py#L58-L66)
**Selector.** `app/tests/test_hu005_hu006.py::test_verdict_includes_confidence_and_marker`

1. **Preparación.** Prepare un resultado de mercado y costos en la mediana y en ambos extremos.
2. **Ejecución.** Evalúe cada costo y revise la confianza y la posición del marcador.
3. **Comprobación.** La confianza corresponde a la muestra. El marcador es central en la mediana, inferior por costo bajo y superior por costo alto.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La pantalla del veredicto muestra el resultado, su confianza y la explicación.

![UT-029 · Pantalla del recorrido asociado](capturas/ut-025-web-01.webp)

**Ejecución en PowerShell.**

UT-029 - Resultado - Confianza y marca del veredicto.

![UT-029 · UT-029 - Resultado - Confianza y marca del veredicto](capturas/ut-029-powershell-01.webp)

<a name="ut-030"></a>

### UT-030 Clean filters ignores unknown values

**Código.** [test_panorama.py#L49](../../../../../app/tests/test_panorama.py#L49-L53)
**Selector.** `app/tests/test_panorama.py::test_clean_filters_ignores_unknown_values`

1. **Preparación.** Prepare filtros desconocidos y otros válidos con el término diésel y espacios sobrantes.
2. **Ejecución.** Limpie ambos juegos de filtros.
3. **Comprobación.** Los desconocidos quedan vacíos. Los válidos conservan sus valores y el término se normaliza.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Portada (landing page).

![UT-030 · Portada (landing page)](capturas/ut-030-web-01.webp)

Panorama - Mercado.

![UT-030 · Panorama - Mercado](capturas/ut-030-web-02.webp)

Panorama del mercado.

![UT-030 · Panorama del mercado](capturas/ut-030-web-03.webp)

<details>
<summary>Ver 16 capturas más de contexto</summary>

Panorama - Filtro - no existente - 1 - Mercado.

![UT-030 · Panorama - Filtro - no existente - 1 - Mercado](capturas/ut-030-web-04.webp)

Panorama - Filtro - no existente - 2 - Mercado.

![UT-030 · Panorama - Filtro - no existente - 2 - Mercado](capturas/ut-030-web-05.webp)

Panorama - Filtro - no existente - 3 - Mercado.

![UT-030 · Panorama - Filtro - no existente - 3 - Mercado](capturas/ut-030-web-06.webp)

Panorama - Filtro - no existente - 4 - Mercado.

![UT-030 · Panorama - Filtro - no existente - 4 - Mercado](capturas/ut-030-web-07.webp)

Panorama - Filtro - no existente - 5 - Mercado.

![UT-030 · Panorama - Filtro - no existente - 5 - Mercado](capturas/ut-030-web-08.webp)

Panorama - Filtro - no existente - 6 - Mercado.

![UT-030 · Panorama - Filtro - no existente - 6 - Mercado](capturas/ut-030-web-09.webp)

Panorama - Filtro - no existente - 7 - Mercado.

![UT-030 · Panorama - Filtro - no existente - 7 - Mercado](capturas/ut-030-web-10.webp)

Panorama - Filtro - no existente - 8 - Mercado.

![UT-030 · Panorama - Filtro - no existente - 8 - Mercado](capturas/ut-030-web-11.webp)

Panorama - Filtro - no existente - 9 - Mercado.

![UT-030 · Panorama - Filtro - no existente - 9 - Mercado](capturas/ut-030-web-12.webp)

Panorama - Filtro - no existente - 10 - Mercado.

![UT-030 · Panorama - Filtro - no existente - 10 - Mercado](capturas/ut-030-web-13.webp)

Panorama - Filtro - existente - 1 - Mercado.

![UT-030 · Panorama - Filtro - existente - 1 - Mercado](capturas/ut-030-web-14.webp)

Panorama - Filtro - existente - 2 - Mercado.

![UT-030 · Panorama - Filtro - existente - 2 - Mercado](capturas/ut-030-web-15.webp)

Panorama - Filtro - existente - 3 - Mercado.

![UT-030 · Panorama - Filtro - existente - 3 - Mercado](capturas/ut-030-web-16.webp)

Panorama - Filtro - existente - 4 - Mercado.

![UT-030 · Panorama - Filtro - existente - 4 - Mercado](capturas/ut-030-web-17.webp)

Panorama - Filtro - existente - 5 - Mercado.

![UT-030 · Panorama - Filtro - existente - 5 - Mercado](capturas/ut-030-web-18.webp)

Panorama - Filtro - existente - 6 - OBSERVACIÓN - Mercado.

![UT-030 · Panorama - Filtro - existente - 6 - OBSERVACIÓN - Mercado](capturas/ut-030-web-19.webp)

</details>

**Ejecución en PowerShell.**

Panorama - UT-030 - Validación de filtros - Mercado.

![UT-030 · Panorama - UT-030 - Validación de filtros - Mercado](capturas/ut-030-powershell-01.webp)

<a name="ut-031"></a>

### UT-031 Detail has same rows as analysis table

**Código.** [test_panorama.py#L25](../../../../../app/tests/test_panorama.py#L25-L29)
**Selector.** `app/tests/test_panorama.py::test_detail_has_same_rows_as_analysis_table`

1. **Preparación.** Cargue la tabla completa de adjudicaciones y el subconjunto del catálogo.
2. **Ejecución.** Compare los conteos del flujo de limpieza y filtre los códigos válidos.
3. **Comprobación.** El último conteo coincide con el detalle y el subconjunto coincide con la tabla de catálogo.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Panorama - UT-031 - Archivos de adjudicaciones y del catálogo - Mercado.

![UT-031 · Panorama - UT-031 - Archivos de adjudicaciones y del catálogo - Mercado](capturas/ut-031-contexto-01.webp)

Panorama - UT-031 - Del Dato Crudo a la Tabla de Analisis - Mercado.

![UT-031 · Panorama - UT-031 - Del Dato Crudo a la Tabla de Analisis - Mercado](capturas/ut-031-web-01.webp)

**Ejecución en PowerShell.**

Panorama - UT-031 - Resultado de la comprobación de filas - Mercado.

![UT-031 · Panorama - UT-031 - Resultado de la comprobación de filas - Mercado](capturas/ut-031-powershell-01.webp)

<a name="ut-032"></a>

### UT-032 Good detail is consistent

**Código.** [test_panorama.py#L56](../../../../../app/tests/test_panorama.py#L56-L62)
**Selector.** `app/tests/test_panorama.py::test_good_detail_is_consistent`

1. **Preparación.** Seleccione el cemento y su unidad registrada.
2. **Ejecución.** Abra el cálculo del detalle del bien y sume sus agrupaciones.
3. **Comprobación.** Los totales por lugar y tamaño coinciden con el total. Las últimas compras son hasta 12 y están en orden descendente.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Panorama - UT-032 - Filtro por cemento - Mercado.

![UT-032 · Panorama - UT-032 - Filtro por cemento - Mercado](capturas/ut-032-web-01.webp)

Panorama - UT-032 - Lista de Cemento - Mercado.

![UT-032 · Panorama - UT-032 - Lista de Cemento - Mercado](capturas/ut-032-web-02.webp)

Panorama - UT-032 - Cemento y unidad registrada - Mercado.

![UT-032 · Panorama - UT-032 - Cemento y unidad registrada - Mercado](capturas/ut-032-web-03.webp)

**Ejecución en PowerShell.**

Panorama - UT-032 - Prueba de Caso - Mercado.

![UT-032 · Panorama - UT-032 - Prueba de Caso - Mercado](capturas/ut-032-powershell-01.webp)

<a name="ut-033"></a>

### UT-033 Large purchase markets are flagged

**Código.** [test_panorama.py#L186](../../../../../app/tests/test_panorama.py#L186-L191)
**Selector.** `app/tests/test_panorama.py::test_large_purchase_markets_are_flagged`

1. **Preparación.** Busque entre los códigos un bien marcado como compra grande y use cemento como control.
2. **Ejecución.** Obtenga el detalle de ambos bienes.
3. **Comprobación.** El primer bien supera el umbral mediano de compras grandes y el cemento no lleva esa marca.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Panorama - UT-033 - Busqueda de mercado grande - Mercado.

![UT-033 · Panorama - UT-033 - Busqueda de mercado grande - Mercado](capturas/ut-033-web-01.webp)

Panorama - UT-033 - Busqueda de mercado grande - Busqueda de ficha - Mercado.

![UT-033 · Panorama - UT-033 - Busqueda de mercado grande - Busqueda de ficha - Mercado](capturas/ut-033-web-02.webp)

Panorama - UT-033 - Busqueda de mercado grande - Comparación - Mercado.

![UT-033 · Panorama - UT-033 - Busqueda de mercado grande - Comparación - Mercado](capturas/ut-033-web-03.webp)

**Ejecución en PowerShell.**

Panorama - UT-033 - Busqueda de mercado grande - Auto - Mercado.

![UT-033 · Panorama - UT-033 - Busqueda de mercado grande - Auto - Mercado](capturas/ut-033-powershell-01.webp)

<a name="ut-034"></a>

### UT-034 Natural persons are not named

**Código.** [test_panorama.py#L32](../../../../../app/tests/test_panorama.py#L32-L36)
**Selector.** `app/tests/test_panorama.py::test_natural_persons_are_not_named`

1. **Preparación.** Cargue el historial que contiene registros identificados como persona natural.
2. **Ejecución.** Consulte el detalle de proveedores de cemento.
3. **Comprobación.** Los registros individuales quedan excluidos de la lista de nombres mostrados.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Panorama - UT-034 - Prot Per Nat - p1 - Mercado.

![UT-034 · Panorama - UT-034 - Prot Per Nat - p1 - Mercado](capturas/ut-034-web-01.webp)

Panorama - UT-034 - Prot Per Nat - p2 - Mercado.

![UT-034 · Panorama - UT-034 - Prot Per Nat - p2 - Mercado](capturas/ut-034-web-02.webp)

**Ejecución en PowerShell.**

Panorama - UT-034 - Prot Per Nat - Auto - Mercado.

![UT-034 · Panorama - UT-034 - Prot Per Nat - Auto - Mercado](capturas/ut-034-powershell-01.webp)

<a name="ut-035"></a>

### UT-035 Overview totals match filters

**Código.** [test_panorama.py#L39](../../../../../app/tests/test_panorama.py#L39-L46)
**Selector.** `app/tests/test_panorama.py::test_overview_totals_match_filters`

1. **Preparación.** Prepare una consulta al panorama sin filtro y otra con La Libertad.
2. **Ejecución.** Obtenga el panorama y sume los conteos por año y tamaño.
3. **Comprobación.** El total general coincide con la fuente. El filtro reduce el conteo y muestra solo La Libertad.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Panorama - con y sin filtro La Libertad -Comparación general - p1.

![UT-035 · Panorama - con y sin filtro La Libertad -Comparación general - p1](capturas/ut-035-web-01.webp)

Panorama - con y sin filtro La Libertad -Comparación general - p2.

![UT-035 · Panorama - con y sin filtro La Libertad -Comparación general - p2](capturas/ut-035-web-02.webp)

Panorama - con y sin filtro La Libertad -Comparación general - p3.

![UT-035 · Panorama - con y sin filtro La Libertad -Comparación general - p3](capturas/ut-035-web-03.webp)

<details>
<summary>Ver 28 capturas más de contexto</summary>

Panorama - con y sin filtro La Libertad -Comparación general - p4.

![UT-035 · Panorama - con y sin filtro La Libertad -Comparación general - p4](capturas/ut-035-web-04.webp)

Panorama - con y sin filtro La Libertad -Comparación general - p5.

![UT-035 · Panorama - con y sin filtro La Libertad -Comparación general - p5](capturas/ut-035-web-05.webp)

Panorama - con y sin filtro La Libertad -Comparación general - p6.

![UT-035 · Panorama - con y sin filtro La Libertad -Comparación general - p6](capturas/ut-035-web-06.webp)

Prueba - panorama sin filtros - Mercado.

![UT-035 · Prueba - panorama sin filtros - Mercado](capturas/ut-035-web-07.webp)

Prueba - Panorama no filtrado - Ficha tecnica - Resp1 - Mercado.

![UT-035 · Prueba - Panorama no filtrado - Ficha tecnica - Resp1 - Mercado](capturas/ut-035-web-08.webp)

Prueba - Panorama no filtrado - Ficha tecnica - Resp2 - Mercado.

![UT-035 · Prueba - Panorama no filtrado - Ficha tecnica - Resp2 - Mercado](capturas/ut-035-web-09.webp)

Prueba - Panorama no filtrado - Ficha tecnica - Resp4 - Mercado.

![UT-035 · Prueba - Panorama no filtrado - Ficha tecnica - Resp4 - Mercado](capturas/ut-035-web-10.webp)

Prueba - panorama filtrado - Libertad - Mercado.

![UT-035 · Prueba - panorama filtrado - Libertad - Mercado](capturas/ut-035-web-11.webp)

Prueba - panorama filtrado - Libertad - Ficha tecnica - Resp1 - Mercado.

![UT-035 · Prueba - panorama filtrado - Libertad - Ficha tecnica - Resp1 - Mercado](capturas/ut-035-web-12.webp)

Prueba - panorama filtrado - Libertad - Ficha tecnica - Resp2 - Mercado.

![UT-035 · Prueba - panorama filtrado - Libertad - Ficha tecnica - Resp2 - Mercado](capturas/ut-035-web-13.webp)

Panorama - con y sin filtro La Libertad -Comparación de caso Camioneta Pick Up - p1.

![UT-035 · Panorama - con y sin filtro La Libertad -Comparación de caso Camioneta Pick Up - p1](capturas/ut-035-web-14.webp)

Panorama - con y sin filtro La Libertad -Comparación de caso Camioneta Pick Up - p2.

![UT-035 · Panorama - con y sin filtro La Libertad -Comparación de caso Camioneta Pick Up - p2](capturas/ut-035-web-15.webp)

Panorama - con y sin filtro La Libertad -Comparación de caso Camioneta Pick Up - p3.

![UT-035 · Panorama - con y sin filtro La Libertad -Comparación de caso Camioneta Pick Up - p3](capturas/ut-035-web-16.webp)

Panorama - con y sin filtro La Libertad -Comparación de caso Camioneta Pick Up - p4.

![UT-035 · Panorama - con y sin filtro La Libertad -Comparación de caso Camioneta Pick Up - p4](capturas/ut-035-web-17.webp)

Panorama - UT-035 - Total sin Filtro - Mercado.

![UT-035 · Panorama - UT-035 - Total sin Filtro - Mercado](capturas/ut-035-web-18.webp)

Panorama - UT-035 - Busqueda con Filtro - Mercado.

![UT-035 · Panorama - UT-035 - Busqueda con Filtro - Mercado](capturas/ut-035-web-19.webp)

Panorama - UT-035 - Total con Filtro - La Libertad - Mercado.

![UT-035 · Panorama - UT-035 - Total con Filtro - La Libertad - Mercado](capturas/ut-035-web-20.webp)

Prueba - panorama filtrado - Libertad - Resp1 - Mercado.

![UT-035 · Prueba - panorama filtrado - Libertad - Resp1 - Mercado](capturas/ut-035-web-21.webp)

Prueba - panorama filtrado - Libertad - Resp2 - Mercado.

![UT-035 · Prueba - panorama filtrado - Libertad - Resp2 - Mercado](capturas/ut-035-web-22.webp)

Prueba - panorama filtrado - Libertad - Resp3 - Mercado.

![UT-035 · Prueba - panorama filtrado - Libertad - Resp3 - Mercado](capturas/ut-035-web-23.webp)

Prueba - panorama filtrado - Libertad - Resp4 - Mercado.

![UT-035 · Prueba - panorama filtrado - Libertad - Resp4 - Mercado](capturas/ut-035-web-24.webp)

Prueba - panorama filtrado - Libertad - Resp5 - Mercado.

![UT-035 · Prueba - panorama filtrado - Libertad - Resp5 - Mercado](capturas/ut-035-web-25.webp)

Prueba - Panorama no filtrado - Ficha tecnica - Resp3 - Mercado.

![UT-035 · Prueba - Panorama no filtrado - Ficha tecnica - Resp3 - Mercado](capturas/ut-035-web-26.webp)

Prueba - panorama sin filtros - Resp1 - Mercado.

![UT-035 · Prueba - panorama sin filtros - Resp1 - Mercado](capturas/ut-035-web-27.webp)

Prueba - panorama sin filtros - Resp2 - Mercado.

![UT-035 · Prueba - panorama sin filtros - Resp2 - Mercado](capturas/ut-035-web-28.webp)

Prueba - panorama sin filtros - Resp3 - Mercado.

![UT-035 · Prueba - panorama sin filtros - Resp3 - Mercado](capturas/ut-035-web-29.webp)

Prueba - panorama sin filtros - Resp4 - Mercado.

![UT-035 · Prueba - panorama sin filtros - Resp4 - Mercado](capturas/ut-035-web-30.webp)

Prueba - panorama sin filtros - Resp5 - Mercado.

![UT-035 · Prueba - panorama sin filtros - Resp5 - Mercado](capturas/ut-035-web-31.webp)

</details>

**Ejecución en PowerShell.**

Panorama - UT-035 - Total con y sin Filtro - Auto - Mercado.

![UT-035 · Panorama - UT-035 - Total con y sin Filtro - Auto - Mercado](capturas/ut-035-powershell-01.webp)

Prueba unit Individual-1.

![UT-035 · Prueba unit Individual-1](capturas/ut-035-powershell-02.webp)

<a name="ut-036"></a>

### UT-036 Invalid key does not use fallback

**Código.** [test_rn002.py#L49](../../../../../app/tests/test_rn002.py#L49-L60)
**Selector.** `app/tests/test_rn002.py::test_invalid_key_does_not_use_fallback`

1. **Preparación.** Simule un error 400 del modelo principal con un modelo de respaldo configurado.
2. **Ejecución.** Pida una respuesta JSON al modelo principal.
3. **Comprobación.** Se informa el código 400 y la llamada queda limitada al modelo principal.

**Resultado.** 1 caso aprobado.

**Ejecución en PowerShell.**

UT-036 - Resultado - Comportamiento ante una clave inválida.

![UT-036 · UT-036 - Resultado - Comportamiento ante una clave inválida](capturas/ut-036-powershell-01.webp)

<a name="ut-037"></a>

### UT-037 Retries and reports the code without fallback

**Código.** [test_rn002.py#L35](../../../../../app/tests/test_rn002.py#L35-L40)
**Selector.** `app/tests/test_rn002.py::test_retries_and_reports_the_code_without_fallback`

1. **Preparación.** Simule indisponibilidad 503 del modelo principal y desactive el respaldo.
2. **Ejecución.** Solicite una respuesta JSON y cuente las llamadas.
3. **Comprobación.** Los intentos coinciden con la configuración de reintentos más la llamada inicial. Se devuelve el error 503.

**Resultado.** 1 caso aprobado.

**Ejecución en PowerShell.**

UT-037 - Resultado - Reintento y código de error sin modelo alternativo.

![UT-037 · UT-037 - Resultado - Reintento y código de error sin modelo alternativo](capturas/ut-037-powershell-01.webp)

<a name="ut-038"></a>

### UT-038 Uses fallback model when primary is unavailable

**Código.** [test_rn002.py#L43](../../../../../app/tests/test_rn002.py#L43-L46)
**Selector.** `app/tests/test_rn002.py::test_uses_fallback_model_when_primary_is_unavailable`

1. **Preparación.** Use el modelo principal no disponible y configure un respaldo simulado que responda.
2. **Ejecución.** Solicite una respuesta JSON.
3. **Comprobación.** El resultado simulado se obtiene desde el modelo de respaldo.

**Resultado.** 1 caso aprobado.

**Ejecución en PowerShell.**

UT-038 - Resultado - Modelo alternativo cuando falla el principal.

![UT-038 · UT-038 - Resultado - Modelo alternativo cuando falla el principal](capturas/ut-038-powershell-01.webp)

<a name="ut-039"></a>

### UT-039 Grafico mensual conserva el pico y el mes seleccionado

**Código.** [test_servicios_unitarios.py#L88](../../../../scripts/pruebas/01_unitarias/pruebas/test_servicios_unitarios.py#L88-L97)
**Selector.** `metricas_y_pruebas/scripts/pruebas/01_unitarias/pruebas/test_servicios_unitarios.py::test_grafico_mensual_conserva_el_pico_y_el_mes_seleccionado`

1. **Preparación.** Prepare dos meses con 4 y 11 convocatorias, con enero seleccionado. Incluya una lista vacía.
2. **Ejecución.** Genere ambos gráficos y revise su geometría.
3. **Comprobación.** La lista vacía no genera gráfico. Febrero es el pico, enero sigue seleccionado y el área se cierra.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Panorama - UT-039 - Filtro Mensual - Seleccion - Junio - Mercado.

![UT-039 · Panorama - UT-039 - Filtro Mensual - Seleccion - Junio - Mercado](capturas/ut-039-web-01.webp)

Panorama - UT-039 - Filtro Mensual - Gráfico y Tabla - Junio- Mercado.

![UT-039 · Panorama - UT-039 - Filtro Mensual - Gráfico y Tabla - Junio- Mercado](capturas/ut-039-web-02.webp)

Panorama - UT-039 - Filtro Mensual - Tabla - Junio - Mercado.

![UT-039 · Panorama - UT-039 - Filtro Mensual - Tabla - Junio - Mercado](capturas/ut-039-web-03.webp)

<details>
<summary>Ver 3 capturas más de contexto</summary>

Panorama - UT-039 - Filtro Mensual - Seleccion - Septiembre - Mercado.

![UT-039 · Panorama - UT-039 - Filtro Mensual - Seleccion - Septiembre - Mercado](capturas/ut-039-web-04.webp)

Panorama - UT-039 - Filtro Mensual - Gráfico y Tabla - Septiembre- Mercado.

![UT-039 · Panorama - UT-039 - Filtro Mensual - Gráfico y Tabla - Septiembre- Mercado](capturas/ut-039-web-05.webp)

Panorama - UT-039 - Filtro Mensual - Tabla - Septiembre - Mercado.

![UT-039 · Panorama - UT-039 - Filtro Mensual - Tabla - Septiembre - Mercado](capturas/ut-039-web-06.webp)

</details>

**Ejecución en PowerShell.**

Panorama - UT-039 - Filtro Mensual - Gráfico y Tabla - Auto - Mercado.

![UT-039 · Panorama - UT-039 - Filtro Mensual - Gráfico y Tabla - Auto - Mercado](capturas/ut-039-powershell-01.webp)
