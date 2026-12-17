# Pruebas unitarias de Elegibilidad y asistente

Las capturas se muestran junto a cada ficha. La pantalla de la aplicación ilustra el recorrido y el registro de pytest acredita la ejecución de la prueba. [Ir a las fichas](#fichas-por-función-de-prueba) · [Ver la galería del módulo](galeria.md).

**Responsable.** Arturo Díaz Pretell, grupo 16, Taller Integrador I.

## Descripción del caso de prueba

**Escenario.** Alcance del perfil, requisitos y montos, estados de elegibilidad, interpretación de consultas y texto del asistente.

**Casos de uso.** UC-14 y UC-15.

**Datos de entrada y entorno.** Usa perfiles, requisitos y convocatorias construidos para cada caso. Las respuestas del modelo están fijadas en las pruebas que lo necesitan. Python 3.12.16 y pytest 9.1.1. El ejecutor prepara SQLite temporal.

## Procedimiento de reproducción

1. Siga la [preparación del entorno](../README.md#preparación-y-ejecución) y permanezca en la raíz del proyecto.
2. Ejecute el comando del módulo.

```powershell
python metricas_y_pruebas/scripts/pruebas/01_unitarias/probar_cambios_local.py '@metricas_y_pruebas/resultados/pruebas/01_unitarias/04_elegibilidad_asistente/seleccion.txt' -vv --color=no
```

3. Compruebe los estados y el resumen de la consola. Para una prueba individual, use el selector de su ficha en lugar del archivo de selección. Las variantes se detallan en la matriz de resultados.

## Resultados entregados

El 13 de diciembre de 2026 pasaron 68 casos, con 0 subpruebas y sin fallos ni omisiones. La ejecución independiente duró 16.05 s.

[Selección](seleccion.txt) · [Matriz de resultados](casos.csv) · [Salida de pytest](salida.txt) · [JUnit](resultado.xml).

## Evidencia de la ejecución del módulo

Extracto del registro de pytest del 16 de diciembre de 2026.

![Ejecución consolidada de Elegibilidad y asistente](pytest-04-elegibilidad-asistente.png)

## Fichas por función de prueba

| Caso | Código | Casos aprobados |
| --- | --- | ---: |
| [UT-087](#ut-087) | [test_assistant_presentation.py#L16](../../../../../app/tests/test_assistant_presentation.py#L16-L27) | 4 |
| [UT-088](#ut-088) | [test_assistant_presentation.py#L75](../../../../../app/tests/test_assistant_presentation.py#L75-L79) | 6 |
| [UT-089](#ut-089) | [test_assistant_presentation.py#L52](../../../../../app/tests/test_assistant_presentation.py#L52-L64) | 1 |
| [UT-090](#ut-090) | [test_capacitaciones.py#L115](../../../../../app/tests/test_capacitaciones.py#L115-L130) | 1 |
| [UT-091](#ut-091) | [test_capacitaciones.py#L28](../../../../../app/tests/test_capacitaciones.py#L28-L35) | 1 |
| [UT-092](#ut-092) | [test_capacitaciones.py#L52](../../../../../app/tests/test_capacitaciones.py#L52-L55) | 1 |
| [UT-093](#ut-093) | [test_capacitaciones.py#L63](../../../../../app/tests/test_capacitaciones.py#L63-L65) | 1 |
| [UT-094](#ut-094) | [test_capacitaciones.py#L58](../../../../../app/tests/test_capacitaciones.py#L58-L60) | 1 |
| [UT-095](#ut-095) | [test_categorias_servicios_obras.py#L288](../../../../../app/tests/test_categorias_servicios_obras.py#L288-L296) | 1 |
| [UT-096](#ut-096) | [test_categorias_servicios_obras.py#L299](../../../../../app/tests/test_categorias_servicios_obras.py#L299-L303) | 1 |
| [UT-097](#ut-097) | [test_categorias_servicios_obras.py#L306](../../../../../app/tests/test_categorias_servicios_obras.py#L306-L309) | 1 |
| [UT-098](#ut-098) | [test_elegibilidad_sin_pedir_datos.py#L35](../../../../../app/tests/test_elegibilidad_sin_pedir_datos.py#L35-L38) | 1 |
| [UT-099](#ut-099) | [test_elegibilidad_sin_pedir_datos.py#L28](../../../../../app/tests/test_elegibilidad_sin_pedir_datos.py#L28-L32) | 1 |
| [UT-100](#ut-100) | [test_elegibilidad_sin_pedir_datos.py#L58](../../../../../app/tests/test_elegibilidad_sin_pedir_datos.py#L58-L63) | 1 |
| [UT-101](#ut-101) | [test_elegibilidad_sin_pedir_datos.py#L49](../../../../../app/tests/test_elegibilidad_sin_pedir_datos.py#L49-L55) | 1 |
| [UT-102](#ut-102) | [test_elegibilidad_sin_pedir_datos.py#L41](../../../../../app/tests/test_elegibilidad_sin_pedir_datos.py#L41-L46) | 1 |
| [UT-103](#ut-103) | [test_empresa_frente_a_convocatorias.py#L175](../../../../../app/tests/test_empresa_frente_a_convocatorias.py#L175-L177) | 1 |
| [UT-104](#ut-104) | [test_empresa_frente_a_convocatorias.py#L137](../../../../../app/tests/test_empresa_frente_a_convocatorias.py#L137-L140) | 1 |
| [UT-105](#ut-105) | [test_empresa_frente_a_convocatorias.py#L143](../../../../../app/tests/test_empresa_frente_a_convocatorias.py#L143-L150) | 1 |
| [UT-106](#ut-106) | [test_empresa_frente_a_convocatorias.py#L236](../../../../../app/tests/test_empresa_frente_a_convocatorias.py#L236-L250) | 1 |
| [UT-107](#ut-107) | [test_empresa_frente_a_convocatorias.py#L153](../../../../../app/tests/test_empresa_frente_a_convocatorias.py#L153-L167) | 1 |
| [UT-108](#ut-108) | [test_empresa_frente_a_convocatorias.py#L75](../../../../../app/tests/test_empresa_frente_a_convocatorias.py#L75-L78) | 1 |
| [UT-109](#ut-109) | [test_empresa_frente_a_convocatorias.py#L36](../../../../../app/tests/test_empresa_frente_a_convocatorias.py#L36-L42) | 1 |
| [UT-110](#ut-110) | [test_experience_query_codes.py#L15](../../../../../app/tests/test_experience_query_codes.py#L15-L16) | 1 |
| [UT-111](#ut-111) | [test_experience_query_codes.py#L11](../../../../../app/tests/test_experience_query_codes.py#L11-L12) | 3 |
| [UT-112](#ut-112) | [test_habilitaciones.py#L32](../../../../../app/tests/test_habilitaciones.py#L32-L43) | 1 |
| [UT-113](#ut-113) | [test_habilitaciones.py#L85](../../../../../app/tests/test_habilitaciones.py#L85-L88) | 1 |
| [UT-114](#ut-114) | [test_habilitaciones.py#L46](../../../../../app/tests/test_habilitaciones.py#L46-L54) | 1 |
| [UT-115](#ut-115) | [test_habilitaciones.py#L62](../../../../../app/tests/test_habilitaciones.py#L62-L68) | 1 |
| [UT-116](#ut-116) | [test_hu010.py#L256](../../../../../app/tests/test_hu010.py#L256-L264) | 1 |
| [UT-117](#ut-117) | [test_hu010.py#L195](../../../../../app/tests/test_hu010.py#L195-L200) | 1 |
| [UT-118](#ut-118) | [test_hu010.py#L243](../../../../../app/tests/test_hu010.py#L243-L253) | 1 |
| [UT-119](#ut-119) | [test_hu010.py#L267](../../../../../app/tests/test_hu010.py#L267-L271) | 1 |
| [UT-120](#ut-120) | [test_hu010.py#L210](../../../../../app/tests/test_hu010.py#L210-L211) | 5 |
| [UT-121](#ut-121) | [test_hu010_personal.py#L23](../../../../../app/tests/test_hu010_personal.py#L23-L33) | 3 |
| [UT-122](#ut-122) | [test_hu010_personal.py#L36](../../../../../app/tests/test_hu010_personal.py#L36-L41) | 1 |
| [UT-123](#ut-123) | [test_requisitos_analizados.py#L103](../../../../../app/tests/test_requisitos_analizados.py#L103-L111) | 1 |
| [UT-124](#ut-124) | [test_requisitos_analizados.py#L128](../../../../../app/tests/test_requisitos_analizados.py#L128-L139) | 1 |
| [UT-125](#ut-125) | [test_requisitos_analizados.py#L184](../../../../../app/tests/test_requisitos_analizados.py#L184-L190) | 1 |
| [UT-126](#ut-126) | [test_requisitos_analizados.py#L153](../../../../../app/tests/test_requisitos_analizados.py#L153-L163) | 1 |
| [UT-127](#ut-127) | [test_requisitos_analizados.py#L142](../../../../../app/tests/test_requisitos_analizados.py#L142-L150) | 1 |
| [UT-128](#ut-128) | [test_requisitos_analizados.py#L166](../../../../../app/tests/test_requisitos_analizados.py#L166-L181) | 1 |
| [UT-129](#ut-129) | [test_requisitos_analizados.py#L114](../../../../../app/tests/test_requisitos_analizados.py#L114-L119) | 1 |
| [UT-130](#ut-130) | [test_requisitos_analizados.py#L201](../../../../../app/tests/test_requisitos_analizados.py#L201-L203) | 1 |
| [UT-131](#ut-131) | [test_requisitos_analizados.py#L122](../../../../../app/tests/test_requisitos_analizados.py#L122-L125) | 1 |
| [UT-132](#ut-132) | [test_requisitos_analizados.py#L193](../../../../../app/tests/test_requisitos_analizados.py#L193-L198) | 1 |
| [UT-133](#ut-133) | [test_servicios_unitarios.py#L54](../../../../scripts/pruebas/01_unitarias/pruebas/test_servicios_unitarios.py#L54-L60) | 6 |

<a name="ut-087"></a>

### UT-087 Preparation question answers without needing database

**Código.** [test_assistant_presentation.py#L16](../../../../../app/tests/test_assistant_presentation.py#L16-L27)
**Selector.** `app/tests/test_assistant_presentation.py::test_preparation_question_answers_without_needing_database`

1. **Preparación.** Prepare cuatro preguntas de orientación y sustituya la conexión a la base por una función que avisaría si se usa.
2. **Ejecución.** Consulte el asistente con cada pregunta.
3. **Comprobación.** Devuelve orientación general sobre bases, perfil y documentos, sin evaluaciones ni consulta a la base.

**Resultado.** 4 casos aprobados.

**Contexto en la aplicación o en los datos.**

Orientación general del asistente.

![UT-087 · Orientación general del asistente](capturas/ut-087-web-01.webp)

Asistente de postulación abierto.

![UT-087 · Asistente de postulación abierto](capturas/ut-087-web-02.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-087 · Extracto del resultado de pytest](capturas/ut-087-resultado-pytest.webp)

<a name="ut-088"></a>

### UT-088 Response content cannot introduce active html

**Código.** [test_assistant_presentation.py#L75](../../../../../app/tests/test_assistant_presentation.py#L75-L79)
**Selector.** `app/tests/test_assistant_presentation.py::test_response_content_cannot_introduce_active_html`

1. **Preparación.** Use las seis entradas de la prueba que representan contenido HTML o enlaces no permitidos.
2. **Ejecución.** Formatee el texto del asistente y analice la salida como HTML.
3. **Comprobación.** Solo se generan elementos de formato permitidos, sin atributos activos. El contenido original queda como texto.

**Resultado.** 6 casos aprobados.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-088 · Extracto del resultado de pytest](capturas/ut-088-resultado-pytest.webp)

<a name="ut-089"></a>

### UT-089 Response formats headings emphasis lists and paragraphs

**Código.** [test_assistant_presentation.py#L52](../../../../../app/tests/test_assistant_presentation.py#L52-L64)
**Selector.** `app/tests/test_assistant_presentation.py::test_response_formats_headings_emphasis_lists_and_paragraphs`

1. **Preparación.** Prepare una respuesta con títulos, énfasis, listas, cita, separador y código.
2. **Ejecución.** Pásela al formateador y cuente los elementos HTML generados.
3. **Comprobación.** Aparece cada formato esperado con cuatro elementos de lista y el texto se conserva sin las marcas de Markdown.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El asistente presenta al usuario su respuesta organizada y el acceso al detalle de la evaluación.

![UT-089 · Pantalla del recorrido asociado](capturas/ut-133-web-02.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-089 · Extracto del resultado de pytest](capturas/ut-089-resultado-pytest.webp)

<a name="ut-090"></a>

### UT-090 Basta con una de las alternativas que dan las bases

**Código.** [test_capacitaciones.py#L115](../../../../../app/tests/test_capacitaciones.py#L115-L130)
**Selector.** `app/tests/test_capacitaciones.py::test_basta_con_una_de_las_alternativas_que_dan_las_bases`

1. **Preparación.** Prepare temas alternativos en música y obras, un tema unido por «y» y certificados pertinentes o ajenos.
2. **Ejecución.** Evalúe los certificados frente a cada requisito de capacitación.
3. **Comprobación.** Basta una alternativa afín con horas suficientes. Los temas ajenos quedan por revisar, y los textos extensos se abrevian en el aviso.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El formulario del certificado permite declarar el tema y las horas de capacitación.

![UT-090 · Pantalla del recorrido asociado](capturas/ut-091-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-090 · Extracto del resultado de pytest](capturas/ut-090-resultado-pytest.webp)

<a name="ut-091"></a>

### UT-091 El analisis guarda tema y horas solo si estan escritos

**Código.** [test_capacitaciones.py#L28](../../../../../app/tests/test_capacitaciones.py#L28-L35)
**Selector.** `app/tests/test_capacitaciones.py::test_el_analisis_guarda_tema_y_horas_solo_si_estan_escritos`

1. **Preparación.** Prepare una sección que indica Seguridad y Salud en el Trabajo y 120 horas. Varíe el número o el tipo de requisito.
2. **Ejecución.** Limpie la extracción y genere la instrucción para el analizador.
3. **Comprobación.** Se conservan las 120 horas respaldadas. Las 200 no escritas quedan ausentes y un requisito de otro tipo no lleva capacitación.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Tema y horas del certificado.

![UT-091 · Tema y horas del certificado](capturas/ut-091-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-091 · Extracto del resultado de pytest](capturas/ut-091-resultado-pytest.webp)

<a name="ut-092"></a>

### UT-092 Las horas de certificados del mismo tema se suman

**Código.** [test_capacitaciones.py#L52](../../../../../app/tests/test_capacitaciones.py#L52-L55)
**Selector.** `app/tests/test_capacitaciones.py::test_las_horas_de_certificados_del_mismo_tema_se_suman`

1. **Preparación.** Prepare certificados de SST de 80 y 60 horas frente a un requisito de 120.
2. **Ejecución.** Evalúe la capacitación.
3. **Comprobación.** Se suman 140 horas y el requisito pasa.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El formulario del certificado permite declarar el tema y las horas de capacitación.

![UT-092 · Pantalla del recorrido asociado](capturas/ut-091-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-092 · Extracto del resultado de pytest](capturas/ut-092-resultado-pytest.webp)

<a name="ut-093"></a>

### UT-093 Otro tema queda por revisar con ambos textos

**Código.** [test_capacitaciones.py#L63](../../../../../app/tests/test_capacitaciones.py#L63-L65)
**Selector.** `app/tests/test_capacitaciones.py::test_otro_tema_queda_por_revisar_con_ambos_textos`

1. **Preparación.** Prepare un certificado de Excel de 200 horas para un requisito de otro tema.
2. **Ejecución.** Evalúe la capacitación y lea el motivo.
3. **Comprobación.** Queda pendiente, con el texto del certificado y una indicación de revisar si sirve.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El formulario del certificado permite declarar el tema y las horas de capacitación.

![UT-093 · Pantalla del recorrido asociado](capturas/ut-091-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-093 · Extracto del resultado de pytest](capturas/ut-093-resultado-pytest.webp)

<a name="ut-094"></a>

### UT-094 Si no alcanzan las horas dice cuantas tiene

**Código.** [test_capacitaciones.py#L58](../../../../../app/tests/test_capacitaciones.py#L58-L60)
**Selector.** `app/tests/test_capacitaciones.py::test_si_no_alcanzan_las_horas_dice_cuantas_tiene`

1. **Preparación.** Prepare un certificado afín de 80 horas para un mínimo de 120.
2. **Ejecución.** Evalúe la capacitación.
3. **Comprobación.** Queda pendiente y se informa que hay 80 de las 120 horas.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El formulario del certificado permite declarar el tema y las horas de capacitación.

![UT-094 · Pantalla del recorrido asociado](capturas/ut-091-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-094 · Extracto del resultado de pytest](capturas/ut-094-resultado-pytest.webp)

<a name="ut-095"></a>

### UT-095 El registro del rnp y la categoria se contrastan con el perfil

**Código.** [test_categorias_servicios_obras.py#L288](../../../../../app/tests/test_categorias_servicios_obras.py#L288-L296)
**Selector.** `app/tests/test_categorias_servicios_obras.py::test_el_registro_del_rnp_y_la_categoria_se_contrastan_con_el_perfil`

1. **Preparación.** Prepare una convocatoria de obras, un perfil de bienes y otro con la categoría y el registro correctos.
2. **Ejecución.** Evalúe la convocatoria con ambos perfiles.
3. **Comprobación.** El primero queda amarillo y señala la categoría y el RNP requeridos. El segundo deja de mostrar esos controles.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación muestra los documentos, el RNP y su vigencia en el detalle de elegibilidad.

![UT-095 · Pantalla del recorrido asociado](capturas/ut-128-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-095 · Extracto del resultado de pytest](capturas/ut-095-resultado-pytest.webp)

<a name="ut-096"></a>

### UT-096 La consultoria de obras pide el registro de consultor

**Código.** [test_categorias_servicios_obras.py#L299](../../../../../app/tests/test_categorias_servicios_obras.py#L299-L303)
**Selector.** `app/tests/test_categorias_servicios_obras.py::test_la_consultoria_de_obras_pide_el_registro_de_consultor`

1. **Preparación.** Prepare un servicio de supervisión de obra y un perfil con RNP de servicios.
2. **Ejecución.** Identifique el tipo de contrato y evalúe el registro.
3. **Comprobación.** Se reconoce consultoría de obras y se solicita RNP de consultor de obras.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación muestra los documentos, el RNP y su vigencia en el detalle de elegibilidad.

![UT-096 · Pantalla del recorrido asociado](capturas/ut-128-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-096 · Extracto del resultado de pytest](capturas/ut-096-resultado-pytest.webp)

<a name="ut-097"></a>

### UT-097 Sin valor publicado servicios y obras no se estiman con precios de bienes

**Código.** [test_categorias_servicios_obras.py#L306](../../../../../app/tests/test_categorias_servicios_obras.py#L306-L309)
**Selector.** `app/tests/test_categorias_servicios_obras.py::test_sin_valor_publicado_servicios_y_obras_no_se_estiman_con_precios_de_bienes`

1. **Preparación.** Prepare una convocatoria de obras sin valor publicado.
2. **Ejecución.** Evalúe el monto con el motor de elegibilidad.
3. **Comprobación.** El monto queda ausente y se explica que el historial de bienes no aporta precios de obras.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El detalle muestra el monto de la convocatoria y la explicación de las garantías aplicables.

![UT-097 · Pantalla del recorrido asociado](capturas/ut-123-web-03.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-097 · Extracto del resultado de pytest](capturas/ut-097-resultado-pytest.webp)

<a name="ut-098"></a>

### UT-098 Con monto publicado la garantia se calcula sin preguntar

**Código.** [test_elegibilidad_sin_pedir_datos.py#L35](../../../../../app/tests/test_elegibilidad_sin_pedir_datos.py#L35-L38)
**Selector.** `app/tests/test_elegibilidad_sin_pedir_datos.py::test_con_monto_publicado_la_garantia_se_calcula_sin_preguntar`

1. **Preparación.** Prepare una convocatoria cuyo monto publicado es S/ 800 000.
2. **Ejecución.** Evalúe y consulte el cálculo de garantía.
3. **Comprobación.** La garantía pasa y resulta S/ 80 000 sin pedir un importe adicional.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El detalle muestra el monto de la convocatoria y la explicación de las garantías aplicables.

![UT-098 · Pantalla del recorrido asociado](capturas/ut-123-web-03.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-098 · Extracto del resultado de pytest](capturas/ut-098-resultado-pytest.webp)

<a name="ut-099"></a>

### UT-099 El monto no publicado no cambia el color

**Código.** [test_elegibilidad_sin_pedir_datos.py#L28](../../../../../app/tests/test_elegibilidad_sin_pedir_datos.py#L28-L32)
**Selector.** `app/tests/test_elegibilidad_sin_pedir_datos.py::test_el_monto_no_publicado_no_cambia_el_color`

1. **Preparación.** Prepare una convocatoria sin monto publicado y sin otros requisitos.
2. **Ejecución.** Evalúe el monto y la garantía.
3. **Comprobación.** Ambos controles son informativos. La garantía indica 10 % del contrato y estos controles no bloquean el resultado.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El detalle muestra el monto de la convocatoria y la explicación de las garantías aplicables.

![UT-099 · Pantalla del recorrido asociado](capturas/ut-123-web-03.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-099 · Extracto del resultado de pytest](capturas/ut-099-resultado-pytest.webp)

<a name="ut-100"></a>

### UT-100 El regimen se deduce de las bases

**Código.** [test_elegibilidad_sin_pedir_datos.py#L58](../../../../../app/tests/test_elegibilidad_sin_pedir_datos.py#L58-L63)
**Selector.** `app/tests/test_elegibilidad_sin_pedir_datos.py::test_el_regimen_se_deduce_de_las_bases`

1. **Preparación.** Prepare dos convocatorias de S/ 800 000, una con referencia a la Ley 30225 y otra sin esa referencia.
2. **Ejecución.** Evalúe ambas y compare el régimen y la garantía.
3. **Comprobación.** El régimen anterior deja pendientes esos controles. En el otro caso no aparece el aviso de régimen.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El detalle muestra el monto de la convocatoria y la explicación de las garantías aplicables.

![UT-100 · Pantalla del recorrido asociado](capturas/ut-123-web-03.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-100 · Extracto del resultado de pytest](capturas/ut-100-resultado-pytest.webp)

<a name="ut-101"></a>

### UT-101 El rnp sale de los registros de mi empresa

**Código.** [test_elegibilidad_sin_pedir_datos.py#L49](../../../../../app/tests/test_elegibilidad_sin_pedir_datos.py#L49-L55)
**Selector.** `app/tests/test_elegibilidad_sin_pedir_datos.py::test_el_rnp_sale_de_los_registros_de_mi_empresa`

1. **Preparación.** Prepare una convocatoria con requisito de RNP y perfiles con y sin inscripción declarada.
2. **Ejecución.** Evalúe ambos perfiles y lea el motivo del requisito.
3. **Comprobación.** Con registro se reconoce lo declarado. Sin registro se indica completarlo en Mi empresa.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación muestra los documentos, el RNP y su vigencia en el detalle de elegibilidad.

![UT-101 · Pantalla del recorrido asociado](capturas/ut-128-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-101 · Extracto del resultado de pytest](capturas/ut-101-resultado-pytest.webp)

<a name="ut-102"></a>

### UT-102 Mype sale de mi empresa

**Código.** [test_elegibilidad_sin_pedir_datos.py#L41](../../../../../app/tests/test_elegibilidad_sin_pedir_datos.py#L41-L46)
**Selector.** `app/tests/test_elegibilidad_sin_pedir_datos.py::test_mype_sale_de_mi_empresa`

1. **Preparación.** Prepare un servicio de S/ 600 000 y dos perfiles que difieren en la condición MYPE.
2. **Ejecución.** Evalúe la posibilidad de retener la garantía.
3. **Comprobación.** Solo se permite la retención en el perfil MYPE y se informa el motivo.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-102 · Extracto del resultado de pytest](capturas/ut-102-resultado-pytest.webp)

<a name="ut-103"></a>

### UT-103 Con un solo objeto vale el total

**Código.** [test_empresa_frente_a_convocatorias.py#L175](../../../../../app/tests/test_empresa_frente_a_convocatorias.py#L175-L177)
**Selector.** `app/tests/test_empresa_frente_a_convocatorias.py::test_con_un_solo_objeto_vale_el_total`

1. **Preparación.** Prepare un perfil que declara únicamente obras y un requisito de facturación para ese objeto.
2. **Ejecución.** Evalúe la convocatoria con el total de la empresa.
3. **Comprobación.** La facturación de obras cumple usando el total declarado.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación explica cuándo la experiencia resulta insuficiente y muestra si un socio puede aportar.

![UT-103 · Pantalla del recorrido asociado](capturas/ut-129-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-103 · Extracto del resultado de pytest](capturas/ut-103-resultado-pytest.webp)

<a name="ut-104"></a>

### UT-104 Con varios objetos el total no basta para dar verde

**Código.** [test_empresa_frente_a_convocatorias.py#L137](../../../../../app/tests/test_empresa_frente_a_convocatorias.py#L137-L140)
**Selector.** `app/tests/test_empresa_frente_a_convocatorias.py::test_con_varios_objetos_el_total_no_basta_para_dar_verde`

1. **Preparación.** Prepare un perfil con varios objetos y un total de facturación sin desglose de obras.
2. **Ejecución.** Evalúe el requisito de facturación de obras.
3. **Comprobación.** Queda pendiente. Se explica que el total mezcla objetos y se solicita la cifra de obras.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación explica cuándo la experiencia resulta insuficiente y muestra si un socio puede aportar.

![UT-104 · Pantalla del recorrido asociado](capturas/ut-129-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-104 · Extracto del resultado de pytest](capturas/ut-104-resultado-pytest.webp)

<a name="ut-105"></a>

### UT-105 El monto de cada objeto decide

**Código.** [test_empresa_frente_a_convocatorias.py#L143](../../../../../app/tests/test_empresa_frente_a_convocatorias.py#L143-L150)
**Selector.** `app/tests/test_empresa_frente_a_convocatorias.py::test_el_monto_de_cada_objeto_decide`

1. **Preparación.** Prepare un perfil con varios objetos y dos facturaciones de obras: S/ 950 000 y S/ 100 000.
2. **Ejecución.** Evalúe el mismo requisito con cada monto.
3. **Comprobación.** S/ 950 000 cumple y queda indicado en el motivo. S/ 100 000 resulta insuficiente.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación explica cuándo la experiencia resulta insuficiente y muestra si un socio puede aportar.

![UT-105 · Pantalla del recorrido asociado](capturas/ut-129-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-105 · Extracto del resultado de pytest](capturas/ut-105-resultado-pytest.webp)

<a name="ut-106"></a>

### UT-106 En consorcio solo suma lo facturado en ese objeto

**Código.** [test_empresa_frente_a_convocatorias.py#L236](../../../../../app/tests/test_empresa_frente_a_convocatorias.py#L236-L250)
**Selector.** `app/tests/test_empresa_frente_a_convocatorias.py::test_en_consorcio_solo_suma_lo_facturado_en_ese_objeto`

1. **Preparación.** Prepare a la empresa propia con S/ 300 000 de obras, un socio de bienes y otro que declara obras y servicios sin desglose.
2. **Ejecución.** Evalúe el consorcio por separado con cada socio.
3. **Comprobación.** El socio de bienes no cubre el faltante. Con el otro se muestra una posible suma de S/ 1 000 000 y se pide confirmar el monto de obras.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación explica cuándo la experiencia resulta insuficiente y muestra si un socio puede aportar.

![UT-106 · Pantalla del recorrido asociado](capturas/ut-129-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-106 · Extracto del resultado de pytest](capturas/ut-106-resultado-pytest.webp)

<a name="ut-107"></a>

### UT-107 Si declaro los otros objetos este es lo que queda del total

**Código.** [test_empresa_frente_a_convocatorias.py#L153](../../../../../app/tests/test_empresa_frente_a_convocatorias.py#L153-L167)
**Selector.** `app/tests/test_empresa_frente_a_convocatorias.py::test_si_declaro_los_otros_objetos_este_es_lo_que_queda_del_total`

1. **Preparación.** Prepare un total de S/ 1 300 000 desglosado en bienes y obras, con servicios en blanco.
2. **Ejecución.** Evalúe servicios con dos desgloses y compruebe también el cálculo de saldo por objeto.
3. **Comprobación.** Un saldo de cero resulta insuficiente. Un saldo de S/ 250 000 cumple y se identifica como resto del total.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación explica cuándo la experiencia resulta insuficiente y muestra si un socio puede aportar.

![UT-107 · Pantalla del recorrido asociado](capturas/ut-129-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-107 · Extracto del resultado de pytest](capturas/ut-107-resultado-pytest.webp)

<a name="ut-108"></a>

### UT-108 Si las bases no admiten consorcio no cuenta

**Código.** [test_empresa_frente_a_convocatorias.py#L75](../../../../../app/tests/test_empresa_frente_a_convocatorias.py#L75-L78)
**Selector.** `app/tests/test_empresa_frente_a_convocatorias.py::test_si_las_bases_no_admiten_consorcio_no_cuenta`

1. **Preparación.** Prepare bases que prohíben consorcio y un perfil con facturación insuficiente junto a un consorcio.
2. **Ejecución.** Evalúe el requisito.
3. **Comprobación.** La facturación queda incumplida porque los aportes del consorcio no cuentan para ese caso.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación explica cuándo la experiencia resulta insuficiente y muestra si un socio puede aportar.

![UT-108 · Pantalla del recorrido asociado](capturas/ut-129-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-108 · Extracto del resultado de pytest](capturas/ut-108-resultado-pytest.webp)

<a name="ut-109"></a>

### UT-109 Una mype se compara con el monto para mype

**Código.** [test_empresa_frente_a_convocatorias.py#L36](../../../../../app/tests/test_empresa_frente_a_convocatorias.py#L36-L42)
**Selector.** `app/tests/test_empresa_frente_a_convocatorias.py::test_una_mype_se_compara_con_el_monto_para_mype`

1. **Preparación.** Prepare una convocatoria con un mínimo MYPE de S/ 320 000 y dos perfiles con distinta condición.
2. **Ejecución.** Evalúe el requisito de facturación para ambos perfiles.
3. **Comprobación.** El perfil MYPE cumple con su umbral. El otro resulta insuficiente.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación explica cuándo la experiencia resulta insuficiente y muestra si un socio puede aportar.

![UT-109 · Pantalla del recorrido asociado](capturas/ut-129-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-109 · Extracto del resultado de pytest](capturas/ut-109-resultado-pytest.webp)

<a name="ut-110"></a>

### UT-110 Own amount is preserved alongside process reference

**Código.** [test_experience_query_codes.py#L15](../../../../../app/tests/test_experience_query_codes.py#L15-L16)
**Selector.** `app/tests/test_experience_query_codes.py::test_own_amount_is_preserved_alongside_process_reference`

1. **Preparación.** Prepare un mensaje que declare S/ 250 000 de experiencia y mencione una convocatoria.
2. **Ejecución.** Extraiga la experiencia declarada desde el texto.
3. **Comprobación.** El valor devuelto es S/ 250 000.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación explica cuándo la experiencia resulta insuficiente y muestra si un socio puede aportar.

![UT-110 · Pantalla del recorrido asociado](capturas/ut-129-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-110 · Extracto del resultado de pytest](capturas/ut-110-resultado-pytest.webp)

<a name="ut-111"></a>

### UT-111 Process reference is not declared experience

**Código.** [test_experience_query_codes.py#L11](../../../../../app/tests/test_experience_query_codes.py#L11-L12)
**Selector.** `app/tests/test_experience_query_codes.py::test_process_reference_is_not_declared_experience`

1. **Preparación.** Prepare tres preguntas de experiencia o facturación que solo incluyen un código de proceso.
2. **Ejecución.** Extraiga el monto declarado en cada consulta.
3. **Comprobación.** Las tres devuelven valor ausente porque sus cifras son identificadores.

**Resultado.** 3 casos aprobados.

**Contexto visual en la web.** La evaluación explica cuándo la experiencia resulta insuficiente y muestra si un socio puede aportar.

![UT-111 · Pantalla del recorrido asociado](capturas/ut-129-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-111 · Extracto del resultado de pytest](capturas/ut-111-resultado-pytest.webp)

<a name="ut-112"></a>

### UT-112 Las formas de escribirlas en las bases caen en su grupo

**Código.** [test_habilitaciones.py#L32](../../../../../app/tests/test_habilitaciones.py#L32-L43)
**Selector.** `app/tests/test_habilitaciones.py::test_las_formas_de_escribirlas_en_las_bases_caen_en_su_grupo`

1. **Preparación.** Prepare variantes de nombres de habilitaciones, una declaración genérica y dos ejemplos de documentos personales o sanitarios.
2. **Ejecución.** Clasifique cada texto e identifique el tipo personal cuando corresponde.
3. **Comprobación.** Se agrupan las habilitaciones por tipo. La declaración no genera habilitación y el título profesional se diferencia del registro sanitario.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación muestra los documentos, el RNP y su vigencia en el detalle de elegibilidad.

![UT-112 · Pantalla del recorrido asociado](capturas/ut-128-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-112 · Extracto del resultado de pytest](capturas/ut-112-resultado-pytest.webp)

<a name="ut-113"></a>

### UT-113 Para el contrato se avisa

**Código.** [test_habilitaciones.py#L85](../../../../../app/tests/test_habilitaciones.py#L85-L88)
**Selector.** `app/tests/test_habilitaciones.py::test_para_el_contrato_se_avisa`

1. **Preparación.** Prepare un registro sanitario solicitado al firmar el contrato y un perfil sin el documento.
2. **Ejecución.** Evalúe el requisito de habilitación.
3. **Comprobación.** Queda pendiente con un aviso para la firma del contrato.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-113 · Extracto del resultado de pytest](capturas/ut-113-resultado-pytest.webp)

<a name="ut-114"></a>

### UT-114 Se reconoce por lo que la empresa dijo aunque el archivo se llame cualquier cosa

**Código.** [test_habilitaciones.py#L46](../../../../../app/tests/test_habilitaciones.py#L46-L54)
**Selector.** `app/tests/test_habilitaciones.py::test_se_reconoce_por_lo_que_la_empresa_dijo_aunque_el_archivo_se_llame_cualquier_cosa`

1. **Preparación.** Prepare un requisito de hidrocarburos y documentos declarados como vigente, vencido o de otro tipo.
2. **Ejecución.** Compare el requisito contra cada juego de documentos.
3. **Comprobación.** El vigente cumple aun con nombre genérico. Los otros casos explican la vigencia o el documento faltante.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación muestra los documentos, el RNP y su vigencia en el detalle de elegibilidad.

![UT-114 · Pantalla del recorrido asociado](capturas/ut-128-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-114 · Extracto del resultado de pytest](capturas/ut-114-resultado-pytest.webp)

<a name="ut-115"></a>

### UT-115 Si piden dos habilitaciones falta la que no tiene

**Código.** [test_habilitaciones.py#L62](../../../../../app/tests/test_habilitaciones.py#L62-L68)
**Selector.** `app/tests/test_habilitaciones.py::test_si_piden_dos_habilitaciones_falta_la_que_no_tiene`

1. **Preparación.** Prepare bases que piden saneamiento ambiental y autorización sanitaria.
2. **Ejecución.** Evalúe con uno de los documentos y luego con ambos.
3. **Comprobación.** Con uno se reconoce el documento presente y se pide el otro. Con ambos, el requisito pasa.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación muestra los documentos, el RNP y su vigencia en el detalle de elegibilidad.

![UT-115 · Pantalla del recorrido asociado](capturas/ut-128-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-115 · Extracto del resultado de pytest](capturas/ut-115-resultado-pytest.webp)

<a name="ut-116"></a>

### UT-116 Accessory and advance guarantees are separate and configurable

**Código.** [test_hu010.py#L256](../../../../../app/tests/test_hu010.py#L256-L264)
**Selector.** `app/tests/test_hu010.py::test_accessory_and_advance_guarantees_are_separate_and_configurable`

1. **Preparación.** Prepare un contrato de S/ 500 000 con accesorios de S/ 10 000 y adelanto de S/ 20 000.
2. **Ejecución.** Calcule las garantías con la tasa usual, una tasa de 8 % y un accesorio sin monto.
3. **Comprobación.** Se distinguen garantía principal, accesoria y adelanto. La tasa alternativa modifica la principal y el accesorio sin monto queda explicado.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El detalle muestra el monto de la convocatoria y la explicación de las garantías aplicables.

![UT-116 · Pantalla del recorrido asociado](capturas/ut-123-web-03.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-116 · Extracto del resultado de pytest](capturas/ut-116-resultado-pytest.webp)

<a name="ut-117"></a>

### UT-117 Amount estimate uses quantity exact code unit and median

**Código.** [test_hu010.py#L195](../../../../../app/tests/test_hu010.py#L195-L200)
**Selector.** `app/tests/test_hu010.py::test_amount_estimate_uses_quantity_exact_code_unit_and_median`

1. **Preparación.** Prepare precios con mediana de S/ 6 y el código exacto 1399 en unidad compatible.
2. **Ejecución.** Estime primero 12,5 unidades y luego una suma de dos ítems de 10 y 5.
3. **Comprobación.** Se calculan S/ 75 y S/ 90, respectivamente, a partir de la mediana.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El detalle muestra el monto de la convocatoria y la explicación de las garantías aplicables.

![UT-117 · Pantalla del recorrido asociado](capturas/ut-123-web-03.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-117 · Extracto del resultado de pytest](capturas/ut-117-resultado-pytest.webp)

<a name="ut-118"></a>

### UT-118 Guarantees exemption boundary and mype retention

**Código.** [test_hu010.py#L243](../../../../../app/tests/test_hu010.py#L243-L253)
**Selector.** `app/tests/test_hu010.py::test_guarantees_exemption_boundary_and_mype_retention`

1. **Preparación.** Prepare montos en el límite de S/ 275 000, un céntimo por encima y S/ 500 000 con y sin condición MYPE.
2. **Ejecución.** Calcule las garantías y la opción de retención.
3. **Comprobación.** Se verifica exoneración en el límite y su fin al superarlo. Para S/ 500 000, la condición MYPE habilita retención sin reducir la garantía.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El detalle muestra el monto de la convocatoria y la explicación de las garantías aplicables.

![UT-118 · Pantalla del recorrido asociado](capturas/ut-123-web-03.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-118 · Extracto del resultado de pytest](capturas/ut-118-resultado-pytest.webp)

<a name="ut-119"></a>

### UT-119 Guarantees wait only for another regime or another year

**Código.** [test_hu010.py#L267](../../../../../app/tests/test_hu010.py#L267-L271)
**Selector.** `app/tests/test_hu010.py::test_guarantees_wait_only_for_another_regime_or_another_year`

1. **Preparación.** Prepare S/ 500 000 y tres condiciones: régimen anterior, año 2027 y regla vigente de 2026.
2. **Ejecución.** Calcule la garantía por separado para cada condición.
3. **Comprobación.** Queda pendiente en los dos primeros casos y se calcula en el tercero.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El detalle muestra el monto de la convocatoria y la explicación de las garantías aplicables.

![UT-119 · Pantalla del recorrido asociado](capturas/ut-123-web-03.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-119 · Extracto del resultado de pytest](capturas/ut-119-resultado-pytest.webp)

<a name="ut-120"></a>

### UT-120 Missing or incompatible estimate input does not invent amount

**Código.** [test_hu010.py#L210](../../../../../app/tests/test_hu010.py#L210-L211)
**Selector.** `app/tests/test_hu010.py::test_missing_or_incompatible_estimate_input_does_not_invent_amount`

1. **Preparación.** Prepare cinco ítems con unidad incompatible, código inexistente, cantidad cero, cantidad inválida o solo código UNSPSC.
2. **Ejecución.** Intente estimar el importe a partir del historial.
3. **Comprobación.** Las cinco variantes dejan el monto ausente.

**Resultado.** 5 casos aprobados.

**Contexto visual en la web.** El detalle muestra el monto de la convocatoria y la explicación de las garantías aplicables.

![UT-120 · Pantalla del recorrido asociado](capturas/ut-123-web-03.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-120 · Extracto del resultado de pytest](capturas/ut-120-resultado-pytest.webp)

<a name="ut-121"></a>

### UT-121 Referencia a reglamento tecnico no inventa documentos de personal

**Código.** [test_hu010_personal.py#L23](../../../../../app/tests/test_hu010_personal.py#L23-L33)
**Selector.** `app/tests/test_hu010_personal.py::test_referencia_a_reglamento_tecnico_no_inventa_documentos_de_personal`

1. **Preparación.** Prepare tres formas de mencionar Reglamento Técnico en un requisito de certificación de cemento.
2. **Ejecución.** Evalúe las bases y busque el requisito de la página 34.
3. **Comprobación.** Se pide habilitación o certificación, queda pendiente en amarillo y no se genera un requisito de personal.

**Resultado.** 3 casos aprobados.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-121 · Extracto del resultado de pytest](capturas/ut-121-resultado-pytest.webp)

<a name="ut-122"></a>

### UT-122 Reglamento tecnico no oculta un requisito real de personal

**Código.** [test_hu010_personal.py#L36](../../../../../app/tests/test_hu010_personal.py#L36-L41)
**Selector.** `app/tests/test_hu010_personal.py::test_reglamento_tecnico_no_oculta_un_requisito_real_de_personal`

1. **Preparación.** Prepare bases que mencionan un Reglamento Técnico y exigen explícitamente dos técnicos.
2. **Ejecución.** Evalúe el requisito de la página 34.
3. **Comprobación.** La exigencia real de documentos y cantidad de personal permanece visible.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-122 · Extracto del resultado de pytest](capturas/ut-122-resultado-pytest.webp)

<a name="ut-123"></a>

### UT-123 Con los requisitos analizados la ficha no sale toda amarilla

**Código.** [test_requisitos_analizados.py#L103](../../../../../app/tests/test_requisitos_analizados.py#L103-L111)
**Selector.** `app/tests/test_requisitos_analizados.py::test_con_los_requisitos_analizados_la_ficha_no_sale_toda_amarilla`

1. **Preparación.** Prepare una empresa con facturación suficiente, personal sustentado y bases con monto reservado.
2. **Ejecución.** Evalúe los requisitos analizados y revise el semáforo.
3. **Comprobación.** Facturación y personal pasan. Equipo y declaración quedan asumidos, el monto es informativo y se muestra verde con observación.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Semáforo de la cuenta de prueba.

![UT-123 · Semáforo de la cuenta de prueba](capturas/ut-123-web-01.webp)

Elegibilidad - Sección de perfil y requisitos en la ficha web.

![UT-123 · Elegibilidad - Sección de perfil y requisitos en la ficha web](capturas/ut-123-web-02.webp)

Explicación de los requisitos.

![UT-123 · Explicación de los requisitos](capturas/ut-123-web-03.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-123 · Extracto del resultado de pytest](capturas/ut-123-resultado-pytest.webp)

<a name="ut-124"></a>

### UT-124 Experiencia en veces el valor estimado

**Código.** [test_requisitos_analizados.py#L128](../../../../../app/tests/test_requisitos_analizados.py#L128-L139)
**Selector.** `app/tests/test_requisitos_analizados.py::test_experiencia_en_veces_el_valor_estimado`

1. **Preparación.** Prepare un requisito de facturación equivalente a dos veces el valor estimado, primero publicado y luego reservado.
2. **Ejecución.** Evalúe ambos documentos con el mismo perfil.
3. **Comprobación.** Con S/ 1 000 000 se exige S/ 2 000 000. Con valor reservado, el requisito queda informativo.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación explica cuándo la experiencia resulta insuficiente y muestra si un socio puede aportar.

![UT-124 · Pantalla del recorrido asociado](capturas/ut-129-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-124 · Extracto del resultado de pytest](capturas/ut-124-resultado-pytest.webp)

<a name="ut-125"></a>

### UT-125 La respuesta de la empresa manda sobre lo calculado

**Código.** [test_requisitos_analizados.py#L184](../../../../../app/tests/test_requisitos_analizados.py#L184-L190)
**Selector.** `app/tests/test_requisitos_analizados.py::test_la_respuesta_de_la_empresa_manda_sobre_lo_calculado`

1. **Preparación.** Prepare una convocatoria analizada y el identificador de uno de sus requisitos.
2. **Ejecución.** Evalúe marcando la respuesta de la empresa como negativa y luego como propia.
3. **Comprobación.** La respuesta negativa produce rojo. Con declaración propia, el requisito pasa.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación explica cuándo la experiencia resulta insuficiente y muestra si un socio puede aportar.

![UT-125 · Pantalla del recorrido asociado](capturas/ut-129-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-125 · Extracto del resultado de pytest](capturas/ut-125-resultado-pytest.webp)

<a name="ut-126"></a>

### UT-126 Personal que falta y personal que se pide para el contrato

**Código.** [test_requisitos_analizados.py#L153](../../../../../app/tests/test_requisitos_analizados.py#L153-L163)
**Selector.** `app/tests/test_requisitos_analizados.py::test_personal_que_falta_y_personal_que_se_pide_para_el_contrato`

1. **Preparación.** Prepare un residente con un año de experiencia frente a dos años exigidos.
2. **Ejecución.** Evalúe primero como requisito de postulación y luego como requisito de contrato.
3. **Comprobación.** La primera evaluación informa los años que faltan. La segunda indica que se revisa en la firma del contrato.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-126 · Extracto del resultado de pytest](capturas/ut-126-resultado-pytest.webp)

<a name="ut-127"></a>

### UT-127 Requisito en dolares se compara con el tipo de cambio de referencia

**Código.** [test_requisitos_analizados.py#L142](../../../../../app/tests/test_requisitos_analizados.py#L142-L150)
**Selector.** `app/tests/test_requisitos_analizados.py::test_requisito_en_dolares_se_compara_con_el_tipo_de_cambio_de_referencia`

1. **Preparación.** Fije un tipo de cambio de S/ 3,40 y un requisito de USD 320 960.
2. **Ejecución.** Evalúe la facturación del perfil contra el importe convertido.
3. **Comprobación.** Se compara con S/ 1 091 264 y se informa que la facturación es insuficiente, con el tipo de cambio aplicado.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación explica cuándo la experiencia resulta insuficiente y muestra si un socio puede aportar.

![UT-127 · Pantalla del recorrido asociado](capturas/ut-129-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-127 · Extracto del resultado de pytest](capturas/ut-127-resultado-pytest.webp)

<a name="ut-128"></a>

### UT-128 Rnp y habilitaciones se comparan con mi empresa y mis documentos

**Código.** [test_requisitos_analizados.py#L166](../../../../../app/tests/test_requisitos_analizados.py#L166-L181)
**Selector.** `app/tests/test_requisitos_analizados.py::test_rnp_y_habilitaciones_se_comparan_con_mi_empresa_y_mis_documentos`

1. **Preparación.** Prepare bases con RNP de ejecutor y registro de hidrocarburos. Use un perfil con ambos y otro sin ellos.
2. **Ejecución.** Evalúe las dos empresas con los documentos que les corresponden.
3. **Comprobación.** Con los sustentos se aprueban ambos requisitos. Sin ellos se indica dónde registrar o adjuntar los datos, sin repetir el control RNP.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Documentos por tipo y vigencia.

![UT-128 · Documentos por tipo y vigencia](capturas/ut-128-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-128 · Extracto del resultado de pytest](capturas/ut-128-resultado-pytest.webp)

<a name="ut-129"></a>

### UT-129 Si no alcanza la experiencia dice cuanto falta y que un socio puede sumar

**Código.** [test_requisitos_analizados.py#L114](../../../../../app/tests/test_requisitos_analizados.py#L114-L119)
**Selector.** `app/tests/test_requisitos_analizados.py::test_si_no_alcanza_la_experiencia_dice_cuanto_falta_y_que_un_socio_puede_sumar`

1. **Preparación.** Prepare una convocatoria con mínimo de S/ 1 250 000 y una empresa con S/ 900 000, con posibilidad de consorcio.
2. **Ejecución.** Evalúe la experiencia y lea el motivo.
3. **Comprobación.** El estado indica insuficiencia, ambas cifras y la posibilidad de complementar con un socio. Queda amarillo.

**Resultado.** 1 caso aprobado.

**Contexto en la aplicación o en los datos.**

Motivo de la facturación insuficiente.

![UT-129 · Motivo de la facturación insuficiente](capturas/ut-129-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-129 · Extracto del resultado de pytest](capturas/ut-129-resultado-pytest.webp)

<a name="ut-130"></a>

### UT-130 Sin analisis se mantiene la lectura anterior

**Código.** [test_requisitos_analizados.py#L201](../../../../../app/tests/test_requisitos_analizados.py#L201-L203)
**Selector.** `app/tests/test_requisitos_analizados.py::test_sin_analisis_se_mantiene_la_lectura_anterior`

1. **Preparación.** Prepare una convocatoria con requisitos de la lectura anterior y un análisis nuevo vacío.
2. **Ejecución.** Intente incorporar los datos del nuevo análisis.
3. **Comprobación.** Se mantiene el requisito anterior con su identificador y sin añadirle un dato inexistente.

**Resultado.** 1 caso aprobado.

**Resultado en el registro de pytest del 16/12/2026.**

![UT-130 · Extracto del resultado de pytest](capturas/ut-130-resultado-pytest.webp)

<a name="ut-131"></a>

### UT-131 Sin consorcio la experiencia que no alcanza es rojo

**Código.** [test_requisitos_analizados.py#L122](../../../../../app/tests/test_requisitos_analizados.py#L122-L125)
**Selector.** `app/tests/test_requisitos_analizados.py::test_sin_consorcio_la_experiencia_que_no_alcanza_es_rojo`

1. **Preparación.** Prepare una convocatoria con experiencia insuficiente y bases que no permiten consorcio.
2. **Ejecución.** Evalúe la elegibilidad.
3. **Comprobación.** El semáforo queda rojo.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** La evaluación explica cuándo la experiencia resulta insuficiente y muestra si un socio puede aportar.

![UT-131 · Pantalla del recorrido asociado](capturas/ut-129-web-01.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-131 · Extracto del resultado de pytest](capturas/ut-131-resultado-pytest.webp)

<a name="ut-132"></a>

### UT-132 Sin monto sugiere preguntarlo en consultas mientras haya plazo

**Código.** [test_requisitos_analizados.py#L193](../../../../../app/tests/test_requisitos_analizados.py#L193-L198)
**Selector.** `app/tests/test_requisitos_analizados.py::test_sin_monto_sugiere_preguntarlo_en_consultas_mientras_haya_plazo`

1. **Preparación.** Prepare un servicio sin monto y un cronograma de consultas con fecha abierta o vencida.
2. **Ejecución.** Evalúe ambos cronogramas y lea el control de monto.
3. **Comprobación.** La sugerencia de consultar el monto aparece con plazo abierto y se omite cuando vence.

**Resultado.** 1 caso aprobado.

**Contexto visual en la web.** El detalle muestra el monto de la convocatoria y la explicación de las garantías aplicables.

![UT-132 · Pantalla del recorrido asociado](capturas/ut-123-web-03.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-132 · Extracto del resultado de pytest](capturas/ut-132-resultado-pytest.webp)

<a name="ut-133"></a>

### UT-133 Datos del asistente conservan el perfil de entrada

**Código.** [test_servicios_unitarios.py#L54](../../../../scripts/pruebas/01_unitarias/pruebas/test_servicios_unitarios.py#L54-L60)
**Selector.** `metricas_y_pruebas/scripts/pruebas/01_unitarias/pruebas/test_servicios_unitarios.py::test_datos_del_asistente_conservan_el_perfil_de_entrada`

1. **Preparación.** Prepare un perfil ficticio y seis mensajes sobre RNP, ventas al Estado, rubro y experiencia declarada.
2. **Ejecución.** Extraiga actualizaciones de cada mensaje y compare el perfil original.
3. **Comprobación.** Se recupera el campo esperado, se conserva el nombre y el perfil de entrada queda intacto.

**Resultado.** 6 casos aprobados.

**Contexto en la aplicación o en los datos.**

#### Consulta al asistente por la convocatoria 1271726

**Fecha de la evidencia.** 4 de diciembre de 2026.

Abrir el asistente, enviar la consulta con el código de la convocatoria y leer el resumen antes de abrir «Ver detalle». La respuesta identifica una convocatoria que requiere atención y recomienda revisar el rubro y el personal clave.

![Consulta al asistente por la convocatoria 1271726](capturas/respuesta-del-asistente.webp)

Elegibilidad - Asistente - Consulta de la convocatoria 1271726.

![UT-133 · Elegibilidad - Asistente - Consulta de la convocatoria 1271726](capturas/ut-133-web-01.webp)

Evaluación de la convocatoria 1271726.

![UT-133 · Evaluación de la convocatoria 1271726](capturas/ut-133-web-02.webp)

**Resultado en el registro de pytest del 16/12/2026.**

![UT-133 · Extracto del resultado de pytest](capturas/ut-133-resultado-pytest.webp)
