# Prueba end-to-end · Selenium y Chrome

## Qué mide esta carpeta

Si LicitaFácil funciona **de extremo a extremo en el navegador**, como la usa una persona: abre páginas, llena formularios, sube archivos, hace clic en botones y lee lo que la aplicación le muestra. La prueba recorre todos los módulos del sistema en un solo flujo automatizado de 29 casos, sin intervención manual.

| Módulo | Casos | Qué recorre |
| --- | --- | --- |
| Visitante | CP-E2E-01 a 07 | Portada y carrusel, recorrido guiado, panorama del mercado con filtros, ficha de un bien, «Cómo preparamos los datos», catálogo de rubros y convocatorias vigentes con búsqueda |
| Cuentas | CP-E2E-08 a 13 | Registro con contraseña débil, registro válido, cierre de sesión con página privada protegida, correo repetido, credenciales inválidas y credenciales válidas |
| Perfil de la empresa | CP-E2E-14 a 17 | Datos de la empresa con RUC, experiencia, personal clave y documentos (subir dos, cambiar la vigencia de uno y borrar el otro) |
| Evaluar mi producto | CP-E2E-18 a 22 | Clasificación sin IA, mercado del bien, costo inválido, veredicto y producto recordado |
| Convocatorias con sesión | CP-E2E-23 a 25 | Filtro «Solo para mí», elegibilidad en la ficha y solicitud de un rubro |
| Consorcio | CP-E2E-26 y 27 | Una empresa crea el consorcio e invita; una segunda empresa se registra y acepta |
| Asistente y cierre | CP-E2E-28 y 29 | Consultas al asistente de postulación y cierre de sesión |

Los casos combinan **datos válidos e inválidos**: contraseña débil, correo repetido, credenciales incorrectas, costo no numérico y consultas sin el modelo de lenguaje.

## Cómo se hizo

### 1. La aplicación real, en un entorno aislado

El script `metricas_y_pruebas/scripts/pruebas/04_e2e_selenium/e2e_selenium.py` levanta la **aplicación real** (rutas, plantillas, agentes y servicios) en un servidor local en `127.0.0.1`, con un puerto libre elegido al iniciar. No toca producción ni la base de datos de Neon:

| Elemento | En la prueba |
| --- | --- |
| Cuentas | Base SQLite temporal, creada al iniciar y borrada al terminar |
| Convocatorias | Base SQLite temporal con 3 convocatorias vigentes de ejemplo (900001 cemento, 900002 petróleo diésel, 900003 útiles de oficina) y 2 rubros de catálogo (3011 y 4321) |
| Datos de mercado | Los archivos del repositorio en `app/data` |
| Modelo de lenguaje | Sin clave de Gemini: la aplicación sigue su ruta sin IA |
| Red | Sin internet |

El entorno se prepara con `metricas_y_pruebas/scripts/rnf_comun.py`, el mismo que usan las pruebas de los requisitos no funcionales.

### 2. Selenium controla Chrome

Selenium WebDriver abre Google Chrome en una ventana de 1366 × 900 y la maneja como un usuario: escribe en los campos, elige opciones, marca casillas, sube archivos PDF y hace clic. Para que el resultado no dependa de la velocidad del equipo:

- **Cada acción espera a su elemento** con esperas explícitas (`WebDriverWait`, hasta 15 s) hasta que esté visible o se pueda hacer clic. No hay pausas fijas para «dar tiempo».
- **Los elementos se ubican por nombre, id o texto visible**, no por posición en la página.
- Si la página cambia mientras se espera un elemento, se vuelve a buscar en lugar de fallar.

Cada caso termina con una **comprobación**: el script lee lo que la aplicación muestra (un aviso, una URL, una tabla, el estado de la sesión) y lo compara con el resultado esperado. Si un caso falla, el script guarda una captura del estado en que quedó la página y **sigue con el siguiente caso**.

### 3. Pensada para grabar la ejecución

- Antes de empezar, Chrome muestra una **cuenta regresiva de 15 segundos** (`CUENTA_REGRESIVA`), para iniciar la grabación de pantalla.
- Durante el recorrido, un **rótulo** en la esquina inferior izquierda muestra el caso y el paso en curso, por ejemplo «CP-E2E-17 · Subir, editar y borrar documentos — paso 3». El rótulo no intercepta los clics.
- Al terminar, Chrome muestra una **pantalla final** con el número de casos aprobados.

### 4. Evidencia que genera

En cada paso, el script guarda una captura de pantalla con el rótulo del caso. Al final arma un video con esas capturas, a 2 segundos por paso, y escribe el resultado en dos formatos: CSV y JUnit.

### 5. Determinismo

