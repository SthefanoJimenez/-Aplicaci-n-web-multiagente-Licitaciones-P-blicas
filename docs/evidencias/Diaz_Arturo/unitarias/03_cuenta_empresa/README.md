# Pruebas unitarias de Cuenta y empresa

[Ver las capturas y los resultados por ficha](galeria.md).

**Responsable.** Arturo Díaz Pretell, grupo 16, Taller Integrador I.

## Descripción del caso de prueba

**Escenario.** Contraseñas, perfil, RUC, fechas de documentos, personal, consorcios y experiencia empresarial.

**Casos de uso.** UC-06, UC-07, UC-08, UC-09, UC-10 y UC-18.

**Datos de entrada y entorno.** Incluye datos ficticios de empresa, documentos de prueba y respuestas simuladas de MiAPI. Las comprobaciones de plataforma usan procesos locales. Python 3.12.16 y pytest 9.1.1. El ejecutor prepara SQLite temporal.

## Procedimiento de reproducción

1. Siga la [preparación del entorno](../README.md#preparación-y-ejecución) y permanezca en la raíz del proyecto.
2. Ejecute el comando del módulo.

```powershell
python scripts/probar_cambios_local.py '@docs/evidencias/Diaz_Arturo/unitarias/03_cuenta_empresa/seleccion.txt' -vv --color=no
```

3. Compruebe los estados y el resumen de la consola. Para una prueba individual, use el selector de su ficha en lugar del archivo de selección. Las variantes se detallan en la matriz de resultados.

## Resultados entregados

El 13 de diciembre de 2026 pasaron 65 casos, con 35 subpruebas y sin fallos ni omisiones. La ejecución independiente duró 14.19 s.

[Selección](seleccion.txt) · [Matriz de resultados](casos.csv) · [Salida de pytest](salida.txt) · [JUnit](resultado.xml).

## Evidencias visuales de la aplicación

Capturas aportadas por Arturo Díaz. Ilustran la operación o la fuente que motivó la prueba. El registro de pytest documenta la ejecución automatizada.

### Fechas de vigencia de un documento RNP de prueba

**Fecha de la evidencia.** 28 de noviembre de 2026.

Abrir «Documentos de mi empresa» y elegir editar el RNP de prueba. Completar la fecha de inicio y revisar la fecha de vencimiento antes de guardar. La pantalla muestra inicio 01/11/2026 y vencimiento 31/12/2027. Las flechas señalan el campo editado y el botón «Guardar cambios».

![Fechas de vigencia de un documento RNP de prueba](capturas/editar-vigencia-rnp.png)

### Entrada larga en el nombre de empresa

**Fecha de la evidencia.** 4 de diciembre de 2026.

Abrir el formulario de empresa y escribir una cadena extensa en el campo «Nombre de la empresa». El recorte muestra la cadena visible en el campo durante la comprobación. El resultado del servidor se consulta en el registro de las pruebas automatizadas.

![Entrada larga en el nombre de empresa](capturas/entrada-nombre-empresa.png)

## Fichas por función de prueba

| Caso | Código | Casos aprobados |
| --- | --- | ---: |
| UT-052 | [test_hu012_consorcio.py#L54](../../../../../app/tests/test_hu012_consorcio.py#L54-L63) | 1 |
| UT-053 | [test_hu012_consorcio.py#L110](../../../../../app/tests/test_hu012_consorcio.py#L110-L111) | 6 |
| UT-054 | [test_hu012_consorcio.py#L82](../../../../../app/tests/test_hu012_consorcio.py#L82-L86) | 1 |
| UT-055 | [test_hu012_consorcio.py#L66](../../../../../app/tests/test_hu012_consorcio.py#L66-L71) | 1 |
| UT-056 | [test_hu012_consorcio.py#L74](../../../../../app/tests/test_hu012_consorcio.py#L74-L79) | 1 |
| UT-057 | [test_hu012_consorcio.py#L114](../../../../../app/tests/test_hu012_consorcio.py#L114-L120) | 1 |
| UT-058 | [test_miapi_ruc_unitario.py#L16](../pruebas/test_miapi_ruc_unitario.py#L16-L35) | 1 |
| UT-059 | [test_miapi_ruc_unitario.py#L64](../pruebas/test_miapi_ruc_unitario.py#L64-L73) | 4 |
| UT-060 | [test_miapi_ruc_unitario.py#L48](../pruebas/test_miapi_ruc_unitario.py#L48-L55) | 1 |
| UT-061 | [test_miapi_ruc_unitario.py#L38](../pruebas/test_miapi_ruc_unitario.py#L38-L45) | 1 |
| UT-062 | [test_password_recovery.py#L189](../../../../../app/tests/test_password_recovery.py#L189-L209) | 1 |
| UT-063 | [test_password_recovery.py#L226](../../../../../app/tests/test_password_recovery.py#L226-L228) | 1 |
| UT-064 | [test_password_recovery.py#L165](../../../../../app/tests/test_password_recovery.py#L165-L179) | 1 |
| UT-065 | [test_pdf_validation_plataformas.py#L59](../../../../../app/tests/test_pdf_validation_plataformas.py#L59-L73) | 1 |
| UT-066 | [test_pdf_validation_plataformas.py#L76](../../../../../app/tests/test_pdf_validation_plataformas.py#L76-L85) | 1 |
| UT-067 | [test_pdf_validation_plataformas.py#L47](../../../../../app/tests/test_pdf_validation_plataformas.py#L47-L49) | 1 |
| UT-068 | [test_pdf_validation_plataformas.py#L41](../../../../../app/tests/test_pdf_validation_plataformas.py#L41-L44) | 1 |
| UT-069 | [test_pdf_validation_plataformas.py#L52](../../../../../app/tests/test_pdf_validation_plataformas.py#L52-L55) | 1 |
| UT-070 | [test_personal_fichas.py#L149](../../../../../app/tests/test_personal_fichas.py#L149-L152) | 1 |
| UT-071 | [test_personal_fichas.py#L141](../../../../../app/tests/test_personal_fichas.py#L141-L146) | 1 |
| UT-072 | [test_personal_fichas.py#L155](../../../../../app/tests/test_personal_fichas.py#L155-L159) | 1 |
| UT-073 | [test_personal_fichas.py#L172](../../../../../app/tests/test_personal_fichas.py#L172-L176) | 1 |
| UT-074 | [test_profile_fields.py#L15](../../../../../app/tests/test_profile_fields.py#L15-L18) | 1 |
| UT-075 | [test_profile_fields.py#L7](../../../../../app/tests/test_profile_fields.py#L7-L13) | 1 |
| UT-076 | [test_profile_fields.py#L20](../../../../../app/tests/test_profile_fields.py#L20-L23) | 1 |
| UT-077 | [test_profile_fields.py#L25](../../../../../app/tests/test_profile_fields.py#L25-L29) | 1 |
| UT-078 | [test_servicios_unitarios.py#L72](../pruebas/test_servicios_unitarios.py#L72-L85) | 2 |
| UT-079 | [test_servicios_unitarios.py#L64](../pruebas/test_servicios_unitarios.py#L64-L68) | 3 |
| UT-080 | [test_servicios_unitarios.py#L20](../pruebas/test_servicios_unitarios.py#L20-L21) | 6 |
| UT-081 | [test_taller_s14.py#L53](../../../../../app/tests/test_taller_s14.py#L53-L58) | 1 |
| UT-082 | [test_taller_s14.py#L47](../../../../../app/tests/test_taller_s14.py#L47-L50) | 10 |
| UT-083 | [test_taller_s14.py#L61](../../../../../app/tests/test_taller_s14.py#L61-L64) | 1 |
| UT-084 | [test_validaciones_empresa_unitarias.py#L21](../pruebas/test_validaciones_empresa_unitarias.py#L21-L28) | 1 |
| UT-085 | [test_validaciones_empresa_unitarias.py#L17](../pruebas/test_validaciones_empresa_unitarias.py#L17-L18) | 3 |
| UT-086 | [test_validaciones_empresa_unitarias.py#L37](../pruebas/test_validaciones_empresa_unitarias.py#L37-L39) | 4 |

### UT-052 Caso de aceptacion 30 30 y 50 mil cubren una base de 100 mil

**Código.** [test_hu012_consorcio.py#L54](../../../../../app/tests/test_hu012_consorcio.py#L54-L63)
**Selector.** `app/tests/test_hu012_consorcio.py::test_caso_de_aceptacion_30_30_y_50_mil_cubren_una_base_de_100_mil`

1. **Preparación.** Prepare tres empresas que facturan S/ 30 000, S/ 30 000 y S/ 50 000 y un requisito de S/ 100 000.
2. **Ejecución.** Evalúe el consorcio indicando cuál es la empresa propia.
3. **Comprobación.** El total de S/ 110 000 cumple y ninguna empresa cumple por sí sola. Los aportes son 27,3 %, 27,3 % y 45,5 %.

**Resultado.** 1 caso aprobado.

### UT-053 Montos de las bases en distintos formatos

**Código.** [test_hu012_consorcio.py#L110](../../../../../app/tests/test_hu012_consorcio.py#L110-L111)
**Selector.** `app/tests/test_hu012_consorcio.py::test_montos_de_las_bases_en_distintos_formatos`

1. **Preparación.** Prepare seis importes con decimales y separadores de miles de distintos formatos.
2. **Ejecución.** Convierta los textos a montos decimales.
3. **Comprobación.** Cada monto coincide con el valor exacto de la variante.

**Resultado.** 6 casos aprobados.

### UT-054 Sin requisitos no hay evaluacion y cuando la empresa sola cumple se indica

**Código.** [test_hu012_consorcio.py#L82](../../../../../app/tests/test_hu012_consorcio.py#L82-L86)
**Selector.** `app/tests/test_hu012_consorcio.py::test_sin_requisitos_no_hay_evaluacion_y_cuando_la_empresa_sola_cumple_se_indica`

1. **Preparación.** Prepare dos empresas. La propia tiene S/ 200 000 en contratos similares y cinco años de experiencia.
2. **Ejecución.** Evalúe sin requisitos y luego con S/ 150 000 y dos años de experiencia exigidos.
3. **Comprobación.** Sin requisitos no hay evaluación. Con requisitos cumplen la empresa propia y el consorcio.

**Resultado.** 1 caso aprobado.

### UT-055 Suma ventas facturado y personal pero toma el mayor de los anios

**Código.** [test_hu012_consorcio.py#L66](../../../../../app/tests/test_hu012_consorcio.py#L66-L71)
**Selector.** `app/tests/test_hu012_consorcio.py::test_suma_ventas_facturado_y_personal_pero_toma_el_mayor_de_los_anios`

1. **Preparación.** Prepare dos perfiles con ventas, facturación, años y cargos definidos.
2. **Ejecución.** Combine los perfiles del consorcio.
3. **Comprobación.** Se obtienen S/ 15 000 en ventas, S/ 120 000 en contratos y tres cargos. Para años se toma el máximo, siete.

**Resultado.** 1 caso aprobado.

### UT-056 Una integrante sin perfil no se suma y se avisa

**Código.** [test_hu012_consorcio.py#L74](../../../../../app/tests/test_hu012_consorcio.py#L74-L79)
**Selector.** `app/tests/test_hu012_consorcio.py::test_una_integrante_sin_perfil_no_se_suma_y_se_avisa`

1. **Preparación.** Prepare una empresa con S/ 60 000 de ventas y otra sin perfil. Exija S/ 50 000.
2. **Ejecución.** Evalúe el consorcio tomando como propia la empresa sin perfil.
3. **Comprobación.** El total conserva solo S/ 60 000. Se identifica la empresa sin perfil y su aporte individual queda ausente.

**Resultado.** 1 caso aprobado.

### UT-057 Valida los requisitos escritos por el usuario

**Código.** [test_hu012_consorcio.py#L114](../../../../../app/tests/test_hu012_consorcio.py#L114-L120)
**Selector.** `app/tests/test_hu012_consorcio.py::test_valida_los_requisitos_escritos_por_el_usuario`

1. **Preparación.** Prepare ventas válidas, un importe con coma decimal, 300 años y un importe con miles no admitidos.
2. **Ejecución.** Valide los campos del requisito escrito por el usuario.
3. **Comprobación.** Se normaliza lo válido. Se marca cada campo inválido con su error y se conserva la entrada para corregirla.

**Resultado.** 1 caso aprobado.

### UT-058 Consulta envia bearer y devuelve los campos del perfil

**Código.** [test_miapi_ruc_unitario.py#L16](../pruebas/test_miapi_ruc_unitario.py#L16-L35)
**Selector.** `docs/evidencias/Diaz_Arturo/unitarias/pruebas/test_miapi_ruc_unitario.py::test_consulta_envia_bearer_y_devuelve_los_campos_del_perfil`

1. **Preparación.** Simule el proveedor de RUC con un JSON de una empresa ficticia y configure un token de prueba.
2. **Ejecución.** Ejecute la consulta del RUC interceptando el GET y su tiempo de espera.
3. **Comprobación.** La consulta usa la cabecera de autorización y devuelve RUC, razón social limpia, estado y condición.

**Resultado.** 1 caso aprobado.

### UT-059 Error del proveedor se convierte en un mensaje para el perfil

**Código.** [test_miapi_ruc_unitario.py#L64](../pruebas/test_miapi_ruc_unitario.py#L64-L73)
**Selector.** `docs/evidencias/Diaz_Arturo/unitarias/pruebas/test_miapi_ruc_unitario.py::test_error_del_proveedor_se_convierte_en_un_mensaje_para_el_perfil`

1. **Preparación.** Simule cuatro respuestas de error del proveedor: 404, 422, 429 y 401.
2. **Ejecución.** Ejecute la consulta por separado con cada error remoto.
3. **Comprobación.** Se informa el mensaje correspondiente y se devuelven los estados locales 404, 404, 429 y 503.

**Resultado.** 4 casos aprobados.

### UT-060 Respuesta con otro ruc se descarta

**Código.** [test_miapi_ruc_unitario.py#L48](../pruebas/test_miapi_ruc_unitario.py#L48-L55)
**Selector.** `docs/evidencias/Diaz_Arturo/unitarias/pruebas/test_miapi_ruc_unitario.py::test_respuesta_con_otro_ruc_se_descarta`

1. **Preparación.** Haga que el proveedor simulado devuelva un RUC diferente del solicitado.
2. **Ejecución.** Consulte el identificador de prueba.
3. **Comprobación.** Se descarta el dato que no corresponde y se informa estado 503.

**Resultado.** 1 caso aprobado.

### UT-061 Ruc incompleto se rechaza sin llamar al proveedor

**Código.** [test_miapi_ruc_unitario.py#L38](../pruebas/test_miapi_ruc_unitario.py#L38-L45)
**Selector.** `docs/evidencias/Diaz_Arturo/unitarias/pruebas/test_miapi_ruc_unitario.py::test_ruc_incompleto_se_rechaza_sin_llamar_al_proveedor`

1. **Preparación.** Use un RUC de diez cifras y una función que detecta llamadas inesperadas al proveedor.
2. **Ejecución.** Ejecute la consulta de RUC.
3. **Comprobación.** La entrada se rechaza con estado 400 sin abrir la conexión.

**Resultado.** 1 caso aprobado.

### UT-062 Https email transport for render free

**Código.** [test_password_recovery.py#L189](../../../../../app/tests/test_password_recovery.py#L189-L209)
**Selector.** `app/tests/test_password_recovery.py::test_https_email_transport_for_render_free`

1. **Preparación.** Configure el transporte HTTPS con credenciales ficticias y una respuesta local de éxito.
2. **Ejecución.** Solicite un correo de recuperación e inspeccione el POST simulado.
3. **Comprobación.** Se comprueban destino, autorización, remitente, receptor, plazo y enlace de recuperación en el mensaje.

**Resultado.** 1 caso aprobado.

### UT-063 Https transport requires key and does not fall back to smtp

**Código.** [test_password_recovery.py#L226](../../../../../app/tests/test_password_recovery.py#L226-L228)
**Selector.** `app/tests/test_password_recovery.py::test_https_transport_requires_key_and_does_not_fall_back_to_smtp`

1. **Preparación.** Seleccione el transporte HTTPS sin configurar su clave.
2. **Ejecución.** Lea los ajustes del servicio de correo.
3. **Comprobación.** La configuración resulta ausente y la selección no cambia a SMTP.

**Resultado.** 1 caso aprobado.

### UT-064 Smtp tls and fixed fragment link

**Código.** [test_password_recovery.py#L165](../../../../../app/tests/test_password_recovery.py#L165-L179)
**Selector.** `app/tests/test_password_recovery.py::test_smtp_tls_and_fixed_fragment_link`

1. **Preparación.** Configure un transporte SMTP simulado, un receptor y un identificador ficticio.
2. **Ejecución.** Solicite un correo de recuperación y capture sus operaciones y contenido.
3. **Comprobación.** Se abre la conexión, se activa TLS, se autentica y se genera el enlace fijo con el identificador en el fragmento.

**Resultado.** 1 caso aprobado.

### UT-065 El validador cuenta paginas aunque setrlimit falle como en macos

**Código.** [test_pdf_validation_plataformas.py#L59](../../../../../app/tests/test_pdf_validation_plataformas.py#L59-L73)
**Selector.** `app/tests/test_pdf_validation_plataformas.py::test_el_validador_cuenta_paginas_aunque_setrlimit_falle_como_en_macos`

1. **Preparación.** Genere un PDF vacío de tres páginas y simule que el sistema rechaza fijar límites de recursos.
2. **Ejecución.** Pase el PDF al validador real en un proceso separado.
3. **Comprobación.** El proceso termina correctamente e informa tres páginas. En Windows se omite este escenario.

**Resultado.** 1 caso aprobado.

Pytest omite esta variante en Windows por la dependencia del módulo `resource`.

### UT-066 El validador cuenta paginas sin resource como en windows

**Código.** [test_pdf_validation_plataformas.py#L76](../../../../../app/tests/test_pdf_validation_plataformas.py#L76-L85)
**Selector.** `app/tests/test_pdf_validation_plataformas.py::test_el_validador_cuenta_paginas_sin_resource_como_en_windows`

1. **Preparación.** Genere un PDF vacío de tres páginas y simule que el módulo de recursos de Unix está ausente.
2. **Ejecución.** Ejecute el validador en un proceso separado con ese PDF.
3. **Comprobación.** El proceso termina correctamente e informa tres páginas.

**Resultado.** 1 caso aprobado.

### UT-067 En linux limita memoria y cpu

**Código.** [test_pdf_validation_plataformas.py#L47](../../../../../app/tests/test_pdf_validation_plataformas.py#L47-L49)
**Selector.** `app/tests/test_pdf_validation_plataformas.py::test_en_linux_limita_memoria_y_cpu`

1. **Preparación.** Prepare un módulo de recursos simulado que acepta llamadas.
2. **Ejecución.** Aplique los límites de recursos para Linux.
3. **Comprobación.** Se aplican los límites de memoria y CPU.

**Resultado.** 1 caso aprobado.

### UT-068 En macos no limita la memoria y si el cpu

**Código.** [test_pdf_validation_plataformas.py#L41](../../../../../app/tests/test_pdf_validation_plataformas.py#L41-L44)
**Selector.** `app/tests/test_pdf_validation_plataformas.py::test_en_macos_no_limita_la_memoria_y_si_el_cpu`

1. **Preparación.** Prepare un módulo de recursos simulado y seleccione macOS.
2. **Ejecución.** Aplique los límites y lea las llamadas registradas.
3. **Comprobación.** Solo se solicita y se aplica el límite de CPU.

**Resultado.** 1 caso aprobado.

### UT-069 Si el sistema rechaza un limite se aplican los demas

**Código.** [test_pdf_validation_plataformas.py#L52](../../../../../app/tests/test_pdf_validation_plataformas.py#L52-L55)
**Selector.** `app/tests/test_pdf_validation_plataformas.py::test_si_el_sistema_rechaza_un_limite_se_aplican_los_demas`

1. **Preparación.** Simule el rechazo de memoria y luego el rechazo de ambos límites.
2. **Ejecución.** Aplique los límites de Linux a cada simulación.
3. **Comprobación.** En la primera se aplica CPU. Cuando ambos se rechazan, la lista de límites aplicados queda vacía.

**Resultado.** 1 caso aprobado.

### UT-070 Con curriculum y constancia vigente el cargo queda sustentado

**Código.** [test_personal_fichas.py#L149](../../../../../app/tests/test_personal_fichas.py#L149-L152)
**Selector.** `app/tests/test_personal_fichas.py::test_con_curriculum_y_constancia_vigente_el_cargo_queda_sustentado`

1. **Preparación.** Prepare un cargo declarado con CV y constancia vigente.
2. **Ejecución.** Evalúe la convocatoria con ese personal como sustento del cargo.
3. **Comprobación.** El motivo deja de pedir sustento o de mencionar el cargo como pendiente.

**Resultado.** 1 caso aprobado.

### UT-071 Sin sustento el cargo queda por sustentar

**Código.** [test_personal_fichas.py#L141](../../../../../app/tests/test_personal_fichas.py#L141-L146)
**Selector.** `app/tests/test_personal_fichas.py::test_sin_sustento_el_cargo_queda_por_sustentar`

1. **Preparación.** Prepare un cargo declarado sin documentos de sustento.
2. **Ejecución.** Evalúe la convocatoria y lea la verificación del cargo.
3. **Comprobación.** El estado queda pendiente e indica qué documentos faltan en Personal clave.

**Resultado.** 1 caso aprobado.

### UT-072 Un documento que no coincide se avisa

**Código.** [test_personal_fichas.py#L155](../../../../../app/tests/test_personal_fichas.py#L155-L159)
**Selector.** `app/tests/test_personal_fichas.py::test_un_documento_que_no_coincide_se_avisa`

1. **Preparación.** Prepare evidencias de un cargo con una discrepancia de especialidad registrada.
2. **Ejecución.** Evalúe la convocatoria con esa persona y consulte el motivo resultante.
3. **Comprobación.** Aparece el aviso con la discrepancia que se debe revisar.

**Resultado.** 1 caso aprobado.

### UT-073 Una constancia vencida se pide vigente

**Código.** [test_personal_fichas.py#L172](../../../../../app/tests/test_personal_fichas.py#L172-L176)
**Selector.** `app/tests/test_personal_fichas.py::test_una_constancia_vencida_se_pide_vigente`

1. **Preparación.** Prepare un CV, una constancia vencida y un requisito de colegiatura y experiencia.
2. **Ejecución.** Calcule el sustento faltante del personal.
3. **Comprobación.** Se pide solamente la constancia de habilidad vigente.

**Resultado.** 1 caso aprobado.

### UT-074 Experience rejects fractions negative values and letters

**Código.** [test_profile_fields.py#L15](../../../../../app/tests/test_profile_fields.py#L15-L18)
**Selector.** `app/tests/test_profile_fields.py::ProfileRulesTest::test_experience_rejects_fractions_negative_values_and_letters`

1. **Preparación.** Prepare siete entradas de años vacías, fraccionarias, negativas, con letras, notación exponencial o dígitos ajenos al formato admitido.
2. **Ejecución.** Valide la experiencia del perfil en una subprueba por entrada.
3. **Comprobación.** Cada valor produce un error.

**Resultado.** 1 caso aprobado.

### UT-075 Experience uses an inclusive integer range

**Código.** [test_profile_fields.py#L7](../../../../../app/tests/test_profile_fields.py#L7-L13)
**Selector.** `app/tests/test_profile_fields.py::ProfileRulesTest::test_experience_uses_an_inclusive_integer_range`

1. **Preparación.** Prepare cinco enteros de 0 a 200 y seis variantes superiores, incluida una cadena muy larga.
2. **Ejecución.** Valide cada número de años en una subprueba.
3. **Comprobación.** El intervalo incluye 0 y 200. Los valores superiores informan «Fuera de rango».

**Resultado.** 1 caso aprobado.

### UT-076 Rubros accepts names codes and mixed comma lists

**Código.** [test_profile_fields.py#L20](../../../../../app/tests/test_profile_fields.py#L20-L23)
**Selector.** `app/tests/test_profile_fields.py::ProfileRulesTest::test_rubros_accepts_names_codes_and_mixed_comma_lists`

1. **Preparación.** Prepare seis rubros como nombres, códigos y listas mixtas separadas por comas.
2. **Ejecución.** Valide cada entrada en su subprueba.
3. **Comprobación.** Las seis entradas se aceptan sin mensaje de error.

**Resultado.** 1 caso aprobado.

### UT-077 Rubros rejects invalid list items even with a valid neighbor

**Código.** [test_profile_fields.py#L25](../../../../../app/tests/test_profile_fields.py#L25-L29)
**Selector.** `app/tests/test_profile_fields.py::ProfileRulesTest::test_rubros_rejects_invalid_list_items_even_with_a_valid_neighbor`

1. **Preparación.** Prepare once entradas con separadores incorrectos, caracteres inválidos o longitud excesiva, incluso junto a un rubro válido.
2. **Ejecución.** Valide cada lista de rubros en una subprueba.
3. **Comprobación.** Cada lista produce un error.

**Resultado.** 1 caso aprobado.

### UT-078 Experiencia de empresa valida y normaliza monto

**Código.** [test_servicios_unitarios.py#L72](../pruebas/test_servicios_unitarios.py#L72-L85)
**Selector.** `docs/evidencias/Diaz_Arturo/unitarias/pruebas/test_servicios_unitarios.py::test_experiencia_de_empresa_valida_y_normaliza_monto`

1. **Preparación.** Prepare un contrato de servicio con fecha fija y dos formatos de importe, uno válido y otro con separador de miles.
2. **Ejecución.** Valide ambos registros de experiencia.
3. **Comprobación.** Se conserva la fecha. El importe válido se normaliza y el inválido se marca en el campo de monto.

**Resultado.** 2 casos aprobados.

### UT-079 Experiencia del personal se convierte a meses

**Código.** [test_servicios_unitarios.py#L64](../pruebas/test_servicios_unitarios.py#L64-L68)
**Selector.** `docs/evidencias/Diaz_Arturo/unitarias/pruebas/test_servicios_unitarios.py::test_experiencia_del_personal_se_convierte_a_meses`

1. **Preparación.** Prepare un perfil profesional con dos años y 0, 11 o 12 meses.
2. **Ejecución.** Valide por separado los tres valores.
3. **Comprobación.** Se obtienen 24 y 35 meses para los dos primeros. El valor 12 genera un error de experiencia.

**Resultado.** 3 casos aprobados.

### UT-080 Ruc valida el formato del perfil

**Código.** [test_servicios_unitarios.py#L20](../pruebas/test_servicios_unitarios.py#L20-L21)
**Selector.** `docs/evidencias/Diaz_Arturo/unitarias/pruebas/test_servicios_unitarios.py::test_ruc_valida_el_formato_del_perfil`

1. **Preparación.** Prepare seis variantes de RUC, incluida una cadena de once cifras, otras longitudes, espacio, dígitos de ancho completo y un número entero.
2. **Ejecución.** Valide el formato de cada entrada.
3. **Comprobación.** Solo se acepta la cadena de once cifras en el formato admitido.

**Resultado.** 6 casos aprobados.

### UT-081 La busqueda por palabras clave

**Código.** [test_taller_s14.py#L53](../../../../../app/tests/test_taller_s14.py#L53-L58)
**Selector.** `app/tests/test_taller_s14.py::test_la_busqueda_por_palabras_clave`

1. **Preparación.** Prepare una convocatoria de cámaras y otra de seguridad y vigilancia.
2. **Ejecución.** Busque palabras afines, alternativas separadas por comas y términos ajenos.
3. **Comprobación.** Solo coinciden las consultas pertinentes a videovigilancia o cámaras.

**Resultado.** 1 caso aprobado.

### UT-082 La experiencia elige las convocatorias parecidas

**Código.** [test_taller_s14.py#L47](../../../../../app/tests/test_taller_s14.py#L47-L50)
**Selector.** `app/tests/test_taller_s14.py::test_la_experiencia_elige_las_convocatorias_parecidas`

1. **Preparación.** Prepare un historial de experiencia y diez títulos de convocatorias, seis ajenos a la empresa y cuatro afines.
2. **Ejecución.** Genere términos de búsqueda y elija la mejor coincidencia por título.
3. **Comprobación.** Se distingue coincidencia por experiencia, por palabra clave y ausencia de coincidencia.

**Resultado.** 10 casos aprobados.

### UT-083 Solo suman los contratos parecidos y del mismo objeto

**Código.** [test_taller_s14.py#L61](../../../../../app/tests/test_taller_s14.py#L61-L64)
**Selector.** `app/tests/test_taller_s14.py::test_solo_suman_los_contratos_parecidos_y_del_mismo_objeto`

1. **Preparación.** Prepare la misma convocatoria de instalación de cámaras y un historial de contratos.
2. **Ejecución.** Calcule el monto de experiencia filtrando por servicios y luego por bienes.
3. **Comprobación.** Los contratos de servicios afines suman S/ 150 000 y la consulta por bienes devuelve cero.

**Resultado.** 1 caso aprobado.

### UT-084 Fecha de vencimiento anterior al inicio es invalida

**Código.** [test_validaciones_empresa_unitarias.py#L21](../pruebas/test_validaciones_empresa_unitarias.py#L21-L28)
**Selector.** `docs/evidencias/Diaz_Arturo/unitarias/pruebas/test_validaciones_empresa_unitarias.py::test_fecha_de_vencimiento_anterior_al_inicio_es_invalida`

1. **Preparación.** Prepare una ficha con inicio el 1 de noviembre y vencimiento el 31 de octubre.
2. **Ejecución.** Valide los metadatos del documento.
3. **Comprobación.** El campo de vencimiento informa que la fecha no puede preceder al inicio.

**Resultado.** 1 caso aprobado.

### UT-085 Politica de contrasena del registro

**Código.** [test_validaciones_empresa_unitarias.py#L17](../pruebas/test_validaciones_empresa_unitarias.py#L17-L18)
**Selector.** `docs/evidencias/Diaz_Arturo/unitarias/pruebas/test_validaciones_empresa_unitarias.py::test_politica_de_contrasena_del_registro`

1. **Preparación.** Prepare contraseñas ficticias en tres variantes: válida, sin símbolo y con confirmación distinta.
2. **Ejecución.** Aplique la validación de registro a cada variante.
3. **Comprobación.** La válida queda sin errores. Las otras señalan el campo de contraseña o el de confirmación, según el caso.

**Resultado.** 3 casos aprobados.

### UT-086 Vigencia del documento incluye el ultimo dia

**Código.** [test_validaciones_empresa_unitarias.py#L37](../pruebas/test_validaciones_empresa_unitarias.py#L37-L39)
**Selector.** `docs/evidencias/Diaz_Arturo/unitarias/pruebas/test_validaciones_empresa_unitarias.py::test_vigencia_del_documento_incluye_el_ultimo_dia`

1. **Preparación.** Prepare un documento vigente del 1 al 30 de noviembre y cuatro fechas de evaluación.
2. **Ejecución.** Calcule su estado antes del inicio, al inicio, al vencer y al día siguiente.
3. **Comprobación.** Se obtiene futura, vigente, vigente y vencida en ese orden.

**Resultado.** 4 casos aprobados.
