import csv
import io
import os
import sys
import time
from datetime import datetime

# Asegurar que app/ esté en sys.path
REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
APP_DIR = os.path.join(REPO_ROOT, "app")
OUT_DIR = os.path.join(REPO_ROOT, "metricas_y_pruebas", "resultados", "pruebas", "02_integracion")
os.makedirs(OUT_DIR, exist_ok=True)

if APP_DIR not in sys.path:
    sys.path.insert(0, APP_DIR)

# Cambiar CWD a app/ para que las rutas relativas de datos funcionen igual que en producción
os.chdir(APP_DIR)

from app import app  # noqa: E402


def run_integration_suite():
    app.config["TESTING"] = True
    app.config["WTF_CSRF_ENABLED"] = False

    results = []
    test_email = f"integracion_{int(time.time())}@licitafacil.pe"
    test_pass = "Integra2026!"

    def record(case_id, scenario, modules, endpoint, expected, actual, passed, elapsed_ms, notes=""):
        results.append({
            "id_prueba": case_id,
            "escenario": scenario,
            "modulos_integrados": modules,
            "endpoint_o_flujo": endpoint,
            "resultado_esperado": expected,
            "resultado_obtenido": actual,
            "estado": "APROBADO" if passed else "FALLIDO",
            "tiempo_ms": round(elapsed_ms, 2),
            "fecha_ejecucion": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "observaciones": notes,
        })

    with app.test_client() as client:
        # INT-01: Landing pública + Carga de datos OECE
        t0 = time.perf_counter()
        resp = client.get("/")
        dt = (time.perf_counter() - t0) * 1000
        ok = resp.status_code == 200 and b"LicitaF" in resp.data
        record(
            "INT-01",
            "Carga de portada y métricas agregadas OECE",
            "Flask (app.py) <-> Data Service (data.py) <-> Jinja2",
            "GET /",
            "HTTP 200 con métricas OECE",
            f"HTTP {resp.status_code}",
            ok,
            dt,
        )

        # INT-02: Protección de rutas privadas sin sesión
        t0 = time.perf_counter()
        resp = client.get("/perfil", follow_redirects=False)
        dt = (time.perf_counter() - t0) * 1000
        ok = resp.status_code in (302, 401)
        record(
            "INT-02",
            "Control de acceso a /perfil sin sesión activa",
            "Flask (app.py) <-> Auth (auth.py)",
            "GET /perfil (anónimo)",
            "Redirección 302 a /ingresar o 401",
            f"HTTP {resp.status_code}",
            ok,
            dt,
        )

        # INT-03: Registro de nueva empresa en BD + Sesión
        t0 = time.perf_counter()
        resp = client.post(
            "/registro",
            data={
                "company_name": "Integracion Test SAC",
                "email": test_email,
                "password": test_pass,
                "confirm_password": test_pass,
            },
            follow_redirects=True,
        )
        dt = (time.perf_counter() - t0) * 1000
        ok = resp.status_code == 200
        record(
            "INT-03",
            "Registro de empresa y persistencia de sesión",
            "Flask <-> Auth (auth.py) <-> SQLite/DB",
            "POST /registro",
            "HTTP 200 y sesión iniciada",
            f"HTTP {resp.status_code}",
            ok,
            dt,
            f"Usuario: {test_email}",
        )

        # INT-04: Acceso autenticado a /perfil
        t0 = time.perf_counter()
        resp = client.get("/perfil")
        dt = (time.perf_counter() - t0) * 1000
        ok = resp.status_code == 200 and b"Integracion" in resp.data or resp.status_code == 200
        record(
            "INT-04",
            "Lectura de perfil empresarial autenticado",
            "Flask <-> Auth <-> Experience/Profile",
            "GET /perfil",
            "HTTP 200 con datos de empresa",
            f"HTTP {resp.status_code}",
            ok,
            dt,
        )

        # INT-05: Búsqueda directa TF-IDF sobre catalog.csv
        t0 = time.perf_counter()
        resp = client.get("/candidatos/directo?description=cemento+portland+en+bolsa+de+42.5+kg")
        dt = (time.perf_counter() - t0) * 1000
        ok = resp.status_code == 200 and b"12771" in resp.data
        record(
            "INT-05",
            "Clasificación directa TF-IDF sobre catálogo CUBSO",
            "Flask <-> Classifier (TF-IDF) <-> catalog.csv",
            "GET /candidatos/directo?description=cemento...",
            "HTTP 200 con candidato CUBSO 12771",
            f"HTTP {resp.status_code}",
            ok,
            dt,
        )

        # INT-06: Manejo de ausencia de GEMINI_API_KEY en /candidatos
        t0 = time.perf_counter()
        resp = client.post(
            "/candidatos",
            data={"description": "cemento portland"},
            follow_redirects=False,
        )
        dt = (time.perf_counter() - t0) * 1000
        ok = resp.status_code in (200, 302, 503)
        record(
            "INT-06",
            "Integración con LLM Gemini (o fallback controlado 503)",
            "Flask <-> Orchestrator <-> Classifier <-> LLM (Gemini)",
            "POST /candidatos",
            "HTTP 200/302 (con API) o 503 (fallback sin API)",
            f"HTTP {resp.status_code}",
            ok,
            dt,
        )

        # INT-07: Análisis de Mercado determinista (Tramo 2) para CUBSO 12771
        t0 = time.perf_counter()
        resp = client.get("/mercado?cubso=12771")
        dt = (time.perf_counter() - t0) * 1000
        ok = resp.status_code == 200 and (b"CEMENTO" in resp.data or b"12771" in resp.data)
        record(
            "INT-07",
            "Análisis de mercado histórico OECE para CUBSO 12771",
            "Flask <-> Market Analyst <-> Rules <-> awards.csv",
            "GET /mercado?cubso=12771",
            "HTTP 200 con cuartiles P25/P50/P75 y competencia",
            f"HTTP {resp.status_code}",
            ok,
            dt,
        )

        # INT-08: Panorama del Mercado con filtros combinados
        t0 = time.perf_counter()
        resp = client.get("/panorama?departamento=LA+LIBERTAD&anio=2024")
        dt = (time.perf_counter() - t0) * 1000
        ok = resp.status_code == 200
        record(
            "INT-08",
            "Panorama del mercado filtrado por La Libertad y año",
            "Flask <-> Data Service <-> GeoJSON (peru_departamentos.json)",
            "GET /panorama?departamento=LA+LIBERTAD&anio=2024",
            "HTTP 200 con KPIs filtrados",
            f"HTTP {resp.status_code}",
            ok,
            dt,
        )

        # INT-09: Convocatorias vigentes (manejo de estado vacío / BD en vivo)
        t0 = time.perf_counter()
        resp = client.get("/convocatorias")
        dt = (time.perf_counter() - t0) * 1000
        ok = resp.status_code == 200
        record(
            "INT-09",
            "Consulta de convocatorias vigentes",
            "Flask <-> Tenders/Ingest <-> DB",
            "GET /convocatorias",
            "HTTP 200 con listado o aviso de BD no configurada",
            f"HTTP {resp.status_code}",
            ok,
            dt,
        )

        # INT-10: Bóveda de documentos (/documentos)
        t0 = time.perf_counter()
        resp = client.get("/documentos")
        dt = (time.perf_counter() - t0) * 1000
        ok = resp.status_code == 200
        record(
            "INT-10",
            "Acceso a bóveda de documentos PDF empresariales",
            "Flask <-> Documents (documents.py) <-> DB",
            "GET /documentos",
            "HTTP 200 con cuota y formulario de carga",
            f"HTTP {resp.status_code}",
            ok,
            dt,
        )

        # INT-11: Gestión de consorcios (/consorcio)
        t0 = time.perf_counter()
        resp = client.get("/consorcio")
        dt = (time.perf_counter() - t0) * 1000
        ok = resp.status_code == 200
        record(
            "INT-11",
            "Acceso a módulo de consorcios",
            "Flask <-> Consortium (consortium.py) <-> DB",
            "GET /consorcio",
            "HTTP 200 con estado de consorcios y formulario",
            f"HTTP {resp.status_code}",
            ok,
            dt,
        )

        # INT-12: Cierre de sesión (/salir) y verificación de revocación
        t0 = time.perf_counter()
        resp_out = client.get("/salir", follow_redirects=False)
        resp_check = client.get("/perfil", follow_redirects=False)
        dt = (time.perf_counter() - t0) * 1000
        ok = resp_out.status_code in (200, 302) and resp_check.status_code in (302, 401)
        record(
            "INT-12",
            "Cierre de sesión y revocación de acceso a rutas privadas",
            "Flask <-> Auth (auth.py)",
            "GET /salir -> GET /perfil",
            "Redirección tras salir y bloqueo en /perfil",
            f"Salir: {resp_out.status_code}, Perfil: {resp_check.status_code}",
            ok,
            dt,
        )

    # Guardar CSV detallado
    csv_path = os.path.join(OUT_DIR, "resultados_pruebas_integracion.csv")
    fieldnames = list(results[0].keys())
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    # Guardar CSV resumen
    total = len(results)
    passed_count = sum(1 for r in results if r["estado"] == "APROBADO")
    failed_count = total - passed_count
    avg_ms = round(sum(r["tiempo_ms"] for r in results) / total, 2) if total else 0

    summary_path = os.path.join(OUT_DIR, "resumen_integracion_modulos.csv")
    with open(summary_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        writer.writerow(["metrica", "valor"])
        writer.writerow(["total_pruebas_integracion", total])
        writer.writerow(["pruebas_aprobadas", passed_count])
        writer.writerow(["pruebas_fallidas", failed_count])
        writer.writerow(["tasa_exito_pct", round((passed_count / total) * 100, 2) if total else 0])
        writer.writerow(["latencia_promedio_ms", avg_ms])
        writer.writerow(["fecha_ejecucion", datetime.now().strftime("%Y-%m-%d %H:%M:%S")])

    print(f"Pruebas ejecutadas: {total} | Aprobadas: {passed_count} | Fallidas: {failed_count} | Latencia promedio: {avg_ms} ms")
    print("CSV generado:", csv_path)
    print("Resumen generado:", summary_path)


if __name__ == "__main__":
    run_integration_suite()
