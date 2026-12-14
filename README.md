# LicitaFácil — Aplicación web multiagente para licitaciones públicas

LicitaFácil ayuda a empresas y MYPE del Perú, con foco en la región La Libertad, a decidir si les conviene venderle al Estado. Con datos abiertos del OECE, la aplicación:

- ubica el bien en el catálogo CUBSO;
- muestra cuánto pagó el Estado por él y cuánta competencia hubo;
- compara el costo de la empresa con ese mercado y explica el veredicto en lenguaje simple;
- revisa las convocatorias vigentes y la elegibilidad de la empresa con su perfil, sus documentos, su experiencia y su personal.

Aplicación desplegada: https://web-production-95f45836.up.railway.app

---

## Funcionalidades

| Área | Qué ofrece | Historias o especificaciones |
|---|---|---|
| Identificación del bien | Describe el bien con sus palabras y elige entre los candidatos del catálogo CUBSO; si el modelo no responde, ofrece la búsqueda sin IA | HU-001 |
| Mercado del bien | Rango de precios (P25, mediana, P75), compradores, lugares de entrega, proveedores y competencia | HU-002, HU-003 |
| Costo y veredicto | Compara el costo de la empresa con el mercado y explica el veredicto; el costo no se guarda ni se envía al modelo de lenguaje | HU-005, HU-006 |
| Panorama del mercado | Filtros por año, lugar, proceso, tamaño, entidad, mes y bien; gráficos, mapa y descarga CSV | DO-002, EN-003 |
| Cuentas y perfil | Registro, ingreso, perfil de la empresa, experiencia, personal clave y producto recordado | HU-008 |
| Convocatorias vigentes | Búsqueda y filtros, filtro «Solo para mí», ficha con bases, etapa y cronograma | HU-007, HU-018, EN-007 |
| Requisitos y elegibilidad | Semáforo determinista con los requisitos que se pueden leer de las bases | HU-009, HU-010 |
| Consorcios | Crear un consorcio, invitar a otras empresas y aceptar o rechazar invitaciones | HU-012 |
| Rubros | Catálogo de rubros y solicitud de los que aún no se descargan | HU-013, EN-011 |
| Asistente de postulación | Widget flotante con sesión iniciada: busca convocatorias para la empresa y las evalúa | HU-010, HU-014 |
| Documentos de la empresa | PDF privados (RNP y otros) con tipo y vigencia | HU-015 |
| Lectura de bases | Texto de las bases en fragmentos con vectores, para responder con citas | EN-012 |

Fuente de la tabla: `docs/analisis_tecnico_2026-11-13.md`, actualizada con las rutas actuales de la aplicación.

---

## Arquitectura

La aplicación es un servidor Flask. Los flujos con varios pasos se orquestan con LangGraph (`StateGraph`) y se instrumentan con LangSmith.

**Identificación del bien (HU-001)**, en `app/orchestrator.py` y `app/agents/classifier.py`:
1. Gemini reformula la descripción del usuario con términos del catálogo CUBSO.
2. TF-IDF de n-gramas de caracteres (`char_wb`, 3 a 5) preselecciona 30 candidatos por búsqueda entre los 2,416 bienes del catálogo.
3. Gemini elige hasta 3 códigos.
4. Una validación determinista descarta cualquier código que no exista en el catálogo.

**Mercado (HU-002, HU-003)**, en `app/agents/market_analyst.py`: es determinista, sin modelo de lenguaje. Calcula:
- P25, mediana y P75 con interpolación lineal, y la dispersión relativa;
- la mediana de postores, el porcentaje de procesos con postor único y las compras en La Libertad.

`app/rules.py` define la evidencia mínima según el número de adjudicaciones:

| Adjudicaciones | Qué se muestra |
|---|---|
| Menos de 5 | Sin evidencia |
| De 5 a 9 | Rango referencial |
| 10 o más | Veredicto |
| 30 o más | Confianza alta |

**Evaluador y redactor (HU-005, HU-006)**, en `app/agents/evaluator.py` y `app/agents/writer.py`: son deterministas. Por privacidad, el costo de la empresa no pasa por el modelo de lenguaje ni por LangSmith.

**Asistente de postulación (HU-014)**, en `app/services/assistant.py`: es un grafo LangGraph de cinco pasos:
1. carga el perfil;
2. reconoce los rubros;
3. busca las convocatorias vigentes;
4. las evalúa con documentos, consorcio, requisitos de las bases y cronograma;
5. redacta la respuesta.

Gemini redacta la respuesta, pero el sistema valida que solo cite convocatorias reales. Sin el modelo, el asistente responde con plantillas. Detalle en [`docs/HU014.md`](docs/HU014.md).

