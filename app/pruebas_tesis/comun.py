"""Utilidades compartidas por los scripts de pruebas de la tesis (05/12/2026).

Cada script registra sus casos con `Informe` y al terminar escribe, en pruebas_tesis/resultados/:
  - <tipo>.json: todos los datos, para armar el documento y la matriz de pruebas (plantilla Excel).
  - <tipo>.md: el mismo contenido en texto legible.
  - evidencias/: el HTML de las pantallas finales (con los estilos incluidos), para capturar la pantalla.

Seguridad: las cuentas, empresas y documentos de prueba se crean en una base SQLite TEMPORAL que se borra al
terminar. La base de convocatorias (DATABASE_URL, Neon) solo se lee: cualquier INSERT, UPDATE o DELETE sobre
ella se bloquea y la prueba que lo intente queda registrada como fallida.
"""
import io
import json
import os
import platform
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import traceback
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent.parent
REPO_DIR = APP_DIR.parent
if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))
os.chdir(APP_DIR)                       # la app lee data/ y prompts/ con rutas relativas a app/

import config  # noqa: E402  (después de ajustar sys.path)

RESULTS_DIR = APP_DIR / "pruebas_tesis" / "resultados"
EVIDENCE_DIR = RESULTS_DIR / "evidencias"

PASE, OBSERVADO, NO_EJECUTADO = "PASE", "OBSERVADO", "NO EJECUTADO"
SYMBOL = {PASE: "✔", OBSERVADO: "✘", NO_EJECUTADO: "–"}

# Bienes del catálogo usados como datos de prueba (los mismos de las pruebas automáticas del repositorio)
CEMENTO_TIPO_I = 12771        # cemento portland tipo I: con veredicto y confianza alta
MALLA_ALAMBRE = 315597        # malla de alambre galvanizada: entre 5 y 9 adjudicaciones (rango sin veredicto)

CLAVE_PRUEBA = "Prueba#2026"


class NoDisponible(Exception):
    """El caso no se puede ejecutar en este equipo (falta una clave, la base o la conexión)."""


# ---------------------------------------------------------------------------
# Registro de casos
# ---------------------------------------------------------------------------
class Caso:
    """Un caso de prueba con sus condiciones (pasos). Sigue las dos plantillas del asesor."""

    def __init__(self, informe, id, nombre, **datos):
        self.informe = informe
        self.data = {
            "id": id, "nombre": nombre,
            "caso_uso": datos.get("caso_uso", ""), "area": datos.get("area", ""),
            "rol": datos.get("rol", "Representante de la pyme"),
            "metodo": datos.get("metodo", ""), "entorno": datos.get("entorno", ""),
            "parametros": datos.get("parametros", []), "modulos": datos.get("modulos", []),
            "dependencias": datos.get("dependencias", ""), "procedimiento": datos.get("procedimiento", ""),
            "condiciones": [], "evidencias": [], "notas": [],
            "estado": None, "severidad": None, "segundos": None, "error": None,
        }

    def paso(self, entrada, esperado, obtenido, ok, dato=""):
        """Una condición inicial / paso: qué se ingresó, qué se esperaba y qué pasó."""
        self.data["condiciones"].append({
            "n": len(self.data["condiciones"]) + 1, "entrada": str(entrada), "dato": str(dato),
            "esperado": str(esperado), "obtenido": str(obtenido),
            "estado": PASE if ok else OBSERVADO,
        })
        return ok

    def nota(self, texto):
        self.data["notas"].append(str(texto))

    def evidencia(self, nombre, html):
        """Guarda el HTML de una pantalla con los estilos de la app incluidos (se abre sin servidor)."""
        EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
        css_file = APP_DIR / "static" / "css" / "styles.css"
        css = css_file.read_text(encoding="utf-8") if css_file.exists() else ""
        html = re.sub(r'<link rel="stylesheet" href="/static/css/styles\.css[^"]*">',
                      lambda _m: f"<style>{css}</style>", html)
        html = re.sub(r'<script src="/static/[^"]+"[^>]*></script>', "", html)
        path = EVIDENCE_DIR / f"{self.data['id']}_{nombre}.html"
        path.write_text(html, encoding="utf-8")
        self.data["evidencias"].append(str(path.relative_to(RESULTS_DIR)))


