"""Funciones compartidas por los scripts de requerimientos no funcionales (12 a 16).

Los scripts 12 a 15 corren la aplicación real (rutas, plantillas, agentes y servicios) con el cliente de
pruebas de Flask, sin navegador, sin internet y sin tocar producción:
  - cuentas en un SQLite temporal que se borra al terminar;
  - convocatorias en otro SQLite temporal con datos de ejemplo;
  - Gemini, el SEACE y la API del OECE reemplazados cuando la verificación lo necesita.

Cada verificación se registra con lo esperado, lo obtenido y si cumple. Salidas en resultados/<grupo>/<prueba>/:
verificaciones.csv (una fila por verificación), resumen.csv y metadatos.json.
"""
import io  # noqa: F401  (lo usan los scripts como rc.io)
import os
import re
import secrets
import shutil
import tempfile
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pandas as pd

from comun import guardar, guardar_metadatos, preparar_app

CLAVE = "Prueba#2026x"        # cumple la política: mayúscula, minúscula, número y símbolo


class Verificaciones:
    """Lista de verificaciones de un requisito. Determinista: mismas entradas, mismas filas."""

    def __init__(self, rnf, requisito):
        self.rnf, self.requisito, self.filas = rnf, requisito, []

    def check(self, aspecto, verificacion, esperado, obtenido, cumple):
        self.filas.append({"n": len(self.filas) + 1, "rnf": self.rnf, "aspecto": aspecto,
                           "verificacion": verificacion, "esperado": esperado, "obtenido": str(obtenido),
                           "cumple": bool(cumple)})
        print(f"  [{'OK' if cumple else 'NO'}] {aspecto}: {verificacion} -> {obtenido}")
        return cumple

    def guardar(self, entradas=(), extra=None):
        df = pd.DataFrame(self.filas)
        guardar(df, "verificaciones.csv")
        resumen = df.groupby("aspecto", sort=False)["cumple"].agg(verificaciones="count", cumplen="sum").reset_index()
        total = pd.DataFrame([{"aspecto": "Total", "verificaciones": len(df), "cumplen": int(df["cumple"].sum())}])
        resumen = pd.concat([resumen, total], ignore_index=True)
        resumen["cumple_pct"] = (100 * resumen["cumplen"] / resumen["verificaciones"]).round(1)
        resumen.insert(0, "rnf", self.rnf)
        guardar(resumen, "resumen.csv")
        guardar_metadatos(list(entradas), {"rnf": self.rnf, "requisito": self.requisito,
                                           "verificaciones": len(df), "cumplen": int(df["cumple"].sum()), **(extra or {})})
        print(f"\n{self.rnf}: {int(df['cumple'].sum())} de {len(df)} verificaciones cumplen.")
        return 0 if df["cumple"].all() else 1


def preparar():
    """App sin red ni claves reales; devuelve config."""
    for clave in ("GEMINI_API_KEY", "GOOGLE_API_KEY", "LANGSMITH_API_KEY", "DATABASE_URL", "ACCOUNTS_DATABASE_URL"):
        os.environ[clave] = ""
    preparar_app()
    import config
    config.RETRIES = 0                    # una falla simulada de Gemini no espera reintentos
    config.FALLBACK_MODEL = None
    return config


def pdf(texto="Constancia de prueba", paginas=1):
    """PDF válido generado con pypdf (dependencia de la app)."""
    from pypdf import PdfWriter
    writer = PdfWriter()
    for _ in range(paginas):
        writer.add_blank_page(width=595, height=842)
    writer.add_metadata({"/Title": texto})
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def _convocatorias_de_ejemplo(factory, now):
    from services import db
    with factory.begin() as session:
        session.add(db.IngestionRun(started_at=now - timedelta(hours=2), finished_at=now - timedelta(hours=1),
                                    status="ok", trigger="pruebas"))
        for i, (code, title, rubros) in enumerate([("900001", "Adquisición de cemento portland tipo I", "3011"),
                                                     ("900002", "Adquisición de petróleo diésel B5", "1510"),
                                                     ("900003", "Adquisición de útiles de oficina", "4412")]):
            tender = db.Tender(ocid=f"ocds-prueba-{code}", code=code, title=title, description=title,
                               method="Licitación Pública", category="bienes", rubros=rubros, state="vigente",
                               department="LA LIBERTAD", entity="Entidad de prueba", estimated_value=150000.0,
                               published_at=now - timedelta(days=i + 1), deadline_at=now + timedelta(days=10))
            tender.documents = [db.TenderDocument(title="Bases", url=f"https://prod2.seace.gob.pe/prueba/{code}.pdf",
                                                  doc_format="pdf", is_bases=True)]
            session.add(tender)