**Elegibilidad (HU-010)**, en `app/services/eligibility.py` y `app/services/matching.py`: es un semáforo determinista. Un requisito que no se puede comprobar queda «por verificar».

**Ingesta de convocatorias (EN-007, EN-011, EN-012)**, en `app/services/ingest.py` y `app/services/rag.py`:
- descarga los archivos mensuales de la API OCDS;
- guarda las convocatorias vigentes de bienes, servicios y obras;
- lee las bases, las divide en fragmentos y guarda sus vectores con `gemini-embedding-001` (768 dimensiones) en PostgreSQL con pgvector.

**Datos persistentes**: PostgreSQL (Neon) guarda las convocatorias, las cuentas, los perfiles y los documentos. Sin `DATABASE_URL`, las cuentas usan SQLite en `app/instance/`.

---

## Datos

Los datos de mercado están versionados en `app/data/` y se cargan en memoria al iniciar.

| Archivo | Contenido |
|---|---|
| `catalog.csv` | 2,416 bienes del catálogo CUBSO con adjudicaciones |
| `awards_detail.csv` | 72,063 adjudicaciones de bienes con entidad, lugar de entrega, proveedor, monto y fecha de buena pro (del 24/01/2023 al 13/11/2026) |
| `awards.csv` | 53,779 adjudicaciones con precio unitario y número de postores, usadas para el rango de precios y la competencia |
| `cleaning_funnel.csv` | Pasos de limpieza: de 248,979 filas de la tabla integrada a 72,063 adjudicaciones de bienes |
| `data_quality.csv` | Calidad de los datos por año |
| `peru_departamentos.json` | Mapa de departamentos para el panorama |

Los scripts que construyen estos archivos y los análisis previos (SP-001 a SP-006, EN-003, DO-002) están en `analisis/`.

---

## Estructura del proyecto

```text
├── Procfile                     # Comando de Gunicorn para el despliegue
├── render.yaml                  # Configuración alternativa para Render
├── pytest.ini                   # pytest: pythonpath=app, pruebas en app/tests
├── .github/workflows/
│   ├── ci.yml                   # pytest en cada push y pull request
│   ├── ingesta_diaria.yml       # Ingesta de convocatorias (ejecución manual)
│   └── diagnostico_api.yml      # Diagnóstico de la API del OECE (ejecución manual)
├── app/
│   ├── app.py                   # Rutas principales de Flask
│   ├── auth.py                  # Registro, ingreso, perfil y contraseñas
│   ├── consortium.py            # Rutas de consorcios
│   ├── documents.py             # Rutas de documentos de la empresa
│   ├── experience_views.py      # Rutas de experiencia
│   ├── staff_views.py           # Rutas de personal clave
│   ├── orchestrator.py          # Grafos LangGraph de identificación y mercado
│   ├── rules.py                 # Reglas de evidencia, dispersión, confianza y veredicto
│   ├── config.py                # Configuración y variables de entorno
│   ├── ingest_job.py            # Tarea de ingesta (GitHub Actions o a mano)
│   ├── seed_demo.py             # Base SQLite de demostración con convocatorias
│   ├── prueba_gemini.py         # Prueba de humo con Gemini real
│   ├── agents/                  # Clasificador, analista de mercado, evaluador y redactor
│   ├── services/                # Asistente, convocatorias, ingesta, RAG, elegibilidad, cuentas, etc.
│   ├── prompts/                 # Prompts del clasificador y del asistente
│   ├── data/                    # Datos de mercado versionados
│   ├── templates/               # Vistas Jinja2
│   ├── static/                  # CSS y JavaScript
│   ├── tests/                   # Pruebas automatizadas (pytest)
│   ├── pruebas_tesis/           # Pruebas unitarias, de integración, caja blanca, caja negra y E2E
│   ├── requirements.txt         # Dependencias de producción
│   └── requirements-dev.txt     # Dependencias de pruebas
├── analisis/                    # Construcción de datos y análisis previos
├── metricas_y_pruebas/          # Métricas del proyecto (OE1 a OE5) y pruebas del sistema (RNF y E2E)
├── scripts/                     # Ingesta programada en iMac y Windows, SQL y utilidades
└── docs/                        # Documentación técnica por historia y evidencias
```

---

## Ejecución local

1. Crear y activar un entorno virtual con Python 3.12:
   ```bash
   python -m venv .venv
   source .venv/bin/activate          # macOS / Linux
   .\.venv\Scripts\Activate.ps1       # Windows (PowerShell)
   ```

2. Instalar las dependencias:
   ```bash
   pip install -r app/requirements-dev.txt
   ```