class Informe:
    def __init__(self, tipo, titulo, metodo_general=""):
        self.tipo, self.titulo, self.metodo_general = tipo, titulo, metodo_general
        self.casos = []
        self.inicio = datetime.now()

    @contextmanager
    def caso(self, id, nombre, severidad_si_falla=3, **datos):
        """Ejecuta un caso. Una excepción no detiene el script: el caso queda OBSERVADO con el error."""
        caso = Caso(self, id, nombre, **datos)
        start = time.monotonic()
        print(f"\n▶ {id} · {nombre}", flush=True)
        try:
            yield caso
        except NoDisponible as e:
            caso.data["estado"] = NO_EJECUTADO
            caso.data["error"] = str(e)
        except Exception as e:                                  # se informa y se sigue
            caso.data["error"] = f"{type(e).__name__}: {e}\n{traceback.format_exc(limit=4)}"
        caso.data["segundos"] = round(time.monotonic() - start, 1)
        if caso.data["estado"] is None:
            ok = not caso.data["error"] and caso.data["condiciones"] and all(
                c["estado"] == PASE for c in caso.data["condiciones"])
            caso.data["estado"] = PASE if ok else OBSERVADO
        if caso.data["estado"] == OBSERVADO:
            caso.data["severidad"] = severidad_si_falla
        for c in caso.data["condiciones"]:
            print(f"   {SYMBOL[c['estado']]} {c['n']}. {c['entrada'][:90]}\n"
                  f"      esperado: {c['esperado'][:110]}\n      obtenido: {c['obtenido'][:110]}")
        if caso.data["error"]:
            print("   ! " + caso.data["error"].splitlines()[0])
        print(f"   {SYMBOL[caso.data['estado']]} {caso.data['estado']} ({caso.data['segundos']} s)", flush=True)
        self.casos.append(caso.data)

    def guardar(self):
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        data = {"tipo": self.tipo, "titulo": self.titulo, "metodo_general": self.metodo_general,
                "fecha": self.inicio.strftime("%Y-%m-%d %H:%M"), "entorno": entorno(), "casos": self.casos}
        (RESULTS_DIR / f"{self.tipo}.json").write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str),
                                                      encoding="utf-8")
        (RESULTS_DIR / f"{self.tipo}.md").write_text(markdown(data), encoding="utf-8")
        counts = {s: sum(1 for c in self.casos if c["estado"] == s) for s in (PASE, OBSERVADO, NO_EJECUTADO)}
        print(f"\n{self.titulo}: {counts[PASE]} PASE · {counts[OBSERVADO]} OBSERVADO · "
              f"{counts[NO_EJECUTADO]} NO EJECUTADO")
        print(f"Resultados: {RESULTS_DIR / (self.tipo + '.json')} y {self.tipo}.md")
        return 0 if counts[OBSERVADO] == 0 else 1


def markdown(data):
    out = [f"# {data['titulo']}", "", f"Fecha: {data['fecha']}", ""]
    out += [f"- {k}: {v}" for k, v in data["entorno"].items()]
    for c in data["casos"]:
        out += ["", f"## {c['id']} · {c['nombre']} — {c['estado']}",
                f"Caso de uso: {c['caso_uso']} · Área: {c['area']} · Método: {c['metodo']} · {c['segundos']} s"]
        if c["entorno"]:
            out.append(f"Entorno: {c['entorno']}")
        out += ["", "| # | Entrada | Esperado | Obtenido | Estado |", "|---|---|---|---|---|"]
        for p in c["condiciones"]:
            cell = lambda s: str(s).replace("|", "/").replace("\n", " ")
            out.append(f"| {p['n']} | {cell(p['entrada'])} | {cell(p['esperado'])} | {cell(p['obtenido'])} | {p['estado']} |")
        for n in c["notas"]:
            out.append(f"- Nota: {n}")
        if c["error"]:
            out += ["", "```", c["error"], "```"]
        if c["evidencias"]:
            out.append("Evidencias: " + ", ".join(c["evidencias"]))
    return "\n".join(out) + "\n"