Con las mismas bases de prueba, la misma entrada y sin servicios externos, el recorrido es el mismo en cada ejecución. Dos ejecuciones en el mismo equipo y una en otro equipo dieron resultados idénticos en todas las columnas de `casos_prueba.csv` salvo la duración.

## Cómo se ejecutó

| Elemento | Configuración |
| --- | --- |
| Fecha | 12 de diciembre de 2026, 10:19 (commit `e0ac5d8`) |
| Equipo | macOS (Darwin 27.2.0), 8 núcleos, Python 3.13.16 |
| Navegador | Google Chrome 158.0.8127.108, con ventana visible |
| Selenium | 4.55.0 |
| Ritmo | 0,8 s después de cada paso, para que se pueda seguir en el video |

## Cómo reproducirlo

Requiere Google Chrome instalado y `pip install selenium imageio imageio-ffmpeg`. Selenium descarga el controlador que corresponde a la versión de Chrome. Desde la raíz del repositorio:

```bash
python metricas_y_pruebas/scripts/pruebas/04_e2e_selenium/e2e_selenium.py                         # con ventana y cuenta regresiva de 15 s
CUENTA_REGRESIVA=0 python metricas_y_pruebas/scripts/pruebas/04_e2e_selenium/e2e_selenium.py      # sin cuenta regresiva
PAUSA_SEGUNDOS=1.5 python metricas_y_pruebas/scripts/pruebas/04_e2e_selenium/e2e_selenium.py      # recorrido más lento
HEADLESS=1 python metricas_y_pruebas/scripts/pruebas/04_e2e_selenium/e2e_selenium.py              # sin ventana
```

Para usar un controlador propio de Chrome, se indica su ruta en la variable `CHROMEDRIVER`.

## Resultados

| Medida | Valor |
| --- | --- |
| Casos ejecutados | 29 |
| Casos aprobados | 28 |
| Casos fallidos | 1 (CP-E2E-28) |
| Tasa de aprobación | 96,6 % |
| Pasos con captura | 82 |
| Duración total | 95,8 s (suma de los casos, sin la cuenta regresiva) |

| Módulo | Casos | Aprobados |
| --- | ---: | ---: |
| Visitante | 7 | 7 |
| Cuentas | 6 | 6 |
| Perfil de la empresa | 4 | 4 |
| Evaluar mi producto | 5 | 5 |
| Convocatorias con sesión | 3 | 3 |
| Consorcio | 2 | 2 |
| Asistente | 1 | 0 |
| Cierre | 1 | 1 |

**Los casos con datos inválidos se comportaron como se esperaba:** la aplicación rechazó la contraseña débil («Faltan una mayúscula (A-Z), un número y un símbolo.»), el correo repetido («Ya existe una cuenta con ese correo.»), las credenciales incorrectas («El correo o la contraseña no son correctos») y el costo no numérico, sin crear cuentas ni mostrar veredictos. Sin el modelo de lenguaje, la evaluación del producto siguió por la búsqueda sin IA hasta el veredicto.

El resultado obtenido de cada caso está en `casos_prueba.csv`.

## Hallazgo

| Caso | Hallazgo | Severidad | Estado |
| --- | --- | --- | --- |
| CP-E2E-28 | El acceso rápido «Mis documentos» del asistente envía «¿Qué documentos me faltan o están vencidos para postular?». Sin el modelo de lenguaje, la palabra «postular» hace que la regla de convocatorias (`TENDER_INTENT` en `app/services/assistant.py`) tenga prioridad sobre la de documentos, y el asistente responde con convocatorias en lugar del estado de los documentos de la empresa. La misma pregunta sin «para postular» sí responde con los documentos | Media | Abierta |

## Qué queda fuera

- **La clasificación con IA y las respuestas del asistente redactadas por Gemini.** Dependen de un servicio externo que no es determinista y se evalúan en `pruebas/05_agentes_langsmith`.
- **El cambio y la recuperación de contraseña.** La función está desactivada por omisión en la aplicación (`PASSWORD_MANAGEMENT_ENABLED`).
- **El rendimiento en producción.** Se mide en `pruebas/06_carga_railway`, contra Railway.

## Archivos de esta carpeta

| Archivo | Contenido |
| --- | --- |
| `casos_prueba.csv` | Un caso por fila: id, módulo, objetivo, trazabilidad, precondición, datos, pasos, resultado esperado, resultado obtenido, estado y duración |
| `junit.xml` | El mismo resultado en formato JUnit |
| `capturas/` y `capturas.zip` | Una captura por paso (83 en total, con la pantalla final), con el rótulo del caso y el paso |
| `e2e_ejecucion.mp4` | Video armado con las capturas, 2 segundos por paso (2 min 46 s) |
| `metadatos.json` | Fecha, commit, equipo y versiones de Chrome y Selenium |