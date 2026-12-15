# Pruebas de seguridad

## Qué mide esta carpeta

Dos análisis que examinan **artefactos estáticos**, sin ejecutar la aplicación:

| Subcarpeta | Herramienta | Qué examina |
| --- | --- | --- |
| [`Bandit/`](Bandit/) | Bandit 1.9.4 | El código fuente de la aplicación, buscando patrones peligrosos |
| [`audit/`](audit/) | pip-audit 2.10.1 | Las dependencias, comparando sus versiones con avisos de seguridad publicados |

Ninguna de las dos necesita la aplicación en ejecución. Cada subcarpeta tiene su propio README con el detalle.

**Importante: estas herramientas no son pruebas unitarias.** Una prueba unitaria ejecuta tu código con una entrada conocida y comprueba el resultado. Bandit nunca ejecuta nada, y pip-audit ni siquiera lee tu código. Son análisis, no pruebas, y se clasifican como SAST y SCA respectivamente.

## Resultado del 15 de diciembre de 2026, commit `425e294`

| Análisis | Alcance | Resultado |
| --- | --- | --- |
| Bandit (SAST) | 12 378 líneas de `app/`, excluyendo `app/tests/` | 23 avisos: 1 alto, 2 medios, 20 bajos |
| pip-audit (SCA) | 68 dependencias resueltas desde `app/requirements.txt` | 29 vulnerabilidades conocidas en 2 paquetes |

Tras revisar cada aviso de Bandit contra el código, **1 corresponde a un defecto real de severidad baja en producción y 2 son falsos positivos confirmados**; el resto son riesgos aceptados de severidad baja. No se identificó ninguna vulnerabilidad explotable en el código propio.

En dependencias, `pypdf` acumula 25 vulnerabilidades que se corrigen actualizando, y `orjson` cuatro que **no tienen versión corregida publicada**.

## Evolución

| Fecha | Commit | Bandit | pip-audit |
| --- | --- | --- | --- |
| 28/11/2026 | `aeb51e0` | 23 avisos sobre 11 078 líneas | 25 vulnerabilidades en 1 paquete |
| 12/12/2026 | `391b687` | 23 avisos sobre 12 378 líneas | 29 vulnerabilidades en 2 paquetes |

El código creció en 1 300 líneas **sin introducir ningún patrón peligroso nuevo**: los 23 avisos son los mismos, con las líneas desplazadas. El aumento en pip-audit no procede del proyecto, sino de la publicación de nuevos avisos sobre `orjson`.

## Requisitos que cubre

| Requisito | Qué exige | Estado |
| --- | --- | --- |
| RNF-06 (integridad) | Resistir inyección SQL y XSS, con CSRF; verificar con una herramienta como ZAP | **Cumple parcialmente.** Bandit no halló inyección ni XSS explotables, y el CSRF está cubierto por pruebas automatizadas. Falta la verificación dinámica con ZAP, que el propio requisito nombra. |
| RNF-07 (confidencialidad) | Contraseñas con hash, claves en el entorno, aislamiento entre empresas | **Cumple.** Las contraseñas usan scrypt, `config.py` lee las claves del entorno, Bandit no halló secretos en el código y el aislamiento está cubierto por pruebas. |

## Lo que esta evidencia no demuestra

Estos análisis **no prueban la aplicación en funcionamiento**. Queda pendiente el análisis dinámico (DAST) con ZAP, que es el único capaz de detectar fallos que solo se manifiestan en tiempo de ejecución. Hasta cerrar ese frente, esta carpeta no permite afirmar que no existan vulnerabilidades explotables.

Con independencia de estas dos herramientas, la suite de pytest contiene alrededor de cuarenta pruebas cuyo objeto es directamente un control de seguridad: sesión obligatoria en rutas privadas, CSRF en todos los formularios, política de contraseñas, límite de intentos, tokens de recuperación de un solo uso y aislamiento de documentos entre empresas. **Esas sí son pruebas**, se ejecutan en cada envío a través del flujo de integración continua, y no están en esta carpeta.

## Reproducción

Desde la raíz del repositorio, con el entorno virtual activo. No hace falta levantar la aplicación.

```powershell
python -m pip install bandit pip-audit
$dest = "metricas_y_pruebas/resultados/11_pruebas_seguridad"

bandit -r app -x app/tests -f html -o "$dest/Bandit/bandit.html"
bandit -r app -x app/tests -f json -o "$dest/Bandit/bandit.json"
bandit -r app -x app/tests -f txt  -o "$dest/Bandit/bandit.txt"

pip-audit -r app/requirements.txt --desc -f markdown -o "$dest/audit/pip_audit.md"
pip-audit -r app/requirements.txt -f json     -o "$dest/audit/pip_audit.json"
pip-audit -r app/requirements.txt --desc      > "$dest/audit/pip_audit.txt"

python "$dest/audit/informe.py"
```

La última línea regenera `audit/pip_audit.html`, porque pip-audit no produce HTML por sí mismo. Los dos informes navegables se convierten a PDF abriéndolos en el navegador y usando Ctrl+P con la opción de gráficos de fondo activada, para que se conserven los colores de severidad.
