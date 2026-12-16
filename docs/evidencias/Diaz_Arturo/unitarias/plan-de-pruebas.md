# Plan de pruebas unitarias de LicitaFácil

Taller Integrador I, UPAO. Grupo 16. Responsable: Arturo José Díaz Pretell.

## Objetivo y alcance

Comprobar las reglas y funciones de LicitaFácil con entradas controladas, salidas esperadas y resultados que puedan reproducirse.

La suite usa datos versionados, bases SQLite temporales y respuestas simuladas de servicios externos. Se comprueban salidas normales, entradas límite y manejo de errores. Las capturas del despliegue muestran el recorrido de interfaz asociado a cada módulo.

## Matriz de ejecución

| Módulo | Funciones | Variantes aprobadas | Subpruebas aprobadas |
|---|---:|---:|---:|
| [Mercado](01_mercado/README.md) | 39 | 52 | 0 |
| [Convocatorias](02_convocatorias/README.md) | 12 | 37 | 0 |
| [Cuenta y empresa](03_cuenta_empresa/README.md) | 35 | 65 | 35 |
| [Elegibilidad y asistente](04_elegibilidad_asistente/README.md) | 47 | 68 | 0 |
| [Actualización de convocatorias](05_actualizacion_convocatorias/README.md) | 44 | 59 | 0 |
| **Total** | **177** | **281** | **35** |

El 16 de diciembre de 2026, sobre la revisión 5f8c57f, la ejecución verificó 281 variantes de las 177 funciones del plan y 35 subpruebas. También aprobó dos pruebas complementarias de lectura paralela. La salida conjunta registró 283 casos aprobados, 35 subpruebas aprobadas y 14,23 s con Python 3.12.16 y pytest 9.1.1.

## Criterios de aceptación

Una prueba se aprueba si cumple las aserciones de su ficha. Un caso fallido se registra con el selector, la revisión y el resultado observado. Se considera terminada la ejecución cuando se verifican los cinco módulos, se conservan su salida y su reporte JUnit y se documentan las incidencias.

## Preparación y ejecución

Siga la [preparación con Python 3.12 y los comandos reproducibles](README.md#preparación-y-ejecución). Cada módulo contiene su selección de pytest y el CSV con el detalle de las variantes.

La [salida de la nueva ejecución](salida-2026-12-16.txt) y el [reporte JUnit](resultado-2026-12-16.xml) documentan la revisión verificada.

## Escenarios representativos

- **UT-035, Mercado con y sin filtro.** El panorama filtrado por La Libertad conserva solo las compras y lugares correspondientes.
- **UT-042, Formato de las bases.** Se reconocen las firmas de PDF, RAR, DOCX y ZIP. Una respuesta HTML o vacía carece de formato reconocido.
- **UT-086, Vigencia de documento.** El último día de vigencia cuenta como vigente. El documento queda vencido al día siguiente.
- **UT-087, Orientación del asistente.** Una consulta general recibe orientación sin necesidad de consultar la base de datos ni evaluar convocatorias.
- **UT-135, Actualización de un proceso.** La consolidación conserva la publicación más reciente del mismo proceso.

[Galería de evidencias por módulo](galeria-de-evidencias.md). Incluye 248 capturas de la web, del recorrido de prueba y de PowerShell, con acceso al resultado de las 177 fichas.

## Capturas de ejecución y de la web por módulo

Las imágenes de pytest reproducen líneas del registro de ejecución consolidado. Las capturas de la web oficial muestran los recorridos asociados a los módulos.

### Mercado

![Extracto real de pytest para Mercado](01_mercado/pytest-01-mercado.png)

![Captura de PowerShell del módulo Mercado. El resumen de esta ejecución en Windows muestra 52 pruebas aprobadas.](01_mercado/terminal-01-mercado.webp)

Captura de PowerShell del módulo Mercado. El resumen de esta ejecución en Windows muestra 52 pruebas aprobadas.

![Panorama con sus filtros, totales y opción de descargar el CSV](01_mercado/web-01-panorama.webp)

Panorama con sus filtros, totales y opción de descargar el CSV.

### Convocatorias

![Extracto real de pytest para Convocatorias](02_convocatorias/pytest-02-convocatorias.png)

![Listado de convocatorias vigentes filtrado por el rubro 3011](02_convocatorias/web-02-filtro-rubro-3011.webp)

Listado de convocatorias vigentes filtrado por el rubro 3011.

### Cuenta y empresa

![Extracto real de pytest para Cuenta y empresa](03_cuenta_empresa/pytest-03-cuenta-empresa.png)

![Captura de PowerShell del módulo Cuenta y empresa. El resumen de esta ejecución en Windows muestra 64 aprobadas, 1 omitida y 35 subpruebas aprobadas.](03_cuenta_empresa/terminal-03-cuenta-empresa.webp)

Captura de PowerShell del módulo Cuenta y empresa. El resumen de esta ejecución en Windows muestra 64 aprobadas, 1 omitida y 35 subpruebas aprobadas.

![Profesional ficticio registrado y formulario para adjuntar su sustento](03_cuenta_empresa/web-03-personal-clave.webp)

Profesional ficticio registrado y formulario para adjuntar su sustento.

![Comparación de experiencia y personal para una empresa de prueba y su consorcio en la convocatoria 1271726](03_cuenta_empresa/web-03-consorcio.webp)

Comparación de experiencia y personal para una empresa de prueba y su consorcio en la convocatoria 1271726.

### Elegibilidad y asistente

![Extracto real de pytest para Elegibilidad y asistente](04_elegibilidad_asistente/pytest-04-elegibilidad-asistente.png)

![Respuesta del asistente al evaluar la convocatoria 1271726](04_elegibilidad_asistente/web-04-asistente.webp)

Respuesta del asistente al evaluar la convocatoria 1271726.

### Actualización de convocatorias

![Extracto real de pytest para Actualización de convocatorias](05_actualizacion_convocatorias/pytest-05-actualizacion-convocatorias.png)

![Requisitos que la ficha muestra como extraídos de las bases, con referencia a las páginas 55 a 59](05_actualizacion_convocatorias/web-05-requisitos-bases.webp)

Requisitos que la ficha muestra como extraídos de las bases, con referencia a las páginas 55 a 59.

## Capturas de recorridos anteriores

![Selección de bien en Mercado](01_mercado/capturas/seleccion-cubso.webp)

Selección de bien en Mercado.

![Listado de convocatorias](02_convocatorias/capturas/listado-de-convocatorias.webp)

Listado de convocatorias.

![Edición de vigencia en Cuenta y empresa](03_cuenta_empresa/capturas/editar-vigencia-rnp.png)

Edición de vigencia en Cuenta y empresa.

![Respuesta del asistente](04_elegibilidad_asistente/capturas/respuesta-del-asistente.webp)

Respuesta del asistente.

![Cronograma consultado en el SEACE](05_actualizacion_convocatorias/capturas/cronograma-fuente-seace.png)

Cronograma consultado en el SEACE.

## Incidencia de descarga

La solicitud de descarga del 16 de diciembre mostró un aviso 403 del SEACE. En la ficha, LicitaFácil mostraba los requisitos de las bases y sus páginas. En la revisión posterior, la aplicación indicó que su base de datos no respondió y la ficha quedó sin acceso a la acción de descarga.
