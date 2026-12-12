
import csv
import random
import re
import uuid
from pathlib import Path

from locust import HttpUser, between, task

CSRF = re.compile(r'name="csrf_token"\s+value="([^"]+)"')
CODIGOS = re.compile(r'name="code"\s+value="(\d+)"')
CONSULTAS_CSV = Path(__file__).resolve().parent.parent / "app" / "tests" / "queries_hu001.csv"
CLAVE = "Locust#2026a"  # cumple la política: mayúscula, minúscula, número y símbolo


def _descripciones():
    """Las mismas descripciones de bienes de HU-001 (sin servicios ni bienes fuera del catálogo)."""
    try:
        with open(CONSULTAS_CSV, encoding="utf-8-sig") as f:
            filas = [r["descripcion"] for r in csv.DictReader(f)
                     if r["tipo"] not in ("Servicio", "Bien fuera del catálogo")]
        if filas:
            return filas
    except (OSError, KeyError):
        pass
    return ["cemento portland tipo I", "petroleo diesel", "huevos de gallina", "arena gruesa"]


DESCRIPCIONES = _descripciones()


def _token(html):
    m = CSRF.search(html or "")
    return m.group(1) if m else ""


class VisitantePublico(HttpUser):
    """Usuario sin sesión que solo consulta información."""
    weight = 3
    wait_time = between(1, 3)  # pausa de «lectura» entre páginas

    @task(4)
    def portada(self):
        self.client.get("/", name="GET / (portada)")

    @task(3)
    def panorama(self):
        self.client.get("/panorama", name="GET /panorama")

    @task(3)
    def convocatorias(self):
        self.client.get("/convocatorias", name="GET /convocatorias")

    @task(1)
    def rubros(self):
        self.client.get("/rubros", name="GET /rubros")

    @task(1)
    def datos(self):
        self.client.get("/datos", name="GET /datos")


class EmpresaEvaluando(HttpUser):
    """Empresa con sesión que evalúa un bien de principio a fin."""
    weight = 1
    wait_time = between(2, 5)

    def on_start(self):
        """Se ejecuta una vez por usuario virtual: crea su cuenta e inicia sesión."""
        self.ok = False
        r = self.client.get("/registro", name="GET /registro")
        correo = f"locust-{uuid.uuid4().hex[:12]}@example.com"
        with self.client.post("/registro", name="POST /registro", catch_response=True, data={
            "csrf_token": _token(r.text), "email": correo, "company_name": "Empresa de prueba de carga",
            "password": CLAVE, "password_confirm": CLAVE,
        }) as r:
            if r.status_code == 200 and "/perfil" in r.url:
                self.ok = True
                r.success()
            else:
                r.failure(f"No se pudo registrar ({r.status_code})")

    @task
    def evaluar_un_bien(self):
        if not self.ok:
            return
        # Paso 1: describir el bien
        r = self.client.get("/evaluar", name="1 GET /evaluar")
        token = _token(r.text)

        # Paso 2: candidatos del catálogo (TF-IDF, sin Gemini)
        with self.client.post("/candidatos/directo", name="2 POST /candidatos/directo", catch_response=True,
                              data={"csrf_token": token, "description": random.choice(DESCRIPCIONES)}) as r:
            codigos = CODIGOS.findall(r.text)
            if r.status_code != 200:
                r.failure(f"HTTP {r.status_code}")
                return
            r.success()
        if not codigos:
            return  # «Sin evidencia para evaluar»: respuesta correcta, el flujo termina aquí

        # Paso 3: confirmar el primer candidato y ver el mercado
        with self.client.post("/confirmar", name="3 POST /confirmar -> /mercado", catch_response=True,
                              data={"csrf_token": _token(r.text), "code": codigos[0]}) as r:
            if r.status_code != 200 or "/evaluar" in r.url:
                r.failure(f"No llegó al mercado ({r.status_code})")
                return
            r.success()

        # Paso 4: ingresar el costo (solo existe si el bien tiene evidencia suficiente)
        r = self.client.get("/costo", name="4 GET /costo")
        if "/costo" not in r.url:
            return  # el bien no tiene evidencia para veredicto: lo redirige al mercado

        # Paso 5: veredicto
        with self.client.post("/veredicto", name="5 POST /veredicto", catch_response=True, data={
            "csrf_token": _token(r.text), "cost": f"{random.uniform(1, 500):.2f}", "rnp": "si",
        }) as r:
            if r.status_code != 200 or "/evaluar" in r.url:
                r.failure(f"Sin veredicto ({r.status_code})")
            else:
                r.success()