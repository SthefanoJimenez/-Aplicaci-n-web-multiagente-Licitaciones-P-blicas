"""Comportamiento de los usuarios simulados para la prueba de carga (RNF de rendimiento y concurrencia).

No se ejecuta solo: lo lanza ../10_carga.py por etapas (2, 10, 25 y 50 usuarios por defecto). La etapa
mínima es de 2 para que haya al menos un visitante y una empresa con sesión.

Dos perfiles, mezclados 60/40:
  - Visitante: inicio, panorama (con y sin filtros), ficha de un bien, convocatorias y ficha de una convocatoria.
  - Empresa con sesión: evaluar mi producto -> catálogo directo (TF-IDF) -> confirmar -> mercado -> veredicto,
    y además perfil y documentos.

Fuera de la carga, a propósito:
  - Las rutas que llaman a Gemini (POST /candidatos y /asistente/mensaje). Con ellas, la prueba mediría la cuota
    por minuto de Google y no la capacidad del servidor, y gastaría la cuota del proyecto.
  - Cualquier ruta que suba, edite o borre archivos o datos de empresa. La única escritura es la de /confirmar,
    que recuerda el último producto evaluado de la cuenta de prueba, igual que en el uso real.

Determinismo: cada usuario simulado tiene su propio generador aleatorio con semilla fija (SEMILLA + número de
usuario) y con él elige la siguiente acción, los datos y la pausa. Así la secuencia de acciones de cada usuario
es la misma en cada corrida (no se usa el sorteo global de Locust, que se comparte entre usuarios). Los tiempos de respuesta
sí varían entre corridas, como en toda prueba de carga: por eso se informan percentiles y se guarda el detalle.

Sesión: el ingreso permite 8 intentos por correo y dirección cada 15 minutos (app/services/accounts.py). Por eso
cada cuenta de prueba ingresa UNA vez por etapa y los usuarios simulados que la usan copian su cookie de sesión,
en lugar de enviar cientos de POST /ingresar que el propio sistema bloquearía con 429.
"""
import csv
import itertools
import os
import random
import re
from pathlib import Path

from gevent.lock import Semaphore
from locust import HttpUser, task

SEMILLA = int(os.environ.get("SEMILLA", "42"))
CUENTAS = Path(os.environ.get("CARGA_CUENTAS", Path(__file__).with_name("cuentas.csv")))

# Descripciones del flujo «Evaluar mi producto», como las escribiría un empresario.
DESCRIPCIONES = [
    "cemento portland tipo I en bolsa de 42.5 kg",
    "petróleo diésel B5",
    "gasolina de 90 octanos",
    "papel bond A4 de 75 gramos",
    "agua de mesa sin gas en bidón de 20 litros",
    "guantes de nitrilo talla M",
    "fierro corrugado de 1/2 pulgada",
    "arroz pilado superior",
    "tóner para impresora láser",
    "mascarilla quirúrgica descartable",
]
# Filtros del panorama (nombres de parámetro de app.py: anio, lugar, mes, bien).
FILTROS_PANORAMA = [
    {"anio": "2025"},
    {"anio": "2024", "lugar": "LA LIBERTAD"},
    {"bien": "cemento"},
    {"anio": "2025", "mes": "3"},
    {"lugar": "LIMA"},
]
BIENES = [12771, 234123, 259255]                     # fichas de bien del panorama (CUBSO)
FILTROS_CONVOCATORIAS = [{}, {"categoria": "bienes"}, {"q": "combustible"}, {"departamento": "LA LIBERTAD"}]
COSTOS = ["25.00", "31.10", "40.00"]                 # uno por cada veredicto posible en el bien típico

CSRF = re.compile(r'name="csrf_token"\s+value="([^"]+)"')
CODIGO_CANDIDATO = re.compile(r'name="code"\s+value="(\d+)"')
FICHA_CONVOCATORIA = re.compile(r'href="/convocatorias/([^"/?#]+)"')

_contador = itertools.count()
_contador_empresas = itertools.count()             # reparte las cuentas en orden entre los usuarios Empresa
_fichas = []                                          # códigos de convocatoria leídos del listado, compartidos
_sesiones = {}                                        # correo -> cookies de la sesión iniciada en esta etapa
_candados = {}


def _cuentas():
    if not CUENTAS.exists():
        return []
    with CUENTAS.open(encoding="utf-8-sig", newline="") as f:
        return [(r["email"].strip(), r["clave"]) for r in csv.DictReader(f) if (r.get("email") or "").strip()]


CUENTAS_PRUEBA = _cuentas()