def entorno():
    """Datos del equipo y la configuración, sin claves."""
    commit = ""
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=REPO_DIR, capture_output=True,
                                text=True, timeout=5).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        pass
    db_url = config.DATABASE_URL or ""
    return {
        "sistema": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "python": platform.python_version(),
        "commit": commit or "desconocido",
        "modelo_texto": config.MODEL, "modelo_vectores": config.EMBEDDING_MODEL,
        "gemini_configurado": "sí" if config.GEMINI_API_KEY else "no",
        "base_convocatorias": ("Neon (PostgreSQL)" if "neon" in db_url else
                               "PostgreSQL" if db_url.startswith("postgres") else
                               "SQLite" if db_url.startswith("sqlite") else "no configurada"),
        "base_cuentas_de_prueba": "SQLite temporal (se borra al terminar)",
        "langsmith": "activo" if os.environ.get("LANGSMITH_TRACING", "").lower() == "true" else "inactivo",
        "ocr": config.OCR_ENGINE,
    }


# ---------------------------------------------------------------------------
# Servicios: Gemini y la base de convocatorias en solo lectura
# ---------------------------------------------------------------------------
def requiere_gemini():
    if not config.GEMINI_API_KEY:
        raise NoDisponible("Falta GEMINI_API_KEY en el .env.")


_guarded = set()


def base_convocatorias():
    """Fábrica de sesiones de la base de convocatorias, con escritura bloqueada."""
    from sqlalchemy import event
    from services import tenders
    if not config.DATABASE_URL:
        raise NoDisponible("Falta DATABASE_URL (base de convocatorias) en el .env.")
    try:
        factory = tenders._session_factory()
    except tenders.TendersUnavailable as e:
        raise NoDisponible(f"No se pudo abrir la base de convocatorias: {e}")
    engine = factory.kw["bind"]
    if id(engine) not in _guarded:
        def solo_lectura(conn, cursor, statement, params, context, executemany):
            if re.match(r"\s*(INSERT|UPDATE|DELETE|ALTER|CREATE|DROP|TRUNCATE)\b", statement, re.I):
                raise RuntimeError("Bloqueado por las pruebas: se intentó escribir en la base de convocatorias.")
        event.listen(engine, "before_cursor_execute", solo_lectura)
        _guarded.add(id(engine))
    return factory


def convocatoria_de_muestra(con_requisitos=True, categoria=None):
    """Una convocatoria vigente real, de preferencia con requisitos ya leídos de sus bases."""
    from sqlalchemy import select
    from services import db
    factory = base_convocatorias()
    with factory() as session:
        query = select(db.Tender).where(db.Tender.state == "vigente")
        if categoria:
            query = query.where(db.Tender.category == categoria)
        if con_requisitos:
            query = query.where(db.Tender.requirements_status == "extraido")
        row = session.scalars(query.order_by(db.Tender.published_at.desc()).limit(1)).first()
        if row is None and con_requisitos:
            return convocatoria_de_muestra(False, categoria)
        if row is None:
            raise NoDisponible("No hay convocatorias vigentes en la base; ejecute la ingesta primero.")
        return {"code": row.code, "title": row.title, "description": row.description, "category": row.category,
                "rubros": (row.rubros or "").split(), "requirements_status": row.requirements_status}


