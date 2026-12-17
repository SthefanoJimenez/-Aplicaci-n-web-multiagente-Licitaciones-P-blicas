# Pruebas funcionales de caja negra

## Qué son estas pruebas

Verifican que **cada funcionalidad cumpla con su requisito y entregue el resultado esperado**. Se recorre la aplicación como lo haría una persona: se abre una pantalla, se envía el formulario y se comprueba lo que devuelve. No se mira el código por dentro, de modo que cualquiera puede repetir los pasos a mano desde el navegador siguiendo el Excel.

Son distintas de las pruebas unitarias: aquellas prueban funciones sueltas conociendo el código; estas prueban recorridos completos de usuario desde fuera.

## Resultado de la última corrida

24 casos sobre 10 módulos, ejecutados el 17 de diciembre de 2026.

| Estado | Casos |
| --- | ---: |
| PASE | 24 |
| OBSERVADO | 0 |
| NO EJECUTADO | 0 |

30 pasos verificados en total. La corrida se hizo con la opción `--con-modelo`, de modo que los casos 10.1 y 10.2, que dependen de Gemini, también se ejecutaron.

| Módulo | Casos |
| --- | ---: |
| Cuenta y empresa | 7 |
| Identificación del bien | 3 |
| Mercado del bien | 2 |
| Costo y veredicto | 3 |
| Convocatorias vigentes | 2 |
| Documentos de la empresa | 2 |
| Seguridad transversal | 2 |
| Rubros | 1 |
| Consorcios | 1 |
| Asistente de postulación | 1 |

## Cómo se ejecutan

### Paso 1: correr las pruebas

Desde la raíz del repositorio:

```bash
python metricas_y_pruebas/scripts/pruebas/03_funcionales/funcionales.py
```

Eso es todo. No hay que levantar la aplicación, no hace falta internet ni clave del modelo, y no se toca la base de producción: el script usa el cliente de pruebas de Flask sobre dos bases SQLite temporales que se borran al terminar.

En pantalla aparece una línea por paso con su resultado, y al final el resumen. Deja **`resultados_funcionales.csv`** en esta carpeta, con una fila por paso.

### Paso 2: incluir los casos que usan el modelo

Dos casos, el 10.1 y el 10.2, dependen de Gemini. Sin clave quedan como NO EJECUTADO, con el motivo anotado. Para ejecutarlos:

```bash
python metricas_y_pruebas/scripts/pruebas/03_funcionales/funcionales.py --con-modelo
```

El script lee `GEMINI_API_KEY` de `app/.env` o del entorno. No hace falta configurar ningún dominio: la clave es solo una cadena.

Conviene saber dos cosas antes de usar esta opción. **Consume cuota del proveedor**, y **la prueba deja de ser determinista**: dos corridas pueden dar distinto sin que el sistema haya cambiado, porque la respuesta depende del modelo. Lo razonable es correr ambos modos: el normal como evidencia reproducible, y este para demostrar que esos dos flujos funcionan de punta a punta.

### Paso 3: generar el Excel

```bash
python metricas_y_pruebas/scripts/pruebas/03_funcionales/excel_funcionales.py
```

Lee `resultados_funcionales.csv` de esta carpeta y deja en ella **`casos_de_prueba.xlsx`** en la plantilla del curso. Si el CSV está en otra ruta:

```bash
python metricas_y_pruebas/scripts/pruebas/03_funcionales/excel_funcionales.py ruta/al/resultados_funcionales.csv casos_de_prueba.xlsx
```

## Cómo leer el Excel

**Hoja «Matriz de Pruebas»**: el resumen que pide la plantilla, con número de caso, caso de uso, módulo, estado, severidad y comentarios. La severidad solo se llena cuando un caso queda observado. La columna de comentarios indica qué requisito no funcional verifica cada caso.

**Hoja «Casos de Prueba»**: un bloque por caso con la cabecera (número, área, nombre, rol, asignado a y correo) y la tabla de cuatro columnas: **Workflow**, **Datos**, **Resultado Esperado** y **Resultado de la prueba**.

Esa última columna trae el dato real de la corrida, no un «OK» escrito a mano: `PASE — pantalla final /perfil`, `PASE — 5 de 5 redirigen`, `PASE — HTTP 400`. Así cualquiera puede contrastar lo esperado con lo que de verdad ocurrió.

Las dos hojas están configuradas en horizontal y ajustadas al ancho de página, con la fila de encabezado repetida al imprimir.

## Qué hacer si un caso sale OBSERVADO

**Antes de reportarlo como defecto, comprobar que la prueba esté bien construida.** En la primera versión de este banco salieron cuatro casos observados y los cuatro resultaron ser errores de los datos de prueba, no fallos de la aplicación:

- faltaban campos obligatorios del formulario de perfil;
- el PDF de prueba no era un PDF legible, y la aplicación lo rechazaba con razón;
- una casilla esperaba el valor `1` y se enviaba `on`;
- y en un caso la aplicación hizo lo correcto al rechazar un código que no estaba entre los candidatos ofrecidos.

Conviene revisar el valor de la columna «Resultado de la prueba», que trae el código HTTP y la pantalla final, y reproducir el paso a mano en el navegador. Solo si el comportamiento se repite a mano se trata de un defecto.

## Archivos

| Archivo | Contenido |
| --- | --- |
| `casos_de_prueba.xlsx` | El entregable: matriz y detalle en la plantilla del curso |
| `resultados_funcionales.csv` | Una fila por paso, con lo esperado y lo obtenido |
| `funcionales.py` | Ejecuta los casos (en `metricas_y_pruebas/scripts/pruebas/03_funcionales/`) |
| `excel_funcionales.py` | Arma el Excel desde el CSV (en `metricas_y_pruebas/scripts/pruebas/03_funcionales/`) |

## Cobertura y límites

Los 24 casos cubren los recorridos principales de los diez módulos, incluidos los caminos de error: contraseña débil, correo duplicado, credenciales incorrectas, costo inválido, archivo que no es PDF, formulario sin token y acceso a documentos de otra empresa.

No cubren la carga ni el rendimiento, que se miden en `resultados/pruebas/06_carga_railway`, ni la seguridad del código y las dependencias, que están en `resultados/pruebas/08_seguridad`. Tampoco sustituyen a las pruebas unitarias: una prueba funcional dice que el recorrido funciona, no que cada función interna esté bien.