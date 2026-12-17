"""Capítulo 5 del informe: prueba de carga y concurrencia con Locust contra la aplicación desplegada (Railway).

Requisitos que respalda (informe técnico, 3.2.2):
  RNF-01  p95 de las páginas que no usan el modelo <= 3 s, y de las respuestas del asistente <= 15 s.
  RNF-02  al menos 20 usuarios concurrentes con menos de 1 % de errores.
  RNF-03  (memoria) no se mide aquí: se toma del panel Metrics de Railway durante la etapa más alta.

1. Carga: corre scripts/pruebas/06_carga_railway/locustfile.py por etapas de usuarios simultáneos (2, 10, 20 y 50 por omisión;
   con 2 hay un visitante y una empresa, y 20 es la cifra de RNF-02). Cada etapa es una corrida de Locust
   aparte, con subida gradual: las estadísticas se reinician al terminar la subida, así que miden solo el
   tramo con todos los usuarios activos.
2. Asistente: con la primera cuenta de prueba, envía una a una las consultas de ASISTENTE_CONSULTAS al
   asistente de postulación (Gemini real), con la conversación limpia antes de cada una, y mide el tiempo de
   cada respuesta. Va aparte porque la carga simultánea mediría la cuota por minuto de Google.

Salidas en resultados/pruebas/06_carga_railway/:
  - u<N>_stats.csv, u<N>_stats_history.csv, u<N>_failures.csv, u<N>_exceptions.csv, u<N>_informe.html:
    los archivos originales de Locust de cada etapa (evidencia sin procesar).
  - resumen_etapas.csv: por etapa, peticiones, peticiones/s, % de errores y percentiles 50/90/95/99 (ms).
  - resumen_rutas.csv: lo mismo por ruta y etapa.
  - asistente.csv: tiempo, código HTTP y estado de cada consulta al asistente.
  - calentamiento.csv: primera visita a las páginas públicas antes de medir (arranque en frío), aparte.
  - cumplimiento_umbrales.csv: compara cada etapa y el asistente con scripts/carga/umbrales.csv.
  - metadatos.json: URL, etapas, duración, semilla, versión de Locust, commit y configuración de gunicorn.

Requisitos:
  pip install locust
  scripts/carga/cuentas.csv con 1 a 5 cuentas DE PRUEBA ya creadas en la app desplegada (columnas email,clave).
  Ese archivo NO se sube a GitHub (.gitignore); hay un ejemplo en cuentas_ejemplo.csv.

Uso, desde la raíz del repositorio:
  HOST=https://web-production-XXXX.up.railway.app python metricas_y_pruebas/scripts/pruebas/06_carga_railway/carga_railway.py
Variables opcionales: ETAPAS=2,10,20,50  DURACION=3m  SEMILLA=42  ASISTENTE=20 (consultas; 0 = no medir)
                     CARGA_CUENTAS=<ruta de otro cuentas.csv>

Corra la prueba contra SU despliegue y en un horario sin usuarios reales: 50 usuarios simultáneos pueden
saturar un servicio con 1 worker de gunicorn, y eso también es un resultado que se debe informar.
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py

import os
import re
import subprocess
import sys
import time
from pathlib import Path

import pandas as pd
import requests

from comun import REPO, SCRIPTS, carpeta, guardar, guardar_metadatos, relativa

HOST = os.environ.get("HOST", "").rstrip("/")
ETAPAS = [int(x) for x in os.environ.get("ETAPAS", "2,10,20,50").split(",") if x.strip()]
DURACION = os.environ.get("DURACION", "3m")
SEMILLA = os.environ.get("SEMILLA", "42")
CARGA = Path(__file__).resolve().parent
LOCUSTFILE = CARGA / "locustfile.py"
CUENTAS = Path(os.environ.get("CARGA_CUENTAS", CARGA / "cuentas.csv"))
UMBRALES = CARGA / "umbrales.csv"
SALIDA = carpeta()
ASISTENTE = int(os.environ.get("ASISTENTE", "20"))
ESTADOS_FALLIDOS = {"error", "db_unavailable", "empty", "sin JSON"}
PAUSA_ASISTENTE = 4                                   # segundos entre consultas, por la cuota por minuto de Gemini
PERCENTILES = ["50%", "90%", "95%", "99%"]
CSRF = re.compile(r'(?:name="csrf_token"\s+value|data-csrf)="([^"]+)"')
# Consultas del asistente: los cuatro accesos rápidos del widget y preguntas libres típicas.
ASISTENTE_CONSULTAS = [
    "Nunca vendí al Estado", "Vendo combustibles", "Mis documentos", "Plazos próximos",
    "¿A qué convocatorias de bienes puedo postular?", "Vendo cemento y fierro de construcción",
    "¿Qué documentos me faltan para postular?", "Vendo útiles de oficina",
    "¿Qué convocatorias vencen esta semana?", "Vendo equipos de cómputo",
]


def version_locust():
    r = subprocess.run([sys.executable, "-m", "locust", "--version"], capture_output=True, text=True)
    return (r.stdout or r.stderr).strip() or None


def correr_etapa(usuarios):
    prefijo = SALIDA / f"u{usuarios}"
    subida = max(1, round(usuarios / 30, 2))          # todos los usuarios activos en unos 30 s
    comando = [sys.executable, "-m", "locust", "-f", str(LOCUSTFILE), "--headless", "--host", HOST,
               "-u", str(usuarios), "-r", str(subida), "-t", DURACION, "--reset-stats", "--stop-timeout", "10",
               "--csv", str(prefijo), "--csv-full-history", "--html", f"{prefijo}_informe.html", "--only-summary",
               "--loglevel", "WARNING"]
    entorno = {**os.environ, "SEMILLA": SEMILLA, "CARGA_CUENTAS": str(CUENTAS)}
    print(f"\n== Etapa de {usuarios} usuario(s) durante {DURACION}; los primeros ~{usuarios / subida:.0f} s son de subida y no se cuentan")
    r = subprocess.run(comando, env=entorno, cwd=REPO)
    # Locust devuelve 1 cuando hubo alguna petición fallida: no es un error del script, es un resultado.
    if not Path(f"{prefijo}_stats.csv").exists():
        sys.exit(f"Locust no produjo resultados en la etapa de {usuarios} usuarios (código {r.returncode}).")


def leer_stats(usuarios):
    df = pd.read_csv(SALIDA / f"u{usuarios}_stats.csv")
    df.insert(0, "usuarios", usuarios)
    df["errores_pct"] = (100 * df["Failure Count"] / df["Request Count"].where(df["Request Count"] > 0)).round(2)
    columnas = {"Type": "metodo", "Name": "ruta", "Request Count": "peticiones", "Failure Count": "fallidas",
                "Requests/s": "peticiones_por_s", "Median Response Time": "mediana_ms",
                "Average Response Time": "promedio_ms", "Max Response Time": "maximo_ms",
                **{p: f"p{p[:-1]}_ms" for p in PERCENTILES}}
    df = df.rename(columns=columnas)
    return df[["usuarios", "metodo", "ruta", "peticiones", "fallidas", "errores_pct", "peticiones_por_s",
               "mediana_ms", "promedio_ms", "maximo_ms"] + [f"p{p[:-1]}_ms" for p in PERCENTILES]]


def cumplimiento(etapas, asistente):
    """umbrales.csv: rnf, descripcion, metrica, operador (<, <=, >=), valor, usuarios (vacío = todas las etapas).
    Las métricas asistente_* se comparan con la medición del asistente (1 usuario)."""
    if not UMBRALES.exists():
        return None
    u = pd.read_csv(UMBRALES, dtype=str).fillna("")
    filas = []
    for _, regla in u.iterrows():
        filas_medidas = etapas.iterrows()
        if regla["metrica"].startswith("asistente_"):
            if asistente is None:
                continue
            filas_medidas = [(0, pd.Series({"usuarios": 1, **asistente}))]
        for _, e in filas_medidas:
            if regla["usuarios"] and int(regla["usuarios"]) != e["usuarios"]:
                continue
            medido = e.get(regla["metrica"])
            if regla["valor"] == "":
                estado = "umbral no definido: copie el valor del RNF en umbrales.csv"
            elif medido is None or pd.isna(medido):
                estado = f"métrica desconocida: {regla['metrica']}"
            else:
                limite = float(regla["valor"])
                ok = {"<": medido < limite, "<=": medido <= limite, ">=": medido >= limite}[regla["operador"]]
                estado = "cumple" if ok else "no cumple"
            filas.append({"rnf": regla["rnf"], "descripcion": regla["descripcion"], "usuarios": int(e["usuarios"]),
                          "metrica": regla["metrica"], "operador": regla["operador"], "umbral": regla["valor"],
                          "medido": medido, "estado": estado})
    return pd.DataFrame(filas)


MOTIVOS_INGRESO = {
    "El correo o la contraseña no son correctos": "correo o contraseña incorrectos (revise cuentas.csv)",
    "Espere 15 minutos": "demasiados intentos: espere 15 minutos",
    "El formulario venció": "el formulario venció (CSRF): vuelva a intentarlo",
}
PAGINAS_CALENTAMIENTO = ["/healthz", "/", "/panorama", "/convocatorias", "/datos", "/rubros"]


def ingresar(email, clave):
    """Sesión de requests con la cuenta iniciada, o sys.exit con el motivo que muestra la app."""
    s = requests.Session()
    token = CSRF.search(s.get(f"{HOST}/ingresar", timeout=60).text)
    r = s.post(f"{HOST}/ingresar", timeout=60,
               data={"email": email, "password": clave, "csrf_token": token.group(1) if token else ""})
    if "/ingresar" in r.url or r.status_code >= 400:
        motivo = next((m for texto, m in MOTIVOS_INGRESO.items() if texto in r.text), "motivo no reconocido")
        sys.exit(f"No se pudo ingresar con {email} (HTTP {r.status_code}): {motivo}.")
    return s


def verificar():
    """Antes de la carga: el locustfile correcto y que cada cuenta pueda ingresar."""
    if "CUENTAS_PRUEBA" not in LOCUSTFILE.read_text(encoding="utf-8"):
        sys.exit(f"{relativa(LOCUSTFILE)} no es el locustfile de 10_carga.py (parece el de la prueba de estrés, que "
                 "registra cuentas nuevas). Restaure el archivo enviado para scripts/carga/.")
    cuentas = pd.read_csv(CUENTAS, dtype=str, keep_default_na=False)
    for _, c in cuentas.iterrows():
        if not c["clave"]:
            sys.exit(f"Falta la contraseña de {c['email']} en {relativa(CUENTAS)}.")
        ingresar(c["email"].strip(), c["clave"])
        print(f"  Ingreso correcto: {c['email']}")


def calentar():
    """Una visita a las páginas públicas antes de medir, para no contar el arranque en frío del servidor o de
    la base de datos (Neon suspende la base tras un rato sin uso). Los tiempos se guardan aparte."""
    filas = []
    for ruta in PAGINAS_CALENTAMIENTO:
        inicio = time.perf_counter()
        try:
            codigo = requests.get(f"{HOST}{ruta}", timeout=120).status_code
        except requests.RequestException as e:
            codigo = type(e).__name__
        filas.append({"ruta": ruta, "ms": round(1000 * (time.perf_counter() - inicio), 1), "http": codigo})
    df = pd.DataFrame(filas)
    print("\n== Calentamiento (no se cuenta en las etapas):")
    print(df.to_string(index=False))
    guardar(df, "calentamiento.csv")


def medir_asistente():
    """Consultas una a una al asistente, con la primera cuenta de prueba. Devuelve el resumen o None."""
    if ASISTENTE <= 0:
        return None
    email, clave = pd.read_csv(CUENTAS, dtype=str, keep_default_na=False).iloc[0][["email", "clave"]]
    s = ingresar(email.strip(), clave)
    token = CSRF.search(s.get(f"{HOST}/perfil", timeout=60).text).group(1)
    print(f"\n== Asistente: {ASISTENTE} consultas, una a una, con {PAUSA_ASISTENTE} s de pausa")
    filas = []
    for i in range(ASISTENTE):
        consulta = ASISTENTE_CONSULTAS[i % len(ASISTENTE_CONSULTAS)]
        s.post(f"{HOST}/asistente/limpiar", data={"csrf_token": token}, timeout=60)
        inicio = time.perf_counter()
        try:
            r = s.post(f"{HOST}/asistente/mensaje", data={"query": consulta, "csrf_token": token}, timeout=120)
            codigo, estado = r.status_code, (r.json().get("status") if "json" in r.headers.get("content-type", "") else "sin JSON")
        except requests.RequestException as e:
            codigo, estado = 0, type(e).__name__
        ms = round(1000 * (time.perf_counter() - inicio), 1)
        filas.append({"n": i + 1, "consulta": consulta, "ms": ms, "http": codigo, "estado": estado})
        print(f"  {i + 1:>2}. {ms:>8.0f} ms  HTTP {codigo}  {estado}  {consulta}")
        time.sleep(PAUSA_ASISTENTE)
    s.post(f"{HOST}/asistente/limpiar", data={"csrf_token": token}, timeout=60)
    df = pd.DataFrame(filas)
    # Un 200 con estado de falla (la base no respondió, error del modelo) cuenta como error.
    df["fallida"] = (df["http"] != 200) | df["estado"].isin(ESTADOS_FALLIDOS)
    guardar(df, "asistente.csv")
    ok = df.loc[~df["fallida"], "ms"]
    redondeo = lambda v: round(float(v), 1) if len(ok) else None  # noqa: E731
    return {"asistente_consultas": int(len(df)), "asistente_errores_pct": round(100 * float(df["fallida"].mean()), 2),
            "asistente_p50_ms": redondeo(ok.quantile(.5) if len(ok) else 0),
            "asistente_p95_ms": redondeo(ok.quantile(.95) if len(ok) else 0),
            "asistente_max_ms": redondeo(ok.max() if len(ok) else 0),
            "asistente_estados": df["estado"].value_counts().to_dict()}


def gunicorn():
    procfile = REPO / "Procfile"
    if not procfile.exists():
        return None
    linea = procfile.read_text(encoding="utf-8").strip()
    return {"procfile": linea, **{k: (m.group(1) if (m := re.search(rf"--{k}\s+(\S+)", linea)) else None)
                                  for k in ("workers", "threads", "timeout")}}


def main():
    if not HOST.startswith("http"):
        sys.exit("Indique la URL de la app desplegada: HOST=https://... python metricas_y_pruebas/scripts/pruebas/06_carga_railway/carga_railway.py")
    if not CUENTAS.exists():
        sys.exit(f"Falta {relativa(CUENTAS)}: copie cuentas_ejemplo.csv y ponga sus cuentas de prueba.")
    print("== Verificación de cuentas")
    verificar()
    calentar()
    for usuarios in ETAPAS:
        correr_etapa(usuarios)

    rutas = pd.concat([leer_stats(n) for n in ETAPAS], ignore_index=True)
    total = rutas[rutas["ruta"] == "Aggregated"].drop(columns=["metodo", "ruta"]).reset_index(drop=True)
    # RNF-01 se pide por página: además del p95 global, el p95 de la página más lenta (sin el ingreso).
    paginas = rutas[(rutas["ruta"] != "Aggregated") & ~rutas["ruta"].str.startswith("/ingresar")]
    peor = paginas.loc[paginas.groupby("usuarios")["p95_ms"].idxmax(), ["usuarios", "ruta", "p95_ms"]]
    total = total.merge(peor.rename(columns={"ruta": "pagina_mas_lenta", "p95_ms": "p95_pagina_mas_lenta_ms"}),
                        on="usuarios", how="left")
    guardar(rutas[rutas["ruta"] != "Aggregated"], "resumen_rutas.csv")
    guardar(total, "resumen_etapas.csv")
    asistente = medir_asistente()
    revision = cumplimiento(total, asistente)
    if revision is not None:
        guardar(revision, "cumplimiento_umbrales.csv")

    print("\nResumen por etapa (solo el tramo con todos los usuarios activos):")
    print(total.to_string(index=False))
    if asistente:
        print("\nAsistente:", asistente)
    if revision is not None:
        print("\nUmbrales de los RNF:")
        print(revision[["rnf", "usuarios", "metrica", "operador", "umbral", "medido", "estado"]].to_string(index=False))

    guardar_metadatos([LOCUSTFILE, UMBRALES] if UMBRALES.exists() else [LOCUSTFILE], {
        "host": HOST, "etapas_usuarios": ETAPAS, "duracion_por_etapa": DURACION, "semilla": int(SEMILLA),
        "cuentas_de_prueba": int(len(pd.read_csv(CUENTAS))), "locust": version_locust(), "gunicorn": gunicorn(),
        "asistente": asistente, "pausa_asistente_s": PAUSA_ASISTENTE,
        "nota": "Los tiempos se midieron desde el equipo que ejecutó Locust: incluyen la red hasta Railway. "
                "RNF-03 (memoria) se evidencia con la captura del panel Metrics de Railway.",
    })


if __name__ == "__main__":
    main()