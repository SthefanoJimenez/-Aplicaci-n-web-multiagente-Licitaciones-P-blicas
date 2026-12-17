# Pruebas de carga y concurrencia · entorno local

## Qué mide esta carpeta

Dos cosas distintas que salen de las mismas corridas de Locust:

- **Concurrencia**: cuántos usuarios simultáneos sostiene la aplicación. Es un valor que se fija en la herramienta, no que ella descubra; se averigua subiéndolo por escalones hasta que el sistema deja de cumplir los criterios.
- **Carga**: cuánto trabajo llega al servidor como consecuencia de esos usuarios, medido en peticiones por segundo.

El tiempo de respuesta, que es el **rendimiento**, se analiza en la carpeta `pruebas/06_carga_railway`, donde la medición se hizo contra el entorno desplegado y por tanto describe lo que percibe el usuario real.

## Cómo se ejecutó

Tres corridas de dos minutos cada una el 12 de diciembre de 2026, contra la aplicación levantada en el equipo del equipo de desarrollo (`http://127.0.0.1:5000`), con el escenario `locustfile.py`. Cada corrida está en su propia subcarpeta, con el informe HTML de Locust, los CSV de peticiones, fallos y excepciones, y una captura de pantalla.

El escenario mezcla dos perfiles: un visitante sin sesión que recorre las páginas públicas y una empresa autenticada que completa el flujo de evaluación de cinco pasos. No invoca al modelo de lenguaje: usa la ruta de preselección por TF-IDF, de modo que la prueba mide la aplicación y no la cuota del proveedor.

## Resultados

| Usuarios | Peticiones | Fallos | Peticiones/s | Mediana | p95 | p99 | Máximo |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 100 | 7 568 | 0 (0,00 %) | 62,97 | 44 ms | 640 ms | 1 100 ms | 2 598 ms |
| 250 | 10 143 | 44 (0,43 %) | 84,23 | 620 ms | 1 700 ms | 2 800 ms | 3 804 ms |
| 400 | 12 941 | 1 515 (11,71 %) | 107,71 | 1 200 ms | 2 500 ms | 3 900 ms | 8 408 ms |

### Criterios aplicados

Un escalón se considera superado si cumple a la vez una tasa de error inferior al 1 %, exigida por el RNF-02, y un percentil 95 por debajo de 3 000 ms, exigido por el RNF-01.

| Usuarios | Errores < 1 % | p95 < 3 000 ms | Veredicto |
| ---: | --- | --- | --- |
| 100 | sí (0,00 %) | sí (640 ms) | **Superado** |
| 250 | sí (0,43 %) | sí (1 700 ms) | **Superado** |
| 400 | no (11,71 %) | sí (2 500 ms) | **No superado** |

**Concurrencia máxima verificada en este entorno: 250 usuarios simultáneos.** El punto de ruptura está entre 251 y 400; el intervalo no se exploró.

## Cómo se comporta al saturarse

Al pasar de 250 a 400 usuarios la tasa de error salta del 0,43 % al 11,71 %, pero el percentil 95 apenas sube de 1 700 a 2 500 ms. Esa combinación es característica: el servidor deja de aceptar conexiones nuevas en lugar de atenderlas despacio, de modo que las peticiones que sí entran siguen siendo razonablemente rápidas y las demás se rechazan.

Los 1 515 fallos del escalón de 400 usuarios lo confirman. La mayoría son conexiones rechazadas por el servidor antes de llegar a la aplicación. Las respuestas con código 400 que aparecen en el registro son un efecto en cascada: el escenario toma el token CSRF de la página anterior y, si esa página no se pudo cargar, el token llega vacío y la aplicación rechaza el envío, que es el comportamiento correcto.

### Transacciones más costosas

| Transacción | p95 con 100 usr | p95 con 250 usr | p95 con 400 usr |
| --- | ---: | ---: | ---: |
| `POST /registro` | 2 500 ms | 3 200 ms | 7 800 ms |
| `POST /confirmar` → `/mercado` | 1 100 ms | 3 200 ms | 4 000 ms |
| `GET /costo` | 720 ms | 2 500 ms | 2 900 ms |

El registro de cuentas es la operación más lenta en los tres escalones, y eso es esperable, no un defecto: aplica una función de derivación de contraseña que por diseño es costosa en cómputo, para dificultar los ataques por fuerza bruta. No debe optimizarse a costa de la seguridad.

La confirmación del código, que desemboca en la pantalla de mercado, es la transacción de negocio más pesada, porque en esa petición el analista de mercado filtra adjudicaciones y calcula percentiles sobre el bien elegido.

## Límites de esta evidencia

Estas cifras describen el servidor de desarrollo de Flask en un equipo personal, no el producto desplegado. La medición equivalente contra Railway, en la carpeta `pruebas/06_carga_railway`, arroja un rendimiento unas cuarenta veces menor. **Al hablar del comportamiento real del sistema debe citarse aquella, no esta.** Estas corridas sirven para caracterizar el código y para comparar configuraciones entre sí.

El generador de carga se ejecutó en la misma máquina que la aplicación, de modo que ambos compiten por el procesador y parte de la latencia observada en los escalones altos puede atribuirse al propio generador.

## Reproducción

```powershell
# terminal 1: levantar la aplicación
cd app
flask --app app run --port 5000 --no-debugger --no-reload --with-threads

# terminal 2: lanzar la corrida
locust -f pruebas_carga/locustfile.py --host http://127.0.0.1:5000 `
  --headless -u 250 -r 25 -t 2m `
  --csv resultados/local_250u --html resultados/local_250u.html
```

El escenario crea una cuenta por usuario virtual, con el patrón `locust-xxxx@example.com`, porque la aplicación limita los intentos de ingreso por dirección y correo. Conviene eliminarlas al terminar, revisando antes las tablas que dependen de la de usuarios.
