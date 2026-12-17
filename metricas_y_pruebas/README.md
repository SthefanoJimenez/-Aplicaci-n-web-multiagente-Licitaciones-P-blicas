# Métricas y pruebas de LicitaFácil

Esta carpeta reúne dos cosas distintas, cada una en su propio grupo:

- Métricas (`metricas/`): los resultados del proyecto frente a sus objetivos específicos (OE1 a OE5) y al estado del arte. Responden a la pregunta de qué tan bien hace LicitaFácil su trabajo.
- Pruebas (`pruebas/`): las pruebas del sistema. Responden a la pregunta de si el software funciona y cumple sus requisitos.

```text
metricas_y_pruebas/
├── scripts/
│   ├── comun.py, rnf_comun.py    funciones compartidas por los scripts
│   ├── fidelidad/                casos y rúbrica que usan las métricas de OE4 y la prueba de agentes
│   ├── metricas/<carpeta>/       un script por métrica
│   ├── pruebas/<carpeta>/        los scripts de cada prueba
│   └── utilidades/               demostraciones y generadores de documentos (no producen resultados aquí)
└── resultados/
    ├── metricas/<carpeta>/       resultados de cada métrica
    └── pruebas/<carpeta>/        resultados y README de cada prueba
```

Cada carpeta de `scripts/` tiene su par con el mismo nombre en `resultados/`: lo que produce `scripts/pruebas/04_e2e_selenium/` queda en `resultados/pruebas/04_e2e_selenium/`. Cada script guarda además un `metadatos.json` con la fecha, el commit, el equipo, las versiones de las librerías y el SHA-256 de sus datos de entrada.

## Métricas

| Carpeta | Qué mide |
| --- | --- |
| `01_error_precio` | Error del estimador de la mediana y error frente a cada adjudicación individual |
| `02_retroanalisis` | Retroanálisis temporal (OE1): rango calculado con 2023-2024 y probado con los precios de 2025, con su análisis estadístico |
| `03_coherencia_veredicto` | Coherencia del veredicto con una tabla de reglas escrita aparte y latencia del análisis de mercado |
| `04_tokens_clasificador` | Reducción de tokens del clasificador, estimada por cálculo (caracteres / 4) |
| `05_lectura_bases` | Lectura de las bases y reducción de tokens frente al documento completo (OE3) |
| `06_congelar_respuestas` | Respuestas reales del asistente congeladas para medir su fidelidad (OE4) |
| `07_fidelidad` | Fidelidad de cada oración que redacta el asistente frente a sus fuentes (OE4) |
| `09_cuestionario_sus` | Usabilidad con el cuestionario SUS: puntaje promedio de 73,75 (grado B) |

`06_congelar_respuestas` y `07_fidelidad` se ejecutan en ese orden: el 07 lee lo que dejó el 06.

## Pruebas

| Carpeta | Tipo | Resultado |
| --- | --- | --- |
| `01_unitarias` | Unitarias | 281 casos y 35 subpruebas aprobados en 5 módulos |
| `02_integracion` | Integración | 12 casos de integración entre módulos; 6 aprobados (ver su README) |
| `03_funcionales` | Funcionales (caja negra) | 24 de 24 casos con PASE; Excel con el detalle de cada paso |
| `04_e2e_selenium` | End-to-end con Selenium | 28 de 29 casos aprobados, con video y capturas |
| `05_agentes_langsmith` | Agentes de IA en LangSmith | Objetivos, herramientas, consistencia y escenarios adversos: 101 casos, 303 ejecuciones sin errores |
| `06_carga_railway` | Rendimiento en producción (Railway) | Las páginas superan el p95 de 3 000 ms desde 2 usuarios; el asistente cumple su umbral (p95 de 8 614 ms frente a 15 000 ms) |
| `07_carga_local` | Carga y concurrencia en local | 250 usuarios simultáneos con errores bajo 1 % y p95 bajo 3 000 ms |
| `08_seguridad` | Seguridad estática y de dependencias | Bandit: 23 avisos (1 alto, 2 medios, 20 bajos). pip-audit: 29 vulnerabilidades conocidas en 2 paquetes |
| `09_disponibilidad` | RNF-05 Disponibilidad | 16 de 16 verificaciones |
| `10_integridad` | RNF-06 Integridad | 23 de 23 verificaciones |
| `11_confidencialidad` | RNF-07 Confidencialidad | 23 de 23 verificaciones |
| `12_privacidad` | RNF-08 Privacidad | 11 de 11 verificaciones |

El README de cada carpeta de `resultados/pruebas/` explica cómo se hizo la prueba, cómo reproducirla y sus resultados.

## Cómo se ejecutan

Todos los scripts se ejecutan desde la raíz del repositorio, con el entorno de `app/requirements-dev.txt` instalado:

```bash
python metricas_y_pruebas/scripts/<metricas o pruebas>/<carpeta>/<script>.py
```

Los requisitos particulares (claves de Gemini o LangSmith, Chrome, la URL de Railway) están en el README de cada prueba y en el encabezado de cada script.

## Utilidades

`scripts/utilidades/` no contiene pruebas ni métricas:

| Archivo | Qué hace |
| --- | --- |
| `demostrar_hu010.py` | Levanta una demostración local de HU-010 con empresas y bases ficticias |
| `medir_rn003_local.py` | Línea base local del asistente autenticado, con datos ficticios |
| `generar_anexos_word.py` | Genera un documento Word de anexos de pruebas a partir de capturas |