@contextmanager
def app_aislada():
    """(cliente, fábrica de cuentas, fábrica de convocatorias): la app real con dos SQLite temporales."""
    from flask.testing import FlaskClient
    from app import app
    from services import accounts, db, tenders

    class FormClient(FlaskClient):
        """Envía el token CSRF de la sesión, como el navegador. open(method='POST') lo omite a propósito."""
        def post(self, *args, **kwargs):
            with self.session_transaction() as sess:
                token = sess.setdefault("csrf_token", secrets.token_urlsafe(32))
            values = dict(kwargs.pop("data", {}) or {})
            values.setdefault("csrf_token", token)
            return super().post(*args, data=values, **kwargs)

    folder = Path(tempfile.mkdtemp(prefix="rnf_"))
    cuentas = db.make_engine(f"sqlite:///{folder / 'cuentas.sqlite3'}")
    accounts.initialize_schema(cuentas)
    convocatorias = db.make_engine(f"sqlite:///{folder / 'convocatorias.sqlite3'}")
    db.create_tables(convocatorias)
    fabrica_cuentas = db.make_session_factory(cuentas)
    fabrica_convocatorias = db.make_session_factory(convocatorias)
    _convocatorias_de_ejemplo(fabrica_convocatorias, datetime.now(timezone.utc))
    previous = app.config.get("ACCOUNTS_SESSION_FACTORY")
    app.config.update(ACCOUNTS_SESSION_FACTORY=fabrica_cuentas, TESTING=True)
    tenders.use_session_factory(fabrica_convocatorias)
    try:
        yield (lambda: FormClient(app, app.response_class)), fabrica_cuentas, fabrica_convocatorias
    finally:
        tenders.use_session_factory(None)
        if previous is None:
            app.config.pop("ACCOUNTS_SESSION_FACTORY", None)
        else:
            app.config["ACCOUNTS_SESSION_FACTORY"] = previous
        cuentas.dispose()
        convocatorias.dispose()
        shutil.rmtree(folder, ignore_errors=True)


def registrar(client, email, empresa="Empresa de Prueba SAC"):
    """Crea la cuenta desde el formulario real; el cliente queda con la sesión iniciada."""
    return client.post("/registro", data={"email": email, "company_name": empresa,
                                          "password": CLAVE, "password_confirm": CLAVE})


def texto(response):
    return response.get_data(as_text=True)


def contiene(html, frase):
    return re.sub(r"\s+", " ", frase) in re.sub(r"\s+", " ", html)


def falla_de_gemini():
    """Error del servidor de Gemini, como el que devuelve la API real cuando está saturada (HTTP 503)."""
    from google.genai import errors
    return errors.ServerError(503, {"error": {"code": 503, "message": "simulado: modelo no disponible",
                                              "status": "UNAVAILABLE"}})


class GeminiEspia:
    """Reemplaza el cliente de Gemini: guarda todo lo que la app intenta enviar y responde con una falla.

    Con la falla, la app sigue su camino sin modelo (texto determinista o aviso), como sin cuota.
    """

    def __init__(self):
        self.envios = []
        espia = self

        class _Models:
            def generate_content(self, model=None, contents=None, config=None, **kw):
                espia.envios.append(("generate_content", model, contents))
                raise falla_de_gemini()

            def embed_content(self, model=None, contents=None, config=None, **kw):
                espia.envios.append(("embed_content", model, contents))
                raise falla_de_gemini()

        self.models = _Models()

    def texto_enviado(self, envios=None):
        """Todo lo enviado, como texto (incluye bytes de archivos si los hubiera)."""
        partes = []

        def recorrer(x):
            if isinstance(x, (bytes, bytearray)):
                partes.append(bytes(x).decode("latin-1"))
            elif isinstance(x, str):
                partes.append(x)
            elif isinstance(x, (list, tuple)):
                for y in x:
                    recorrer(y)
            elif isinstance(x, dict):
                for y in x.values():
                    recorrer(y)
            elif x is not None:
                for nombre in ("text", "data", "inline_data", "parts", "file_data"):
                    valor = getattr(x, nombre, None)
                    if valor is not None:
                        recorrer(valor)
        for envio in (self.envios if envios is None else envios):
            recorrer(envio[2])
        return "\n".join(partes)


@contextmanager
def gemini_espia():
    """Activa GeminiEspia con una clave falsa, para que la app sí intente llamar al modelo."""
    import config
    from services import llm
    anterior_clave, anterior_cliente = config.GEMINI_API_KEY, llm._client
    espia = GeminiEspia()
    config.GEMINI_API_KEY = "clave-falsa-de-prueba"
    llm._client = espia
    llm.reset_exhausted()
    try:
        yield espia
    finally:
        config.GEMINI_API_KEY, llm._client = anterior_clave, anterior_cliente
        llm.reset_exhausted()