3. Configurar las variables de entorno:
   ```bash
   cp app/.env.example app/.env
   ```
   Coloque al menos `SECRET_KEY` y `GEMINI_API_KEY`. Sin la clave de Gemini, la aplicación funciona con sus rutas sin IA.

4. (Opcional) Crear convocatorias de demostración sin PostgreSQL:
   ```bash
   cd app
   python seed_demo.py
   ```
   El script crea `app/data/dev_tenders.db` y, si `app/.env` no tiene `DATABASE_URL`, la agrega.

5. Iniciar el servidor:
   ```bash
   cd app
   python app.py
   ```
   La aplicación queda en http://127.0.0.1:5000.

---

## Variables de entorno

| Variable | Uso |
|---|---|
| `SECRET_KEY` | Firma de la sesión de Flask (obligatoria en producción) |
| `GEMINI_API_KEY` | Gemini para la clasificación, el asistente y la lectura de bases |
| `GEMINI_MODEL` | Modelo de Gemini (por omisión `gemini-3.1-flash-lite`) |
| `GEMINI_FALLBACK_MODEL` | Modelo alternativo si el principal falla (opcional) |
| `DATABASE_URL` | PostgreSQL de convocatorias, cuentas y documentos |
| `ACCOUNTS_DATABASE_URL` | Base separada para las cuentas (opcional) |
| `LANGSMITH_TRACING`, `LANGSMITH_API_KEY`, `LANGSMITH_PROJECT`, `LANGSMITH_ENDPOINT` | Trazas en LangSmith |
| `MIAPI_RUC_TOKEN` | Consulta de RUC en el perfil (opcional) |
| `PASSWORD_MANAGEMENT_ENABLED` | Activa el cambio y la recuperación de contraseña (apagado por omisión) |
| `EMAIL_TRANSPORT`, `SMTP_*`, `RESEND_API_KEY` | Envío del correo de recuperación de contraseña |
| `PILOT_RUBROS`, `RUBROS_INGESTA`, `CATEGORIAS_INGESTA`, `OCDS_MONTHS` | Qué descarga la ingesta |

La lista completa está en `app/config.py`.

---

## Pruebas

**Díaz Arturo · aporte de pruebas unitarias.** Abra el [README del integrante](docs/evidencias/Diaz_Arturo/README.md) para elegir un módulo, ejecutar sus pruebas y consultar los resultados.

**Pruebas automatizadas.** Desde la raíz del repositorio:
```bash
pytest
```
- Son más de 900 casos.
- Simulan las respuestas de Gemini y de la API OCDS, así que no consumen cuota ni necesitan claves.
- GitHub Actions las ejecuta en cada push y pull request (`.github/workflows/ci.yml`).

**Métricas y pruebas del informe.** Están en `metricas_y_pruebas/`, que separa dos cosas:
- las métricas del proyecto, OE1 a OE5, comparadas con el estado del arte;
- las pruebas del sistema: requisitos no funcionales, carga con Locust, seguridad con pip-audit y Bandit, y la prueba end-to-end con Selenium.

Cada script guarda sus resultados en `metricas_y_pruebas/resultados/<script>/`. Las instrucciones están en `metricas_y_pruebas/README.md`.

**Prueba con Gemini real.** Desde `app/`, con la clave en `.env`:
```bash
python prueba_gemini.py
```

---

## Ingesta de convocatorias

Desde `app/`, con `DATABASE_URL` en `.env`:
```bash
python ingest_job.py
python ingest_job.py --diagnostico   # solo consulta la API, sin base de datos
```

Hay dos formas de ejecutarla de manera programada:
- **GitHub Actions:** el flujo `ingesta_diaria.yml` está configurado para ejecución manual (`workflow_dispatch`).
- **Un equipo propio:** los scripts de `scripts/imac/` (launchd) y `scripts/windows/` instalan una tarea diaria (`instalar.sh` o `instalar.ps1`) y la desinstalan.

---

## Despliegue

La aplicación se ejecuta en Railway con el comando del `Procfile`:

```text
gunicorn app:app --bind 0.0.0.0:$PORT --workers 1 --threads 4 --timeout 120 --preload
```

Configure el directorio raíz del servicio en `app` y defina las variables de entorno de la sección anterior, como mínimo:
- `SECRET_KEY`
- `GEMINI_API_KEY`
- `DATABASE_URL`
- las de LangSmith

La ruta `/healthz` sirve como comprobación de salud.

`--preload` hace que los datos de mercado y la matriz TF-IDF se carguen una sola vez antes de atender pedidos. El repositorio conserva `render.yaml` por si se despliega en Render.