# ---------------------------------------------------------------------------
# Aplicación web con una base de cuentas temporal
# ---------------------------------------------------------------------------
@contextmanager
def app_de_prueba():
    """(cliente, fábrica de cuentas): la app real con cuentas en un SQLite temporal."""
    from flask.testing import FlaskClient
    from app import app
    from services import accounts, db

    class FormClient(FlaskClient):
        """Envía el token CSRF de la sesión, como el navegador."""
        def post(self, *args, **kwargs):
            with self.session_transaction() as sess:
                token = sess.setdefault("csrf_token", secrets.token_urlsafe(32))
            values = dict(kwargs.pop("data", {}) or {})
            values.setdefault("csrf_token", token)
            return super().post(*args, data=values, **kwargs)

    folder = tempfile.mkdtemp(prefix="pruebas_tesis_")
    engine = db.make_engine(f"sqlite:///{Path(folder) / 'cuentas.sqlite3'}")
    accounts.initialize_schema(engine)
    factory = db.make_session_factory(engine)
    previous = app.config.get("ACCOUNTS_SESSION_FACTORY")
    app.config["ACCOUNTS_SESSION_FACTORY"] = factory
    try:
        yield FormClient(app, app.response_class), factory
    finally:
        if previous is None:
            app.config.pop("ACCOUNTS_SESSION_FACTORY", None)
        else:
            app.config["ACCOUNTS_SESSION_FACTORY"] = previous
        engine.dispose()
        shutil.rmtree(folder, ignore_errors=True)


PERFIL = {"ruc": "20123456789", "company_name": "Empresa de Prueba SAC", "business_activity": "Venta de bienes al Estado",
          "rubros": "Combustibles", "monthly_sales": "150000.00", "experience_years": "6",
          "similar_contracts_amount": "300000.00", "specialized_staff": "Un ingeniero con cinco años de experiencia",
          "categories": ["bienes", "servicios"]}


def registrar(client, email="prueba@example.test", empresa="Empresa de Prueba SAC"):
    return client.post("/registro", data={"email": email, "company_name": empresa,
                                          "password": CLAVE_PRUEBA, "password_confirm": CLAVE_PRUEBA})


def pdf(paginas=1, cifrado=False, texto="Constancia de prueba"):
    """PDF real generado con pypdf (dependencia de la app)."""
    from pypdf import PdfWriter
    writer = PdfWriter()
    for _ in range(paginas):
        writer.add_blank_page(width=595, height=842)
    writer.add_metadata({"/Title": texto})
    if cifrado:
        writer.encrypt("clave de prueba")
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def texto(response):
    return response.get_data(as_text=True)


def tiene_error(html, campo):
    """True si la pantalla muestra un error en ese campo (resumen de errores o mensaje junto al campo)."""
    return (f'data-error-field="{campo}"' in html
            or re.search(rf'id="{campo}-error"[^>]*>\s*[^<\s]', html) is not None)


def mensaje_error(html, campo):
    found = re.search(rf'data-error-field="{campo}">([^<]+)<', html) or re.search(
        rf'id="{campo}-error"[^>]*>\s*([^<]+)<', html)
    return found.group(1).strip() if found else ""


def usuario_actual(client, factory):
    """Id de la cuenta con la que está autenticado el cliente."""
    from services import accounts
    with client.session_transaction() as sess:
        token = sess.get("auth_token")
    account = accounts.current_account(factory, token) if token else None
    return account["id"] if account else None


def subir_documento(client, contenido, nombre="constancia.pdf", tipo="rnp", vence="2027-12-31"):
    return client.post("/documentos", data={"document_type": tipo, "expires_on": vence,
                                            "file": (io.BytesIO(contenido), nombre)})


def pagina_de_json(titulo, html):
    """Envuelve la respuesta del asistente (JSON con HTML) en una página para guardarla como evidencia."""
    return (f'<!doctype html><html lang="es"><head><meta charset="utf-8"><title>{titulo}</title>'
            '<link rel="stylesheet" href="/static/css/styles.css"></head><body><main class="container">'
            f'<h1>{titulo}</h1><div class="assistant-answer">{html}</div></main></body></html>')