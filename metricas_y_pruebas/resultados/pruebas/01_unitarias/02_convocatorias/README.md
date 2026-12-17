# Pruebas unitarias de Convocatorias

Las capturas se muestran junto a cada ficha. La pantalla de la aplicación ilustra el recorrido y el registro de pytest acredita la ejecución de la prueba. [Ir a las fichas](#fichas-por-función-de-prueba) · [Ver la galería del módulo](galeria.md).

**Responsable.** Arturo Díaz Pretell, grupo 16, Taller Integrador I.

## Descripción del caso de prueba

**Escenario.** Vigencia, listado y filtros, etapas y cronograma, formato de bases y catálogo de rubros.

**Casos de uso.** UC-02, UC-03, UC-04 y UC-05.

**Datos de entrada y entorno.** Usa liberaciones OCDS sintéticas, fechas fijas, archivos locales reconocibles y filas de catálogo de prueba. Python 3.12.16 y pytest 9.1.1. El ejecutor prepara SQLite temporal.

## Procedimiento de reproducción

1. Siga la [preparación del entorno](../README.md#preparación-y-ejecución) y permanezca en la raíz del proyecto.
2. Ejecute el comando del módulo.

```powershell
python metricas_y_pruebas/scripts/pruebas/01_unitarias/probar_cambios_local.py '@metricas_y_pruebas/resultados/pruebas/01_unitarias/02_convocatorias/seleccion.txt' -vv --color=no
```

3. Compruebe los estados y el resumen de la consola. Para una prueba individual, use el selector de su ficha en lugar del archivo de selección. Las variantes se detallan en la matriz de resultados.

## Resultados entregados

El 13 de diciembre de 2026 pasaron 37 casos, con 0 subpruebas y sin fallos ni omisiones. La ejecución independiente duró 17.07 s.

[Selección](seleccion.txt) · [Matriz de resultados](casos.csv) · [Salida de pytest](salida.txt) · [JUnit](resultado.xml).

## Evidencia de la ejecución del módulo

Extracto del registro de pytest del 16 de diciembre de 2026.

![Ejecución consolidada de Convocatorias](pytest-02-convocatorias.png)

## Fichas por función de prueba

| Caso | Código | Casos aprobados |
| --- | --- | ---: |
| [UT-040](#ut-040) | [test_dates_lima.py#L16](../../../../../app/tests/test_dates_lima.py#L16-L17) | 9 |
| [UT-041](#ut-041) | [test_entrevista_ajustes.py#L36](../../../../../app/tests/test_entrevista_ajustes.py#L36-L39) | 18 |
| [UT-042](#ut-042) | [test_hu007.py#L359](../../../../../app/tests/test_hu007.py#L359-L364) | 1 |
| [UT-043](#ut-043) | [test_hu012.py#L89](../../../../../app/tests/test_hu012.py#L89-L94) | 1 |
| [UT-044](#ut-044) | [test_hu018_etapa_cronograma.py#L69](../../../../../app/tests/test_hu018_etapa_cronograma.py#L69-L83) | 1 |
| [UT-045](#ut-045) | [test_hu018_etapa_cronograma.py#L56](../../../../../app/tests/test_hu018_etapa_cronograma.py#L56-L66) | 1 |
| [UT-046](#ut-046) | [test_hu018_etapa_cronograma.py#L129](../../../../../app/tests/test_hu018_etapa_cronograma.py#L129-L132) | 1 |
| [UT-047](#ut-047) | [test_hu018_etapa_cronograma.py#L113](../../../../../app/tests/test_hu018_etapa_cronograma.py#L113-L117) | 1 |
| [UT-048](#ut-048) | [test_hu018_etapa_cronograma.py#L97](../../../../../app/tests/test_hu018_etapa_cronograma.py#L97-L110) | 1 |
| [UT-049](#ut-049) | [test_hu018_etapa_cronograma.py#L86](../../../../../app/tests/test_hu018_etapa_cronograma.py#L86-L91) | 1 |
| [UT-050](#ut-050) | [test_hu018_etapa_cronograma.py#L120](../../../../../app/tests/test_hu018_etapa_cronograma.py#L120-L126) | 1 |
| [UT-051](#ut-051) | [test_servicios_unitarios.py#L24](../../../../scripts/pruebas/01_unitarias/pruebas/test_servicios_unitarios.py#L24-L31) | 1 |

<a name="ut-040"></a>

### UT-040 Calendar dates and instants

**Código.** [test_dates_lima.py#L16](../../../../../app/tests/test_dates_lima.py#L16-L17)
**Selector.** `app/tests/test_dates_lima.py::test_calendar_dates_and_instants`

1. **Preparación.** Prepare instantes UTC, locales y sin zona, fechas simples, texto inválido y un valor ausente.
2. **Ejecución.** Aplique el formateador de fecha en cada una de las nueve variantes.
3. **Comprobación.** Los instantes respetan la hora de Lima y los cambios de día o año. Las fechas simples conservan el día y los valores inválidos devuelven un guion.

**Resultado.** 9 casos aprobados.

**Contexto visual en la web.** El listado nacional muestra fechas de publicación en las convocatorias visibles.

![UT-040 · Pantalla del recorrido asociado](capturas/ut-041-web-02.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-040 · Extracto del resultado de pytest](capturas/ut-040-resultado-pytest.webp)

<a name="ut-041"></a>

### UT-041 Procedimientos postulables

**Código.** [test_entrevista_ajustes.py#L36](../../../../../app/tests/test_entrevista_ajustes.py#L36-L39)
**Selector.** `app/tests/test_entrevista_ajustes.py::test_procedimientos_postulables`

1. **Preparación.** Prepare 18 modalidades de contratación, incluido un valor ausente y textos con variación de mayúsculas y acentos.
2. **Ejecución.** Ejecute la regla de modalidad y la de vigencia para un ítem convocado.
3. **Comprobación.** En ambos métodos, cada modalidad coincide con el valor esperado de postulable.

**Resultado.** 18 casos aprobados.

**Contexto en la aplicación o en los datos.**

#### Listado de convocatorias y valores publicados

**Fecha de la evidencia.** 4 de diciembre de 2026.

Abrir «Convocatorias vigentes». Revisar las filas marcadas y comparar la columna de valor estimado. El listado muestra bienes, servicios y obras. El proceso 1271726 muestra un valor y otros renglones dicen «No publicado».

![Listado de convocatorias y valores publicados](capturas/listado-de-convocatorias.webp)

Convocatorias - Vista general del listado vigente.

![UT-041 · Convocatorias - Vista general del listado vigente](capturas/ut-041-web-01.webp)

Listado de convocatorias vigentes.

![UT-041 · Listado de convocatorias vigentes](capturas/ut-041-web-02.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-041 · Extracto del resultado de pytest](capturas/ut-041-resultado-pytest.webp)

<a name="ut-042"></a>

### UT-042 Detects the real format from the first bytes

**Código.** [test_hu007.py#L359](../../../../../app/tests/test_hu007.py#L359-L364)
**Selector.** `app/tests/test_hu007.py::test_detects_the_real_format_from_the_first_bytes`

1. **Preparación.** Prepare firmas de PDF, RAR, DOCX y ZIP, además de contenido HTML y cuerpo vacío.
2. **Ejecución.** Pase los primeros bytes al detector de formato.
3. **Comprobación.** Se identifican los cuatro formatos de archivo. HTML y cuerpo vacío quedan sin formato reconocido.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Convocatorias - Descarga interrumpida por respuesta 403 del SEACE.

![UT-042 · Convocatorias - Descarga interrumpida por respuesta 403 del SEACE](capturas/ut-042-web-01.webp)

Descarga de bases, respuesta 403 del SEACE.

![UT-042 · Descarga de bases, respuesta 403 del SEACE](capturas/ut-042-web-02.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-042 · Extracto del resultado de pytest](capturas/ut-042-resultado-pytest.webp)

<a name="ut-043"></a>

### UT-043 Catalog name never uses the item description

**Código.** [test_hu012.py#L89](../../../../../app/tests/test_hu012.py#L89-L94)
**Selector.** `app/tests/test_hu012.py::test_catalog_name_never_uses_the_item_description`

1. **Preparación.** Cree una convocatoria de uniformes con una descripción de ítem igual a la descripción de clasificación.
2. **Ejecución.** Genere el catálogo de rubros con la fecha fijada.
3. **Comprobación.** La familia 5310 registra una convocatoria y mantiene vacío el nombre sugerido.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Catálogo de rubros.

![UT-043 · Catálogo de rubros](capturas/ut-043-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-043 · Extracto del resultado de pytest](capturas/ut-043-resultado-pytest.webp)

<a name="ut-044"></a>

### UT-044 Etapa con los documentos reales de la api

**Código.** [test_hu018_etapa_cronograma.py#L69](../../../../../app/tests/test_hu018_etapa_cronograma.py#L69-L83)
**Selector.** `app/tests/test_hu018_etapa_cronograma.py::test_etapa_con_los_documentos_reales_de_la_api`

1. **Preparación.** Prepare documentos con títulos y tipos tomados de la API, incluidos un informe anterior y un aviso de buena pro.
2. **Ejecución.** Calcule la etapa para varias combinaciones. Repita con una fila del modelo de datos.
3. **Comprobación.** Se identifican bases administrativas, absolución, bases integradas y buena pro según el documento vigente.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Ficha de la convocatoria 1271726.

![UT-044 · Ficha de la convocatoria 1271726](capturas/ut-044-web-01.webp)

Convocatorias - Ficha web del proceso 1270767 de SEDAPAL.

![UT-044 · Convocatorias - Ficha web del proceso 1270767 de SEDAPAL](capturas/ut-044-web-02.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-044 · Extracto del resultado de pytest](capturas/ut-044-resultado-pytest.webp)

<a name="ut-045"></a>

### UT-045 Etapa segun los documentos publicados

**Código.** [test_hu018_etapa_cronograma.py#L56](../../../../../app/tests/test_hu018_etapa_cronograma.py#L56-L66)
**Selector.** `app/tests/test_hu018_etapa_cronograma.py::test_etapa_segun_los_documentos_publicados`

1. **Preparación.** Combine bases administrativas, resumen, pliego de absolución, aclaraciones e integradas. Incluya una lista vacía.
2. **Ejecución.** Determine la etapa de cada conjunto.
3. **Comprobación.** Se reconoce la etapa según los documentos y se devuelve un valor ausente si no hay información suficiente.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La ficha presenta la etapa, el cronograma y la referencia a la fuente de las fechas.

![UT-045 · Pantalla del recorrido asociado](capturas/ut-048-web-02.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-045 · Extracto del resultado de pytest](capturas/ut-045-resultado-pytest.webp)

<a name="ut-046"></a>

### UT-046 Fechas validas en varios formatos

**Código.** [test_hu018_etapa_cronograma.py#L129](../../../../../app/tests/test_hu018_etapa_cronograma.py#L129-L132)
**Selector.** `app/tests/test_hu018_etapa_cronograma.py::test_fechas_validas_en_varios_formatos`

1. **Preparación.** Prepare fechas con guiones, barras, un mes en palabras y dos fechas inválidas o en otro orden.
2. **Ejecución.** Extraiga las fechas de cada texto.
3. **Comprobación.** Se reconocen las fechas válidas y se descartan el día imposible y el formato fuera de regla.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La ficha presenta la etapa, el cronograma y la referencia a la fuente de las fechas.

![UT-046 · Pantalla del recorrido asociado](capturas/ut-048-web-02.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-046 · Extracto del resultado de pytest](capturas/ut-046-resultado-pytest.webp)

<a name="ut-047"></a>

### UT-047 Las bases reales remiten al seace y no se inventan fechas

**Código.** [test_hu018_etapa_cronograma.py#L113](../../../../../app/tests/test_hu018_etapa_cronograma.py#L113-L117)
**Selector.** `app/tests/test_hu018_etapa_cronograma.py::test_las_bases_reales_remiten_al_seace_y_no_se_inventan_fechas`

1. **Preparación.** Genere un PDF y un DOCX cuyas bases remiten al SEACE.
2. **Ejecución.** Lea el cronograma en ambos archivos.
3. **Comprobación.** Se marca remite_seace y el PDF informa la página 2 sin inventar fechas. El DOCX se identifica con su nombre.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La ficha presenta la etapa, el cronograma y la referencia a la fuente de las fechas.

![UT-047 · Pantalla del recorrido asociado](capturas/ut-048-web-02.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-047 · Extracto del resultado de pytest](capturas/ut-047-resultado-pytest.webp)

<a name="ut-048"></a>

### UT-048 Lee las fechas del cronograma con su pagina

**Código.** [test_hu018_etapa_cronograma.py#L97](../../../../../app/tests/test_hu018_etapa_cronograma.py#L97-L110)
**Selector.** `app/tests/test_hu018_etapa_cronograma.py::test_lee_las_fechas_del_cronograma_con_su_pagina`

1. **Preparación.** Genere un PDF sintético con cronograma en la página 2 y fechas de entrega en otra sección.
2. **Ejecución.** Extraiga y ordene los eventos del cronograma.
3. **Comprobación.** Se recuperan los eventos de la página 2, las consultas del 3 al 9 de noviembre y fechas de las etapas posteriores. La fecha de entrega de otra sección queda fuera.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Convocatorias - Cronograma y fecha de publicación del proceso 1270767.

![UT-048 · Convocatorias - Cronograma y fecha de publicación del proceso 1270767](capturas/ut-048-web-01.webp)

Etapa y cronograma.

![UT-048 · Etapa y cronograma](capturas/ut-048-web-02.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-048 · Extracto del resultado de pytest](capturas/ut-048-resultado-pytest.webp)

<a name="ut-049"></a>

### UT-049 Pasos de la etapa

**Código.** [test_hu018_etapa_cronograma.py#L86](../../../../../app/tests/test_hu018_etapa_cronograma.py#L86-L91)
**Selector.** `app/tests/test_hu018_etapa_cronograma.py::test_pasos_de_la_etapa`

1. **Preparación.** Prepare una etapa de absolución y un valor de etapa ausente.
2. **Ejecución.** Genere el listado de etapas para ambas entradas.
3. **Comprobación.** Se marcan la etapa anterior, la actual y las siguientes. Sin etapa, todas quedan pendientes.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La ficha presenta la etapa, el cronograma y la referencia a la fuente de las fechas.

![UT-049 · Pantalla del recorrido asociado](capturas/ut-048-web-02.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-049 · Extracto del resultado de pytest](capturas/ut-049-resultado-pytest.webp)

<a name="ut-050"></a>

### UT-050 Sin seccion del cronograma o sin texto

**Código.** [test_hu018_etapa_cronograma.py#L120](../../../../../app/tests/test_hu018_etapa_cronograma.py#L120-L126)
**Selector.** `app/tests/test_hu018_etapa_cronograma.py::test_sin_seccion_del_cronograma_o_sin_texto`

1. **Preparación.** Genere bases con una mención en la sección general, un PDF vacío y un título que solo remite a un anexo.
2. **Ejecución.** Intente encontrar el cronograma en cada documento.
3. **Comprobación.** Se distingue el PDF ilegible de los archivos sin cronograma. Ninguna mención aislada produce eventos.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La ficha presenta la etapa, el cronograma y la referencia a la fuente de las fechas.

![UT-050 · Pantalla del recorrido asociado](capturas/ut-048-web-02.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-050 · Extracto del resultado de pytest](capturas/ut-050-resultado-pytest.webp)

<a name="ut-051"></a>

### UT-051 Alcance deduplica el rubro y filtra por categoria

**Código.** [test_servicios_unitarios.py#L24](../../../../scripts/pruebas/01_unitarias/pruebas/test_servicios_unitarios.py#L24-L31)
**Selector.** `metricas_y_pruebas/scripts/pruebas/01_unitarias/pruebas/test_servicios_unitarios.py::test_alcance_deduplica_el_rubro_y_filtra_por_categoria`

1. **Preparación.** Prepare un perfil de bienes con el rubro 3011 repetido y tres convocatorias que varían por categoría o rubro.
2. **Ejecución.** Construya el alcance del perfil y filtre los candidatos.
3. **Comprobación.** El rubro aparece una vez. Solo coincide la convocatoria de bienes con rubro 3011.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Convocatorias - Listado filtrado - Rubro 3011.

![UT-051 · Convocatorias - Listado filtrado - Rubro 3011](capturas/ut-051-web-01.webp)

Filtro de rubro 3011.

![UT-051 · Filtro de rubro 3011](capturas/ut-051-web-02.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-051 · Extracto del resultado de pytest](capturas/ut-051-resultado-pytest.webp)
