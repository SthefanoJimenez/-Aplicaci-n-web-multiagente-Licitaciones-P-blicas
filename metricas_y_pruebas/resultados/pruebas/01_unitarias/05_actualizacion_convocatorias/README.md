# Pruebas unitarias de Actualización de convocatorias

Las capturas se muestran junto a cada ficha. La pantalla de la aplicación ilustra el recorrido y el registro de pytest acredita la ejecución de la prueba. [Ir a las fichas](#fichas-por-función-de-prueba) · [Ver la galería del módulo](galeria.md).

**Responsable.** Arturo Díaz Pretell, grupo 16, Taller Integrador I.

## Descripción del caso de prueba

**Escenario.** Unión de publicaciones, vigencia, prioridad de lectura, recuperación de hechos y análisis de requisitos de las bases.

**Casos de uso.** UC-16 y UC-17.

**Datos de entrada y entorno.** Usa publicaciones y textos sintéticos con fecha de corte fija. Las consultas a servicios externos se sustituyen por datos de prueba. Python 3.12.16 y pytest 9.1.1. El ejecutor prepara SQLite temporal.

## Procedimiento de reproducción

1. Siga la [preparación del entorno](../README.md#preparación-y-ejecución) y permanezca en la raíz del proyecto.
2. Ejecute el comando del módulo.

```powershell
python metricas_y_pruebas/scripts/pruebas/01_unitarias/probar_cambios_local.py '@metricas_y_pruebas/resultados/pruebas/01_unitarias/05_actualizacion_convocatorias/seleccion.txt' -vv --color=no
```

3. Compruebe los estados y el resumen de la consola. Para una prueba individual, use el selector de su ficha en lugar del archivo de selección. Las variantes se detallan en la matriz de resultados.

## Resultados entregados

El 13 de diciembre de 2026 pasaron 59 casos, con 0 subpruebas y sin fallos ni omisiones. La ejecución independiente duró 13.74 s.

[Selección](seleccion.txt) · [Matriz de resultados](casos.csv) · [Salida de pytest](salida.txt) · [JUnit](resultado.xml).

## Evidencia de la ejecución del módulo

Extracto del registro de pytest del 16 de diciembre de 2026.

![Ejecución consolidada de Actualización de convocatorias](pytest-05-actualizacion-convocatorias.png)

## Fichas por función de prueba

| Caso | Código | Casos aprobados |
| --- | --- | ---: |
| [UT-134](#ut-134) | [test_categorias_servicios_obras.py#L32](../../../../../app/tests/test_categorias_servicios_obras.py#L32-L33) | 7 |
| [UT-135](#ut-135) | [test_en007.py#L118](../../../../../app/tests/test_en007.py#L118-L122) | 1 |
| [UT-136](#ut-136) | [test_en007.py#L125](../../../../../app/tests/test_en007.py#L125-L142) | 1 |
| [UT-137](#ut-137) | [test_en007.py#L103](../../../../../app/tests/test_en007.py#L103-L115) | 1 |
| [UT-138](#ut-138) | [test_en011.py#L89](../../../../../app/tests/test_en011.py#L89-L95) | 1 |
| [UT-139](#ut-139) | [test_en012.py#L162](../../../../../app/tests/test_en012.py#L162-L171) | 1 |
| [UT-140](#ut-140) | [test_en012.py#L477](../../../../../app/tests/test_en012.py#L477-L486) | 1 |
| [UT-141](#ut-141) | [test_en012.py#L129](../../../../../app/tests/test_en012.py#L129-L135) | 1 |
| [UT-142](#ut-142) | [test_en012.py#L464](../../../../../app/tests/test_en012.py#L464-L474) | 1 |
| [UT-143](#ut-143) | [test_en012.py#L360](../../../../../app/tests/test_en012.py#L360-L365) | 1 |
| [UT-144](#ut-144) | [test_en012.py#L368](../../../../../app/tests/test_en012.py#L368-L374) | 1 |
| [UT-145](#ut-145) | [test_en012.py#L156](../../../../../app/tests/test_en012.py#L156-L159) | 1 |
| [UT-146](#ut-146) | [test_en012.py#L138](../../../../../app/tests/test_en012.py#L138-L145) | 1 |
| [UT-147](#ut-147) | [test_extraccion_texto_pdf.py#L39](../../../../../app/tests/test_extraccion_texto_pdf.py#L39-L44) | 1 |
| [UT-148](#ut-148) | [test_extraccion_texto_pdf.py#L29](../../../../../app/tests/test_extraccion_texto_pdf.py#L29-L36) | 1 |
| [UT-149](#ut-149) | [test_extraccion_texto_pdf.py#L47](../../../../../app/tests/test_extraccion_texto_pdf.py#L47-L56) | 1 |
| [UT-150](#ut-150) | [test_extraccion_texto_pdf.py#L23](../../../../../app/tests/test_extraccion_texto_pdf.py#L23-L26) | 1 |
| [UT-151](#ut-151) | [test_lectura_paralela.py#L180](../../../../../app/tests/test_lectura_paralela.py#L180-L187) | 1 |
| [UT-152](#ut-152) | [test_lectura_paralela.py#L209](../../../../../app/tests/test_lectura_paralela.py#L209-L211) | 1 |
| [UT-153](#ut-153) | [test_lectura_paralela.py#L190](../../../../../app/tests/test_lectura_paralela.py#L190-L206) | 1 |
| [UT-154](#ut-154) | [test_lectura_por_demanda.py#L163](../../../../../app/tests/test_lectura_por_demanda.py#L163-L171) | 1 |
| [UT-155](#ut-155) | [test_lectura_por_demanda.py#L159](../../../../../app/tests/test_lectura_por_demanda.py#L159-L160) | 3 |
| [UT-156](#ut-156) | [test_lectura_por_demanda.py#L218](../../../../../app/tests/test_lectura_por_demanda.py#L218-L233) | 1 |
| [UT-157](#ut-157) | [test_lectura_por_demanda.py#L174](../../../../../app/tests/test_lectura_por_demanda.py#L174-L180) | 1 |
| [UT-158](#ut-158) | [test_lectura_por_demanda.py#L209](../../../../../app/tests/test_lectura_por_demanda.py#L209-L215) | 1 |
| [UT-159](#ut-159) | [test_lectura_por_demanda.py#L150](../../../../../app/tests/test_lectura_por_demanda.py#L150-L151) | 5 |
| [UT-160](#ut-160) | [test_motor_ingesta.py#L56](../../../../../app/tests/test_motor_ingesta.py#L56-L64) | 1 |
| [UT-161](#ut-161) | [test_ocr_gemini.py#L88](../../../../../app/tests/test_ocr_gemini.py#L88-L91) | 4 |
| [UT-162](#ut-162) | [test_ocr_gemini.py#L46](../../../../../app/tests/test_ocr_gemini.py#L46-L56) | 1 |
| [UT-163](#ut-163) | [test_ocr_gemini.py#L237](../../../../../app/tests/test_ocr_gemini.py#L237-L242) | 1 |
| [UT-164](#ut-164) | [test_ocr_gemini.py#L40](../../../../../app/tests/test_ocr_gemini.py#L40-L43) | 1 |
| [UT-165](#ut-165) | [test_requisitos.py#L102](../../../../../app/tests/test_requisitos.py#L102-L105) | 1 |
| [UT-166](#ut-166) | [test_requisitos.py#L78](../../../../../app/tests/test_requisitos.py#L78-L86) | 1 |
| [UT-167](#ut-167) | [test_requisitos.py#L49](../../../../../app/tests/test_requisitos.py#L49-L62) | 1 |
| [UT-168](#ut-168) | [test_requisitos.py#L65](../../../../../app/tests/test_requisitos.py#L65-L75) | 1 |
| [UT-169](#ut-169) | [test_requisitos.py#L43](../../../../../app/tests/test_requisitos.py#L43-L46) | 1 |
| [UT-170](#ut-170) | [test_requisitos.py#L89](../../../../../app/tests/test_requisitos.py#L89-L99) | 1 |
| [UT-171](#ut-171) | [test_requisitos.py#L108](../../../../../app/tests/test_requisitos.py#L108-L116) | 1 |
| [UT-172](#ut-172) | [test_requisitos_analizados.py#L79](../../../../../app/tests/test_requisitos_analizados.py#L79-L82) | 1 |
| [UT-173](#ut-173) | [test_requisitos_analizados.py#L85](../../../../../app/tests/test_requisitos_analizados.py#L85-L89) | 1 |
| [UT-174](#ut-174) | [test_requisitos_analizados.py#L72](../../../../../app/tests/test_requisitos_analizados.py#L72-L76) | 1 |
| [UT-175](#ut-175) | [test_requisitos_analizados.py#L61](../../../../../app/tests/test_requisitos_analizados.py#L61-L69) | 1 |
| [UT-176](#ut-176) | [test_requisitos_analizados.py#L92](../../../../../app/tests/test_requisitos_analizados.py#L92-L99) | 1 |
| [UT-177](#ut-177) | [test_servicios_unitarios.py#L34](../../../../scripts/pruebas/01_unitarias/pruebas/test_servicios_unitarios.py#L34-L43) | 1 |

<a name="ut-134"></a>

### UT-134 Categoria de la fuente

**Código.** [test_categorias_servicios_obras.py#L32](../../../../../app/tests/test_categorias_servicios_obras.py#L32-L33)
**Selector.** `app/tests/test_categorias_servicios_obras.py::test_categoria_de_la_fuente`

1. **Preparación.** Prepare siete clases de la fuente OCDS, en inglés y español, incluida consultoría, un valor ausente y uno desconocido.
2. **Ejecución.** Normalice la categoría de cada fila.
3. **Comprobación.** Se devuelve bienes, servicios u obras según corresponda. Las entradas sin categoría válida quedan ausentes.

**Resultado.** 7 casos aprobados.

**Contexto visual en la web.** El listado de convocatorias muestra la fecha de actualización y la fuente OECE.

![UT-134 · Pantalla del recorrido asociado](capturas/ut-160-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-134 · Extracto del resultado de pytest](capturas/ut-134-resultado-pytest.webp)

<a name="ut-135"></a>

### UT-135 Merges releases of the same process keeping the latest

**Código.** [test_en007.py#L118](../../../../../app/tests/test_en007.py#L118-L122)
**Selector.** `app/tests/test_en007.py::test_merges_releases_of_the_same_process_keeping_the_latest`

1. **Preparación.** Cree dos publicaciones con el mismo identificador OCDS, fechadas el 1 y el 5 de octubre.
2. **Ejecución.** Combine las publicaciones de una entrega aunque el orden de entrada esté invertido.
3. **Comprobación.** Queda una sola convocatoria con el título de la publicación más reciente.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El listado de convocatorias muestra la fecha de actualización y la fuente OECE.

![UT-135 · Pantalla del recorrido asociado](capturas/ut-160-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-135 · Extracto del resultado de pytest](capturas/ut-135-resultado-pytest.webp)

<a name="ut-136"></a>

### UT-136 Open rule rubro and bases priority

**Código.** [test_en007.py#L125](../../../../../app/tests/test_en007.py#L125-L142)
**Selector.** `app/tests/test_en007.py::test_open_rule_rubro_and_bases_priority`

1. **Preparación.** Prepare convocatorias de prueba con diversos estados de ítem, rubro 1510, valor cero y bases administrativas e integradas.
2. **Ejecución.** Normalice la convocatoria y aplique las reglas de vigencia y de selección de bases.
3. **Comprobación.** Se conserva el rubro correcto, se prefiere la base integrada y el proceso mixto con un ítem convocado sigue vigente. El valor no publicado queda ausente.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El listado de convocatorias muestra la fecha de actualización y la fuente OECE.

![UT-136 · Pantalla del recorrido asociado](capturas/ut-160-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-136 · Extracto del resultado de pytest](capturas/ut-136-resultado-pytest.webp)

<a name="ut-137"></a>

### UT-137 Reads zip gzip and jsonl

**Código.** [test_en007.py#L103](../../../../../app/tests/test_en007.py#L103-L115)
**Selector.** `app/tests/test_en007.py::test_reads_zip_gzip_and_jsonl`

1. **Preparación.** Genere archivos OCDS en JSON, GZIP y ZIP con JSONL. Incluya un ZIP dañado.
2. **Ejecución.** Lea los cuatro archivos con el lector de la fuente.
3. **Comprobación.** Los válidos entregan una, una y dos publicaciones, respectivamente. El dañado provoca SourceError.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El listado de convocatorias muestra la fecha de actualización y la fuente OECE.

![UT-137 · Pantalla del recorrido asociado](capturas/ut-160-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-137 · Extracto del resultado de pytest](capturas/ut-137-resultado-pytest.webp)

<a name="ut-138"></a>

### UT-138 Rubro codes are normalized and invalid ones rejected

**Código.** [test_en011.py#L89](../../../../../app/tests/test_en011.py#L89-L95)
**Selector.** `app/tests/test_en011.py::test_rubro_codes_are_normalized_and_invalid_ones_rejected`

1. **Preparación.** Prepare códigos de familia o ítem válidos con separadores y cuatro cadenas inválidas.
2. **Ejecución.** Normalice cada código de rubro.
3. **Comprobación.** Los válidos llegan a la familia 3011. Los inválidos provocan InvalidRubro.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El listado de convocatorias muestra la fecha de actualización y la fuente OECE.

![UT-138 · Pantalla del recorrido asociado](capturas/ut-160-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-138 · Extracto del resultado de pytest](capturas/ut-138-resultado-pytest.webp)

<a name="ut-139"></a>

### UT-139 Chunks overlap and carry their page

**Código.** [test_en012.py#L162](../../../../../app/tests/test_en012.py#L162-L171)
**Selector.** `app/tests/test_en012.py::test_chunks_overlap_and_carry_their_page`

1. **Preparación.** Prepare una sección de requisitos repartida entre las páginas 7 y 8.
2. **Ejecución.** Divida el texto en fragmentos con solapamiento.
3. **Comprobación.** Se respetan el tamaño máximo y las páginas de origen. Se conservan nombres y montos al unir las piezas.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-139 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-139 · Extracto del resultado de pytest](capturas/ut-139-resultado-pytest.webp)

<a name="ut-140"></a>

### UT-140 Explain says why each line was discarded

**Código.** [test_en012.py#L477](../../../../../app/tests/test_en012.py#L477-L486)
**Selector.** `app/tests/test_en012.py::test_explain_says_why_each_line_was_discarded`

1. **Preparación.** Prepare un Word con una entrada de índice, una mención dentro de un párrafo, un título distinto y una sección breve.
2. **Ejecución.** Ejecute el diagnóstico de lectura con OCR desactivado.
3. **Comprobación.** Se explica por qué se descarta cada coincidencia y se ordena primero el caso más útil.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-140 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-140 · Extracto del resultado de pytest](capturas/ut-140-resultado-pytest.webp)

<a name="ut-141"></a>

### UT-141 Finds the heading section and skips mentions and index lines

**Código.** [test_en012.py#L129](../../../../../app/tests/test_en012.py#L129-L135)
**Selector.** `app/tests/test_en012.py::test_finds_the_heading_section_and_skips_mentions_and_index_lines`

1. **Preparación.** Genere un Word con una entrada de índice, menciones y una sección real de requisitos.
2. **Ejecución.** Ejecute el lector de bases sobre el archivo de prueba con OCR desactivado.
3. **Comprobación.** Se extrae la sección real con el monto de facturación, sin copiar el índice. El Word queda sin número de página.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-141 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-141 · Extracto del resultado de pytest](capturas/ut-141-resultado-pytest.webp)

<a name="ut-142"></a>

### UT-142 Habilitaciones heading of reverse auctions

**Código.** [test_en012.py#L464](../../../../../app/tests/test_en012.py#L464-L474)
**Selector.** `app/tests/test_en012.py::test_habilitaciones_heading_of_reverse_auctions`

1. **Preparación.** Genere bases con «Habilitaciones» seguidas de garantía comercial. Prepare una versión que también contiene requisitos de calificación y texto con ruido de OCR.
2. **Ejecución.** Lea ambas versiones y ejecute la limpieza de OCR.
3. **Comprobación.** Se recorta al siguiente numeral, se prioriza requisitos de calificación si existe y se retira el ruido de OCR previsto.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-142 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-142 · Extracto del resultado de pytest](capturas/ut-142-resultado-pytest.webp)

<a name="ut-143"></a>

### UT-143 Heading with propuesta de prefix is recognized

**Código.** [test_en012.py#L360](../../../../../app/tests/test_en012.py#L360-L365)
**Selector.** `app/tests/test_en012.py::test_heading_with_propuesta_de_prefix_is_recognized`

1. **Preparación.** Cree un Word cuyo encabezado empieza con «Propuesta de requisitos de calificación».
2. **Ejecución.** Lea la sección sin activar OCR.
3. **Comprobación.** El encabezado se reconoce y aparece el monto facturado acumulado.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-143 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-143 · Extracto del resultado de pytest](capturas/ut-143-resultado-pytest.webp)

<a name="ut-144"></a>

### UT-144 Ocr numbering with comma is recognized

**Código.** [test_en012.py#L368](../../../../../app/tests/test_en012.py#L368-L374)
**Selector.** `app/tests/test_en012.py::test_ocr_numbering_with_comma_is_recognized`

1. **Preparación.** Cree un PDF con el encabezado en página 3 y numeración con comas, como «10,» y «10,1».
2. **Ejecución.** Lea las bases con el motor de texto.
3. **Comprobación.** Se extrae la sección desde la página 3 y se conserva su monto.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-144 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-144 · Extracto del resultado de pytest](capturas/ut-144-resultado-pytest.webp)

<a name="ut-145"></a>

### UT-145 Opens pdfs inside a zip

**Código.** [test_en012.py#L156](../../../../../app/tests/test_en012.py#L156-L159)
**Selector.** `app/tests/test_en012.py::test_opens_pdfs_inside_a_zip`

1. **Preparación.** Genere un ZIP con un PDF de anexos y otro con bases integradas.
2. **Ejecución.** Abra el ZIP con el lector de bases.
3. **Comprobación.** Se extrae la sección desde bases integradas.pdf.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-145 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-145 · Extracto del resultado de pytest](capturas/ut-145-resultado-pytest.webp)

<a name="ut-146"></a>

### UT-146 Pdf section keeps the page of each part

**Código.** [test_en012.py#L138](../../../../../app/tests/test_en012.py#L138-L145)
**Selector.** `app/tests/test_en012.py::test_pdf_section_keeps_the_page_of_each_part`

1. **Preparación.** Genere un PDF cuya sección se inicia en la página 3 y cuyo Personal clave empieza en la 4.
2. **Ejecución.** Extraiga el texto y consulte la página que corresponde a cada posición.
3. **Comprobación.** El inicio conserva la página 3 y Personal clave conserva la 4.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Requisitos extraídos con páginas.

![UT-146 · Requisitos extraídos con páginas](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-146 · Extracto del resultado de pytest](capturas/ut-146-resultado-pytest.webp)

<a name="ut-147"></a>

### UT-147 Se prefiere pdftotext y una pagina vacia queda con pypdf

**Código.** [test_extraccion_texto_pdf.py#L39](../../../../../app/tests/test_extraccion_texto_pdf.py#L39-L44)
**Selector.** `app/tests/test_extraccion_texto_pdf.py::test_se_prefiere_pdftotext_y_una_pagina_vacia_queda_con_pypdf`

1. **Preparación.** Genere un PDF de dos páginas y simule que pdftotext devuelve texto en la primera y deja vacía la segunda.
2. **Ejecución.** Extraiga ambas páginas.
3. **Comprobación.** La primera usa la salida simulada de Poppler y la segunda usa el texto de pypdf.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-147 · Extracto del resultado de pytest](capturas/ut-147-resultado-pytest.webp)

<a name="ut-148"></a>

### UT-148 Si pdftotext da otro numero de paginas se usa pypdf

**Código.** [test_extraccion_texto_pdf.py#L29](../../../../../app/tests/test_extraccion_texto_pdf.py#L29-L36)
**Selector.** `app/tests/test_extraccion_texto_pdf.py::test_si_pdftotext_da_otro_numero_de_paginas_se_usa_pypdf`

1. **Preparación.** Simule que pdftotext termina correctamente con una página cuando se esperan dos.
2. **Ejecución.** Ejecute el lector de Poppler con el conteo esperado.
3. **Comprobación.** La salida incoherente se descarta, de modo que puede usarse el lector alternativo.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-148 · Extracto del resultado de pytest](capturas/ut-148-resultado-pytest.webp)

<a name="ut-149"></a>

### UT-149 Si pdftotext falla se usa pypdf

**Código.** [test_extraccion_texto_pdf.py#L47](../../../../../app/tests/test_extraccion_texto_pdf.py#L47-L56)
**Selector.** `app/tests/test_extraccion_texto_pdf.py::test_si_pdftotext_falla_se_usa_pypdf`

1. **Preparación.** Simule que el proceso pdftotext falla y genere un PDF de una página.
2. **Ejecución.** Compruebe primero la salida de Poppler y luego lea el PDF completo.
3. **Comprobación.** Poppler queda sin resultado y pypdf recupera «Hola mundo».

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-149 · Extracto del resultado de pytest](capturas/ut-149-resultado-pytest.webp)

<a name="ut-150"></a>

### UT-150 Sin poppler se usa pypdf

**Código.** [test_extraccion_texto_pdf.py#L23](../../../../../app/tests/test_extraccion_texto_pdf.py#L23-L26)
**Selector.** `app/tests/test_extraccion_texto_pdf.py::test_sin_poppler_se_usa_pypdf`

1. **Preparación.** Genere un PDF de dos páginas y simule que Poppler no está instalado.
2. **Ejecución.** Extraiga cada página con el lector de PDF.
3. **Comprobación.** Pypdf recupera ambos textos y ninguna página se marca como imagen grande.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-150 · Extracto del resultado de pytest](capturas/ut-150-resultado-pytest.webp)

<a name="ut-151"></a>

### UT-151 Con un 429 el tope baja a lo que gemini acepto y luego sube

**Código.** [test_lectura_paralela.py#L180](../../../../../app/tests/test_lectura_paralela.py#L180-L187)
**Selector.** `app/tests/test_lectura_paralela.py::test_con_un_429_el_tope_baja_a_lo_que_gemini_acepto_y_luego_sube`

1. **Preparación.** Prepare un regulador local sin tope y registre 50 fragmentos en su ventana.
2. **Ejecución.** Simule dos avisos 429 del mismo periodo y después una operación correcta.
3. **Comprobación.** El tope baja a 40, el aviso repetido no lo reduce de nuevo y el siguiente éxito lo sube a 41.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-151 · Extracto del resultado de pytest](capturas/ut-151-resultado-pytest.webp)

<a name="ut-152"></a>

### UT-152 El tope inicial se puede fijar en el env

**Código.** [test_lectura_paralela.py#L209](../../../../../app/tests/test_lectura_paralela.py#L209-L211)
**Selector.** `app/tests/test_lectura_paralela.py::test_el_tope_inicial_se_puede_fijar_en_el_env`

1. **Preparación.** Configure temporalmente un límite de 90 vectores por minuto.
2. **Ejecución.** Cree un regulador de solicitudes con la configuración por defecto.
3. **Comprobación.** El regulador inicia con el límite configurado de 90.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-152 · Extracto del resultado de pytest](capturas/ut-152-resultado-pytest.webp)

<a name="ut-153"></a>

### UT-153 El tope por minuto se respeta entre todos los hilos

**Código.** [test_lectura_paralela.py#L190](../../../../../app/tests/test_lectura_paralela.py#L190-L206)
**Selector.** `app/tests/test_lectura_paralela.py::test_el_tope_por_minuto_se_respeta_entre_todos_los_hilos`

1. **Preparación.** Configure un límite compartido de seis fragmentos y una ventana de 0,3 s. Prepare cuatro hilos de tres fragmentos cada uno.
2. **Ejecución.** Ejecute los hilos y ordene sus tiempos de admisión.
3. **Comprobación.** Dos hilos entran en la ventana inicial. El tercero y el cuarto esperan a que se libere disponibilidad.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-153 · Extracto del resultado de pytest](capturas/ut-153-resultado-pytest.webp)

<a name="ut-154"></a>

### UT-154 Anexo dentro de la seccion no la corta

**Código.** [test_lectura_por_demanda.py#L163](../../../../../app/tests/test_lectura_por_demanda.py#L163-L171)
**Selector.** `app/tests/test_lectura_por_demanda.py::test_anexo_dentro_de_la_seccion_no_la_corta`

1. **Preparación.** Prepare una sección que cita un anexo en el cuerpo y termina con un capítulo posterior. Varíe los títulos de cierre.
2. **Ejecución.** Delimite el inicio y el fin de la sección de requisitos.
3. **Comprobación.** La cita interna no corta la sección. Los encabezados de cierre quedan fuera del recorte.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-154 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-154 · Extracto del resultado de pytest](capturas/ut-154-resultado-pytest.webp)

<a name="ut-155"></a>

### UT-155 Las menciones en un parrafo siguen sin ser titulo

**Código.** [test_lectura_por_demanda.py#L159](../../../../../app/tests/test_lectura_por_demanda.py#L159-L160)
**Selector.** `app/tests/test_lectura_por_demanda.py::test_las_menciones_en_un_parrafo_siguen_sin_ser_titulo`

1. **Preparación.** Prepare tres frases que mencionan requisitos de calificación dentro de un párrafo.
2. **Ejecución.** Evalúe el diagnóstico de encabezado para cada frase.
3. **Comprobación.** Las tres se clasifican como menciones.

**Resultado.** 3 casos aprobados.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-155 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-155 · Extracto del resultado de pytest](capturas/ut-155-resultado-pytest.webp)

<a name="ut-156"></a>

### UT-156 Seccion breve que termina en el capitulo siguiente se usa

**Código.** [test_lectura_por_demanda.py#L218](../../../../../app/tests/test_lectura_por_demanda.py#L218-L233)
**Selector.** `app/tests/test_lectura_por_demanda.py::test_seccion_breve_que_termina_en_el_capitulo_siguiente_se_usa`

1. **Preparación.** Prepare una sección breve con texto sanitario, cierre por capítulo y una segunda sección más extensa como variante.
2. **Ejecución.** Clasifique y seleccione la mejor sección en cada caso. Repita sin encabezado de cierre.
3. **Comprobación.** Se admite la breve con cierre, se prioriza la extensa si existe y sin cierre la breve queda clasificada como corta.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-156 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-156 · Extracto del resultado de pytest](capturas/ut-156-resultado-pytest.webp)

<a name="ut-157"></a>

### UT-157 Tildes de un word antiguo

**Código.** [test_lectura_por_demanda.py#L174](../../../../../app/tests/test_lectura_por_demanda.py#L174-L180)
**Selector.** `app/tests/test_lectura_por_demanda.py::test_tildes_de_un_word_antiguo`

1. **Preparación.** Prepare texto de un Word antiguo con tildes y comillas dañadas y otro texto correcto.
2. **Ejecución.** Aplique la corrección de codificación a ambos.
3. **Comprobación.** El primer texto recupera sus caracteres. El segundo conserva su escritura.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-157 · Extracto del resultado de pytest](capturas/ut-157-resultado-pytest.webp)

<a name="ut-158"></a>

### UT-158 Tildes mezcladas se corrigen solo en las palabras danadas

**Código.** [test_lectura_por_demanda.py#L209](../../../../../app/tests/test_lectura_por_demanda.py#L209-L215)
**Selector.** `app/tests/test_lectura_por_demanda.py::test_tildes_mezcladas_se_corrigen_solo_en_las_palabras_danadas`

1. **Preparación.** Prepare un texto que combina palabras correctas y dañadas, incluidas mayúsculas y comillas.
2. **Ejecución.** Corrija la codificación de manera selectiva.
3. **Comprobación.** Solo se modifican los caracteres dañados y se conservan las palabras y signos que estaban correctos.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-158 · Extracto del resultado de pytest](capturas/ut-158-resultado-pytest.webp)

<a name="ut-159"></a>

### UT-159 Titulos reales se reconocen

**Código.** [test_lectura_por_demanda.py#L150](../../../../../app/tests/test_lectura_por_demanda.py#L150-L151)
**Selector.** `app/tests/test_lectura_por_demanda.py::test_titulos_reales_se_reconocen`

1. **Preparación.** Prepare cinco variantes reales de títulos de calificación, con singular, numeración y ruido de OCR.
2. **Ejecución.** Clasifique cada línea como posible encabezado junto a un cuerpo de prueba.
3. **Comprobación.** Las cinco se reconocen como secciones de calificación.

**Resultado.** 5 casos aprobados.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-159 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-159 · Extracto del resultado de pytest](capturas/ut-159-resultado-pytest.webp)

<a name="ut-160"></a>

### UT-160 Origin comes from the scheduled task then github then local

**Código.** [test_motor_ingesta.py#L56](../../../../../app/tests/test_motor_ingesta.py#L56-L64)
**Selector.** `app/tests/test_motor_ingesta.py::test_origin_comes_from_the_scheduled_task_then_github_then_local`

1. **Preparación.** Retire las marcas de origen del entorno de prueba. Prepare luego un evento de GitHub y después una tarea programada.
2. **Ejecución.** Consulte el origen de la ingesta en las tres configuraciones.
3. **Comprobación.** Se obtiene local, evento de GitHub y tarea programada, que tiene prioridad sobre el evento.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

#### Cronograma consultado en la ficha pública del SEACE

**Fecha de la evidencia.** 28 de noviembre de 2026.

Consultar la ficha de selección SIE-SIE-31-2026-MPA-1. Abrir el cronograma y leer la fila de registro y presentación de propuestas. El recuadro señala las etapas de la fuente. El periodo marcado termina el 20/11/2026 a las 23:59. Sirve como referencia documental para las reglas de fechas e ingesta.

![Cronograma consultado en la ficha pública del SEACE](capturas/cronograma-fuente-seace.png)

Actualización - LicitaFácil - Fecha de actualización OECE.

![UT-160 · Actualización - LicitaFácil - Fecha de actualización OECE](capturas/ut-160-web-01.webp)

Actualización - Cronograma de la fuente oficial SEACE.

![UT-160 · Actualización - Cronograma de la fuente oficial SEACE](capturas/ut-160-web-02.webp)

Cómo preparamos los datos.

![UT-160 · Cómo preparamos los datos](capturas/ut-160-web-03.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-160 · Extracto del resultado de pytest](capturas/ut-160-resultado-pytest.webp)

<a name="ut-161"></a>

### UT-161 Cuando se usa gemini

**Código.** [test_ocr_gemini.py#L88](../../../../../app/tests/test_ocr_gemini.py#L88-L91)
**Selector.** `app/tests/test_ocr_gemini.py::test_cuando_se_usa_gemini`

1. **Preparación.** Pruebe modo automático con y sin clave de prueba, Gemini explícito sin clave y Tesseract con clave de prueba.
2. **Ejecución.** Consulte si el OCR de Gemini está habilitado en cada variante.
3. **Comprobación.** Se habilita en automático con clave y en modo Gemini explícito. Los otros casos lo dejan deshabilitado.

**Resultado.** 4 casos aprobados.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-161 · Extracto del resultado de pytest](capturas/ut-161-resultado-pytest.webp)

<a name="ut-162"></a>

### UT-162 Envia las paginas escaneadas en grupos y suma los tokens

**Código.** [test_ocr_gemini.py#L46](../../../../../app/tests/test_ocr_gemini.py#L46-L56)
**Selector.** `app/tests/test_ocr_gemini.py::test_envia_las_paginas_escaneadas_en_grupos_y_suma_los_tokens`

1. **Preparación.** Prepare un PDF escaneado de seis páginas, cinco índices elegidos y lotes máximos de dos. Simule el transcriptor.
2. **Ejecución.** Transcriba las páginas y registre lotes y tokens.
3. **Comprobación.** Se procesan los grupos [1, 3], [4, 6] y [5], se conservan sus textos y se suman 300 tokens.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-162 · Extracto del resultado de pytest](capturas/ut-162-resultado-pytest.webp)

<a name="ut-163"></a>

### UT-163 Que errores son de cuota agotada

**Código.** [test_ocr_gemini.py#L237](../../../../../app/tests/test_ocr_gemini.py#L237-L242)
**Selector.** `app/tests/test_ocr_gemini.py::test_que_errores_son_de_cuota_agotada`

1. **Preparación.** Prepare errores simulados de pago, cuota diaria, presupuesto mensual, límite por minuto e indisponibilidad.
2. **Ejecución.** Clasifique cuáles corresponden a cuota agotada.
3. **Comprobación.** Se reconocen pago y límites de consumo permanentes. Se distinguen el límite por minuto y el error 503.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-163 · Extracto del resultado de pytest](capturas/ut-163-resultado-pytest.webp)

<a name="ut-164"></a>

### UT-164 Separa la respuesta por pagina

**Código.** [test_ocr_gemini.py#L40](../../../../../app/tests/test_ocr_gemini.py#L40-L43)
**Selector.** `app/tests/test_ocr_gemini.py::test_separa_la_respuesta_por_pagina`

1. **Preparación.** Prepare una respuesta de OCR con marcas para páginas 3, 7 y 99. Solicite conservar solo 3 y 7.
2. **Ejecución.** Separe la respuesta por marcas de página.
3. **Comprobación.** Se devuelven los textos de 3 y 7 y se ignora la 99.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-164 · Extracto del resultado de pytest](capturas/ut-164-resultado-pytest.webp)

<a name="ut-165"></a>

### UT-165 A last page with real requirements is kept

**Código.** [test_requisitos.py#L102](../../../../../app/tests/test_requisitos.py#L102-L105)
**Selector.** `app/tests/test_requisitos.py::test_a_last_page_with_real_requirements_is_kept`

1. **Preparación.** Prepare dos fragmentos de las páginas 12 y 13, con un requisito real en la última.
2. **Ejecución.** Una los fragmentos para mostrar los requisitos.
3. **Comprobación.** Se conservan las dos páginas, incluida la última con contenido válido.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-165 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-165 · Extracto del resultado de pytest](capturas/ut-165-resultado-pytest.webp)

<a name="ut-166"></a>

### UT-166 Headings are marked and page footers and repeated headers removed

**Código.** [test_requisitos.py#L78](../../../../../app/tests/test_requisitos.py#L78-L86)
**Selector.** `app/tests/test_requisitos.py::test_headings_are_marked_and_page_footers_and_repeated_headers_removed`

1. **Preparación.** Prepare dos páginas con encabezado repetido, pie de página y títulos de secciones diferentes.
2. **Ejecución.** Una los fragmentos y clasifique sus segmentos.
3. **Comprobación.** Se eliminan encabezados y pies, y se preservan los títulos y textos de requisitos.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-166 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-166 · Extracto del resultado de pytest](capturas/ut-166-resultado-pytest.webp)

<a name="ut-167"></a>

### UT-167 Merging the stored chunks gives back the section without repeating text

**Código.** [test_requisitos.py#L49](../../../../../app/tests/test_requisitos.py#L49-L62)
**Selector.** `app/tests/test_requisitos.py::test_merging_the_stored_chunks_gives_back_the_section_without_repeating_text`

1. **Preparación.** Prepare un texto continuo de requisitos partido entre las páginas 12 y 13.
2. **Ejecución.** Divídalo en fragmentos y recombine los fragmentos guardados.
3. **Comprobación.** El texto reconstruido coincide sin pérdidas ni repeticiones. Se conserva el límite correcto entre páginas.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-167 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-167 · Extracto del resultado de pytest](capturas/ut-167-resultado-pytest.webp)

<a name="ut-168"></a>

### UT-168 No chunk adds text from two pages

**Código.** [test_requisitos.py#L65](../../../../../app/tests/test_requisitos.py#L65-L75)
**Selector.** `app/tests/test_requisitos.py::test_no_chunk_adds_text_from_two_pages`

1. **Preparación.** Genere 120 líneas numeradas y marque el cambio de página cada 25 líneas.
2. **Ejecución.** Divida el texto y retire el prefijo compartido al revisar cada fragmento.
3. **Comprobación.** La primera y última línea nuevas pertenecen a la página asignada al fragmento.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-168 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-168 · Extracto del resultado de pytest](capturas/ut-168-resultado-pytest.webp)

<a name="ut-169"></a>

### UT-169 Overlap finds the repeated text between two chunks

**Código.** [test_requisitos.py#L43](../../../../../app/tests/test_requisitos.py#L43-L46)
**Selector.** `app/tests/test_requisitos.py::test_overlap_finds_the_repeated_text_between_two_chunks`

1. **Preparación.** Prepare tres pares de fragmentos con un solapamiento largo, ninguno y uno demasiado corto.
2. **Ejecución.** Mida el solapamiento al final y al inicio de cada par.
3. **Comprobación.** Se detectan 26 caracteres en el primer par y cero en los otros dos.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-169 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-169 · Extracto del resultado de pytest](capturas/ut-169-resultado-pytest.webp)

<a name="ut-170"></a>

### UT-170 Page headers read differently by ocr are still removed

**Código.** [test_requisitos.py#L89](../../../../../app/tests/test_requisitos.py#L89-L99)
**Selector.** `app/tests/test_requisitos.py::test_page_headers_read_differently_by_ocr_are_still_removed`

1. **Preparación.** Prepare tres fragmentos con encabezados repetidos que difieren levemente por OCR. La última página solo contiene encabezados.
2. **Ejecución.** Combine los fragmentos y elimine los encabezados.
3. **Comprobación.** Se conservan las páginas 38 y 39 y su título de consorcio. La página 40 vacía de requisitos se omite.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-170 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-170 · Extracto del resultado de pytest](capturas/ut-170-resultado-pytest.webp)

<a name="ut-171"></a>

### UT-171 Word titles without letters and loose page numbers

**Código.** [test_requisitos.py#L108](../../../../../app/tests/test_requisitos.py#L108-L116)
**Selector.** `app/tests/test_requisitos.py::test_word_titles_without_letters_and_loose_page_numbers`

1. **Preparación.** Genere texto de Word con títulos sin numeración alfabética, un importe y un número de página aislado.
2. **Ejecución.** Combine y clasifique los segmentos.
3. **Comprobación.** Se mantienen títulos, importe y texto, y se retira el número aislado.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-171 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-171 · Extracto del resultado de pytest](capturas/ut-171-resultado-pytest.webp)

<a name="ut-172"></a>

### UT-172 Descarta tipos desconocidos y respuestas raras

**Código.** [test_requisitos_analizados.py#L79](../../../../../app/tests/test_requisitos_analizados.py#L79-L82)
**Selector.** `app/tests/test_requisitos_analizados.py::test_descarta_tipos_desconocidos_y_respuestas_raras`

1. **Preparación.** Prepare una salida de análisis con un tipo inventado, un elemento de texto y un tipo válido. Prepare además una respuesta con estructura inválida.
2. **Ejecución.** Normalice ambas respuestas de análisis.
3. **Comprobación.** Solo se conserva el requisito válido. La estructura inválida produce una lista vacía.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-172 · Extracto del resultado de pytest](capturas/ut-172-resultado-pytest.webp)

<a name="ut-173"></a>

### UT-173 El texto que se envia lleva las paginas y las otras partes

**Código.** [test_requisitos_analizados.py#L85](../../../../../app/tests/test_requisitos_analizados.py#L85-L89)
**Selector.** `app/tests/test_requisitos_analizados.py::test_el_texto_que_se_envia_lleva_las_paginas_y_las_otras_partes`

1. **Preparación.** Prepare una sección de dos páginas, un contexto adicional y una convocatoria de obras.
2. **Ejecución.** Marque el texto por página y genere la instrucción para el analizador.
3. **Comprobación.** El texto conserva las marcas de las páginas 7 y 8. La instrucción incluye sección, contexto y categoría.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-173 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-173 · Extracto del resultado de pytest](capturas/ut-173-resultado-pytest.webp)

<a name="ut-174"></a>

### UT-174 Lee los montos con separadores de miles

**Código.** [test_requisitos_analizados.py#L72](../../../../../app/tests/test_requisitos_analizados.py#L72-L76)
**Selector.** `app/tests/test_requisitos_analizados.py::test_lee_los_montos_con_separadores_de_miles`

1. **Preparación.** Prepare montos con separadores de miles y decimales, años de experiencia y un valor estimado reservado.
2. **Ejecución.** Limpie la salida e identifique los valores escritos en el texto.
3. **Comprobación.** Se conservan S/ 1 250 000, diez años y el estado reservado. También se detecta el decimal 320 960,50.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-174 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-174 · Extracto del resultado de pytest](capturas/ut-174-resultado-pytest.webp)

<a name="ut-175"></a>

### UT-175 Se guardan solo los numeros que estan escritos en las bases

**Código.** [test_requisitos_analizados.py#L61](../../../../../app/tests/test_requisitos_analizados.py#L61-L69)
**Selector.** `app/tests/test_requisitos_analizados.py::test_se_guardan_solo_los_numeros_que_estan_escritos_en_las_bases`

1. **Preparación.** Prepare una salida con montos ausentes de las bases, una página inexistente y dos años de experiencia respaldados.
2. **Ejecución.** Valide los datos contra el texto de las bases.
3. **Comprobación.** Se conservan los 24 meses y se descartan los montos y la página sin respaldo.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-175 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-175 · Extracto del resultado de pytest](capturas/ut-175-resultado-pytest.webp)

<a name="ut-176"></a>

### UT-176 Toma de las bases la cuantia el consorcio y el personal clave

**Código.** [test_requisitos_analizados.py#L92](../../../../../app/tests/test_requisitos_analizados.py#L92-L99)
**Selector.** `app/tests/test_requisitos_analizados.py::test_toma_de_las_bases_la_cuantia_el_consorcio_y_el_personal_clave`

1. **Preparación.** Prepare bases de tres páginas con cuantía reservada, una sección de requisitos y un límite de consorciados.
2. **Ejecución.** Extraiga el contexto alrededor de la sección de requisitos.
3. **Comprobación.** Se conserva la cuantía de la página 1 y el máximo de dos integrantes de la página 3.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** Los requisitos extraídos se muestran en la ficha con la referencia a las páginas de las bases.

![UT-176 · Pantalla del recorrido asociado](capturas/ut-146-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-176 · Extracto del resultado de pytest](capturas/ut-176-resultado-pytest.webp)

<a name="ut-177"></a>

### UT-177 Prioridad de lectura respeta la actividad y la categoria

**Código.** [test_servicios_unitarios.py#L34](../../../../scripts/pruebas/01_unitarias/pruebas/test_servicios_unitarios.py#L34-L43)
**Selector.** `metricas_y_pruebas/scripts/pruebas/01_unitarias/pruebas/test_servicios_unitarios.py::test_prioridad_de_lectura_respeta_la_actividad_y_la_categoria`

1. **Preparación.** Prepare un perfil de servicios interesado en videovigilancia y tres convocatorias: cámara afín, transporte y cámara de bienes.
2. **Ejecución.** Evalúe cuáles convocatorias deben priorizarse para lectura.
3. **Comprobación.** Solo se prioriza el servicio de cámaras, aunque su rubro difiera. Se excluyen el transporte y la convocatoria de bienes.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El listado de convocatorias muestra la fecha de actualización y la fuente OECE.

![UT-177 · Pantalla del recorrido asociado](capturas/ut-160-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-177 · Extracto del resultado de pytest](capturas/ut-177-resultado-pytest.webp)