class _Base(HttpUser):
    abstract = True

    def on_start(self):
        self.n = next(_contador)
        self.rng = random.Random(SEMILLA + self.n)

    def wait_time(self):
        # Pausa de lectura entre páginas: 1 a 3 s, con la semilla del usuario.
        return self.rng.uniform(1, 3)

    def _get(self, url, nombre=None, **kw):
        with self.client.get(url, name=nombre or url, catch_response=True, **kw) as r:
            if r.status_code >= 400:
                r.failure(f"HTTP {r.status_code}")
            elif "/ingresar" in r.url and "/ingresar" not in url:
                r.failure("La sesión se perdió: redirigió al ingreso")
            else:
                r.success()
            return r


class Visitante(_Base):
    weight = 3

    @task
    def paso(self):
        accion = self.rng.choices(
            [self.inicio, self.panorama, self.ficha_bien, self.convocatorias, self.ficha_convocatoria,
             self.catalogo_directo], weights=[2, 3, 1, 3, 2, 1])[0]
        accion()

    def inicio(self):
        self._get("/")

    def panorama(self):
        if self.rng.random() < 0.5:
            self._get("/panorama")
        else:
            self._get("/panorama", "/panorama?[filtros]", params=self.rng.choice(FILTROS_PANORAMA))

    def ficha_bien(self):
        self._get(f"/panorama/bien/{self.rng.choice(BIENES)}", "/panorama/bien/[codigo]")

    def convocatorias(self):
        r = self._get("/convocatorias", "/convocatorias?[filtros]", params=self.rng.choice(FILTROS_CONVOCATORIAS))
        if not _fichas and r.ok:
            _fichas.extend(sorted({c for c in FICHA_CONVOCATORIA.findall(r.text) if c != "estado"}))

    def ficha_convocatoria(self):
        if _fichas:
            self._get(f"/convocatorias/{self.rng.choice(_fichas)}", "/convocatorias/[codigo]")

    def catalogo_directo(self):
        self._get("/candidatos/directo", "/candidatos/directo?description=[...]",
                  params={"description": self.rng.choice(DESCRIPCIONES)})


class Empresa(_Base):
    weight = 2

    def on_start(self):
        super().on_start()
        if not CUENTAS_PRUEBA:
            raise RuntimeError(f"No hay cuentas de prueba en {CUENTAS} (vea cuentas_ejemplo.csv).")
        self.email, clave = CUENTAS_PRUEBA[next(_contador_empresas) % len(CUENTAS_PRUEBA)]
        candado = _candados.setdefault(self.email, Semaphore())
        with candado:
            if self.email not in _sesiones:
                r = self.client.get("/ingresar", name="/ingresar (GET)")
                token = CSRF.search(r.text)
                resp = self.client.post("/ingresar", name="/ingresar (POST, 1 por cuenta y etapa)",
                                        data={"email": self.email, "password": clave,
                                              "csrf_token": token.group(1) if token else ""})
                if "/ingresar" in resp.url:
                    raise RuntimeError(f"No se pudo ingresar con {self.email} (HTTP {resp.status_code}).")
                _sesiones[self.email] = list(self.client.cookies)
                return
        for cookie in _sesiones[self.email]:
            self.client.cookies.set_cookie(cookie)

    @task
    def paso(self):
        accion = self.rng.choices([self.evaluar_producto, self.perfil, self.documentos, self.convocatorias_para_mi],
                                  weights=[4, 1, 1, 1])[0]
        accion()

    def _csrf(self, html):
        m = CSRF.search(html)
        return m.group(1) if m else ""

    def evaluar_producto(self):
        """Flujo principal (HU-001 a HU-004), sin el clasificador con IA."""
        r = self._get("/evaluar/mi-producto", params={"cambiar": "1"}, nombre="/evaluar/mi-producto")
        token = self._csrf(r.text)
        r = self._get("/candidatos/directo", "/candidatos/directo?description=[...]",
                      params={"description": self.rng.choice(DESCRIPCIONES)})
        codigos = CODIGO_CANDIDATO.findall(r.text)
        token = self._csrf(r.text) or token
        if not codigos:
            return
        with self.client.post("/confirmar", data={"code": codigos[0], "csrf_token": token},
                              name="/confirmar", catch_response=True) as c:
            if c.status_code >= 400 or "/ingresar" in c.url:
                c.failure(f"HTTP {c.status_code} en {c.url}")
                return
            c.success()
        r = self._get("/mercado")
        if 'href="/costo"' not in r.text:
            return                                    # bien sin evidencia suficiente: no hay veredicto
        r = self._get("/costo")
        token = self._csrf(r.text) or token
        with self.client.post("/veredicto", name="/veredicto", catch_response=True,
                              data={"cost": self.rng.choice(COSTOS), "rnp": "si", "csrf_token": token}) as v:
            if v.status_code >= 400 or "/ingresar" in v.url:
                v.failure(f"HTTP {v.status_code} en {v.url}")
            else:
                v.success()

    def perfil(self):
        self._get("/perfil")

    def documentos(self):
        self._get("/documentos")

    def convocatorias_para_mi(self):
        self._get("/convocatorias", "/convocatorias?para_mi=1", params={"para_mi": "1"})