"""RNF-08 Privacidad (ISO/IEC 25010: seguridad, confidencialidad de los datos de la empresa).

Requisito: el costo del usuario no se guarda ni se envía al modelo o a LangSmith, y los PDF de la empresa
nunca se envían al modelo.

Se recorre el flujo real con dos espías activos:
  - Gemini: un cliente falso guarda todo lo que la app intenta enviar al modelo (texto y archivos) y responde
    con una falla, así la app sigue por su camino sin modelo (rnf_comun.GeminiEspia).
  - LangSmith: la traza se activa con un cliente falso que guarda cada ejecución que la app registraría.
Luego se busca un costo único (28.4371) y un texto marcado dentro del PDF en la sesión, en la base de
cuentas, en lo enviado al modelo y en las trazas. Los controles positivos prueban que los espías sí
estaban en el camino: el modelo y LangSmith reciben otras llamadas en el mismo recorrido.

Uso, desde la raíz del repositorio:  python metricas_y_pruebas/scripts/pruebas/12_privacidad/privacidad.py
Salidas: resultados/pruebas/12_privacidad/verificaciones.csv, resumen.csv y metadatos.json
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py

import io
import json
import re
import sys

from sqlalchemy import inspect, text

import rnf_comun as rc

config = rc.preparar()
from langsmith import Client  # noqa: E402
from langsmith.run_helpers import tracing_context  # noqa: E402

v = rc.Verificaciones("RNF-08", "El costo no se guarda ni sale al modelo o a LangSmith; los PDF no se envían al modelo")
COSTO = "28.4371"
MARCADOR = "MARCADOR-PRIVADO-7731"


class LangSmithEspia(Client):
    """Cliente de LangSmith que guarda las ejecuciones en memoria en lugar de enviarlas."""

    def __init__(self):
        super().__init__(api_key="clave-falsa", api_url="http://127.0.0.1:9", auto_batch_tracing=False)
        self.ejecuciones = []

    def create_run(self, *args, **kwargs):
        self.ejecuciones.append(kwargs)

    def update_run(self, *args, **kwargs):
        self.ejecuciones.append(kwargs)

    def texto(self):
        return json.dumps(self.ejecuciones, default=str, ensure_ascii=False)


def pdf_con_texto(contenido):
    """PDF mínimo válido con una línea de texto (sin librerías extra)."""
    stream = f"BT /F1 12 Tf 72 720 Td ({contenido}) Tj ET".encode()
    objetos = [b"<< /Type /Catalog /Pages 2 0 R >>", b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
               b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
               b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    salida, posiciones = io.BytesIO(), []
    salida.write(b"%PDF-1.4\n")
    for i, obj in enumerate(objetos, 1):
        posiciones.append(salida.tell())
        salida.write(b"%d 0 obj\n" % i + obj + b"\nendobj\n")
    inicio = salida.tell()
    salida.write(b"xref\n0 %d\n0000000000 65535 f \n" % (len(objetos) + 1))
    for p in posiciones:
        salida.write(b"%010d 00000 n \n" % p)
    salida.write(b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objetos) + 1, inicio))
    return salida.getvalue()


def volcado_de_la_base(fabrica):
    """Todo el contenido de la base de cuentas como texto."""
    partes = []
    with fabrica() as s:
        for tabla in inspect(s.get_bind()).get_table_names():
            for fila in s.execute(text(f"SELECT * FROM {tabla}")).all():
                partes.append(" ".join(str(x) for x in fila))
    return "\n".join(partes)


def aparece_costo(texto_):
    return COSTO in texto_ or "28.44" in texto_


with rc.app_aislada() as (nuevo_cliente, cuentas, convocatorias):
    c = nuevo_cliente()
    rc.registrar(c, "privacidad@prueba.test", "Empresa Privada SAC")
    c.post("/perfil", data={"company_name": "Empresa Privada SAC", "rubros": "Combustibles", "categories": ["bienes"]})
    langsmith = LangSmithEspia()
    with rc.gemini_espia() as gemini, tracing_context(enabled=True, client=langsmith, project_name="prueba-rnf-08"):
        # ------------------------------------------------------------ 1. El costo
        r = c.get("/candidatos/directo", query_string={"description": "cemento portland tipo I en bolsa de 42.5 kg"})
        codigo = re.search(r'name="code"\s+value="(\d+)"', rc.texto(r)).group(1)
        c.post("/confirmar", data={"code": codigo})
        c.get("/mercado")
        c.get("/costo")
        r = c.post("/veredicto", data={"cost": COSTO, "rnp": "si"})
        v.check("Costo", "Veredicto con el costo ingresado (control)", "HTTP 200 con el veredicto",
                f"HTTP {r.status_code}; {'con' if 'id=\"verdict-title\"' in rc.texto(r) else 'sin'} veredicto",
                r.status_code == 200 and 'id="verdict-title"' in rc.texto(r))
        v.check("Control", "La página del veredicto muestra el costo ingresado", "El costo aparece en la respuesta al usuario",
                "aparece" if aparece_costo(rc.texto(r)) else "no aparece", aparece_costo(rc.texto(r)))
        with c.session_transaction() as sess:
            sesion = json.dumps(dict(sess), default=str)
        v.check("Costo", "Cookie de sesión después del veredicto", "No contiene el costo",
                "lo contiene" if aparece_costo(sesion) else "no lo contiene", not aparece_costo(sesion))
        base = volcado_de_la_base(cuentas)
        v.check("Costo", "Base de cuentas completa (todas las tablas)", "No contiene el costo",
                "lo contiene" if aparece_costo(base) else "no lo contiene", not aparece_costo(base))
        r = c.post("/asistente/mensaje", data={"query": "¿A qué convocatorias de bienes puedo postular? Vendo combustibles"})
        enviado = gemini.texto_enviado()
        v.check("Costo", "Lo enviado al modelo en el recorrido (veredicto y asistente)", "No contiene el costo",
                f"{len(gemini.envios)} llamada(s) al modelo; {'contiene' if aparece_costo(enviado) else 'no contiene'} el costo",
                not aparece_costo(enviado))
        trazas = langsmith.texto()
        v.check("Costo", "Lo registrado en LangSmith en el recorrido", "No contiene el costo",
                f"{len(langsmith.ejecuciones)} registros; {'contiene' if aparece_costo(trazas) else 'no contiene'} el costo",
                not aparece_costo(trazas))
        v.check("Control", "LangSmith estaba activo (registra el análisis de mercado)", "Al menos 1 registro con el código del bien",
                f"{len(langsmith.ejecuciones)} registros; código {codigo} {'presente' if codigo in trazas else 'ausente'}",
                len(langsmith.ejecuciones) > 0 and codigo in trazas)
        v.check("Control", "El modelo estaba en el camino (el asistente intentó llamarlo)", "Al menos 1 intento",
                f"{len(gemini.envios)} intento(s)", len(gemini.envios) > 0)

        # ------------------------------------------------------------ 2. Los PDF de la empresa
        antes = len(gemini.envios)
        contenido = pdf_con_texto(MARCADOR)
        r = c.post("/documentos", data={"document_type": "rnp", "expires_on": "2027-12-31",
                                        "file": (io.BytesIO(contenido), "constancia_rnp.pdf")})
        with cuentas() as s:
            subidos = s.execute(text("SELECT COUNT(*) FROM documentos_empresa")).scalar()
        v.check("PDF", "La empresa sube un PDF con un texto marcado (control)", "Documento guardado",
                f"HTTP {r.status_code}; {subidos} documento(s)", subidos == 1)
        for consulta in ["Mis documentos", "¿Qué documentos me faltan para postular?",
                         "¿Puedo postular a la convocatoria 900002? Vendo combustibles"]:
            c.post("/asistente/mensaje", data={"query": consulta})
        c.get("/convocatorias/900002")
        c.get("/convocatorias", query_string={"para_mi": "1"})
        nuevos = gemini.envios[antes:]
        enviado = gemini.texto_enviado()
        con_archivo = [e for e in gemini.envios if "%PDF-" in gemini.texto_enviado([e])]
        v.check("PDF", "Lo enviado al modelo después de subir el PDF", "Ningún archivo PDF ni su texto",
                f"{len(nuevos)} llamada(s) al modelo; texto del PDF {'presente' if MARCADOR in enviado else 'ausente'}; "
                f"{len(con_archivo)} envío(s) con un PDF", MARCADOR not in enviado and not con_archivo)
        trazas = langsmith.texto()
        v.check("PDF", "Lo registrado en LangSmith después de subir el PDF", "Ni el PDF ni su texto",
                "presente" if MARCADOR in trazas or "%PDF-" in trazas else "ausente",
                MARCADOR not in trazas and "%PDF-" not in trazas)

sys.exit(v.guardar(extra={"costo_buscado": COSTO, "texto_marcado_en_el_pdf": MARCADOR}))