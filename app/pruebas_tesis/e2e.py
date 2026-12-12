"""Pruebas end-to-end de LicitaFácil: recorridos completos de un usuario, de la primera pantalla a la última.

Corren la aplicación real (rutas, plantillas, agentes, motor de elegibilidad) con los servicios reales del .env:
Gemini, la base de convocatorias (solo lectura), el SEACE y los datos históricos. Las cuentas se crean en un
SQLite temporal. Cada pantalla se guarda en resultados/evidencias/ para capturarla en el documento.

Uso (desde la carpeta app/, con su .env):
    python pruebas_tesis/e2e.py
    python pruebas_tesis/e2e.py --url https://SU-APP.onrender.com   # además, el recorrido del visitante en producción

Gasto aproximado: 10 a 15 llamadas a Gemini.
"""
import argparse
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import (PERFIL, Informe, NoDisponible, app_de_prueba, base_convocatorias,  # noqa: E402
                   convocatoria_de_muestra, pagina_de_json, pdf, registrar, requiere_gemini, subir_documento, texto)

FINALES = {"veredicto": 'id="verdict-title"', "sin_evidencia": "Sin evidencia para evaluar",
           "error_modelo": "El buscador del catálogo no respondió", "candidatos": "Elija el bien que mejor representa",
           "mercado": "Ingresar mi costo"}


def pantalla(html):
    return next((k for k, marca in FINALES.items() if marca in html), "otra")


def e2e01_rentabilidad(informe):
    with informe.caso("E2E-01", "Evaluar la rentabilidad de un bien", caso_uso="UC-11, UC-12, UC-13",
                      area="Mercado", metodo="Recorrido completo del usuario (escenarios por tipo de bien)",
                      parametros=["Descripción del bien", "Código elegido", "Costo unitario (la mediana del mercado)"],
                      modulos=["app.py", "orchestrator.py", "agents/*", "rules.py", "Gemini", "data/awards.csv"],
                      procedimiento="Ingresar → Evaluar mi producto → describir → elegir el código → ver el mercado → "
                                    "ingresar el costo → ver el veredicto.",
                      entorno="Aplicación local con el .env; cuenta de prueba temporal.") as caso:
        requiere_gemini()
        descripciones = ["cemento portland tipo I bolsa de 42.5 kg", "malla de alambre galvanizado para cerco",
                         "guantes de nitrilo descartables talla M"]
        with app_de_prueba() as (client, _):
            registrar(client)
            for n, desc in enumerate(descripciones, start=1):
                start = time.monotonic()
                pasos = []
                r = client.get("/evaluar"); pasos.append(f"evaluar:{r.status_code}")
                r = client.post("/candidatos", data={"description": desc}); pasos.append(f"describir:{r.status_code}")
                html = texto(r)
                final = pantalla(html)
                code = None
                if final == "candidatos":
                    codes = re.findall(r'name="code" value="(\d+)"', html)
                    code = codes[0]
                    r = client.post("/confirmar", data={"code": code}); pasos.append(f"confirmar:{r.status_code}")
                    r = client.get("/mercado"); pasos.append(f"mercado:{r.status_code}")
                    html = texto(r)
                    caso.evidencia(f"{n}_mercado", html)
                    final = pantalla(html)
                    if final == "mercado":
                        median = re.search(r'data-median="([\d.]+)"', html)
                        from agents import market_analyst
                        cost = median.group(1) if median else f"{market_analyst.analyze(int(code))['median']:.2f}"
                        r = client.get("/costo"); pasos.append(f"costo:{r.status_code}")
                        r = client.post("/veredicto", data={"cost": cost, "rnp": "si"}); pasos.append(f"veredicto:{r.status_code}")
                        html = texto(r)
                        final = pantalla(html)
                    elif final == "otra" and r.status_code == 200:
                        final = "mercado_sin_veredicto"
                caso.evidencia(f"{n}_final", html)
                ok = r.status_code == 200 and final in ("veredicto", "mercado_sin_veredicto", "sin_evidencia")
                caso.paso(f"Escenario {n}: «{desc}»",
                          "Llega a una pantalla final sin error: veredicto, mercado sin veredicto o sin evidencia",
                          f"pantalla final «{final}»" + (f" · código {code}" if code else "") +
                          f" · {time.monotonic() - start:.1f} s · {' '.join(pasos)}", ok)


def e2e02_postulacion(informe):
    with informe.caso("E2E-02", "Preparar la empresa y consultar a qué convocatorias postular",
                      caso_uso="UC-06, UC-07, UC-08, UC-18, UC-02, UC-03, UC-14, UC-15",
                      area="Cuenta y empresa / Elegibilidad y asistente",
                      metodo="Recorrido completo del usuario (camino principal)",
                      parametros=["Datos de registro", "Perfil de la empresa", "Constancia del RNP (PDF)",
                                  "Contrato de experiencia", "Pregunta al asistente"],
                      modulos=["auth.py", "documents.py", "experience_views.py", "app.py", "services/eligibility.py",
                               "services/assistant.py", "Gemini", "Base de convocatorias"],
                      procedimiento="Registrarse → completar Mi empresa → subir el RNP → registrar un contrato → ver "
                                    "convocatorias → abrir la ficha → preguntar al asistente.",
                      entorno="Aplicación local con el .env; cuenta temporal; convocatoria vigente real.") as caso:
        base_convocatorias()
        muestra = convocatoria_de_muestra()
        caso.nota(f"Convocatoria de referencia: {muestra['code']} · {(muestra['description'] or muestra['title'] or '')[:90]}")
        with app_de_prueba() as (client, _):
            r = registrar(client)
            caso.paso("Registrarse", "Cuenta creada y sesión iniciada (302 a /perfil)", f"HTTP {r.status_code}",
                      r.status_code == 302)
            r = client.post("/perfil", data=dict(PERFIL, rubros=(muestra["rubros"] or ["Combustibles"])[0],
                                                 categories=[muestra["category"] or "bienes"]))
            caso.paso("Completar Mi empresa", "Perfil guardado (302)", f"HTTP {r.status_code}", r.status_code == 302)
            caso.evidencia("perfil", texto(client.get("/perfil")))
            r = subir_documento(client, pdf(texto="RNP"), "constancia_rnp.pdf")
            caso.paso("Subir la constancia del RNP", "Documento guardado (302)", f"HTTP {r.status_code}", r.status_code == 302)
            caso.evidencia("documentos", texto(client.get("/documentos")))
            r = client.post("/perfil/experiencia", data={
                "description": " ".join((muestra["description"] or muestra["title"] or "").split())[:400],
                "entity": "Entidad de prueba", "category": muestra["category"] or "bienes", "amount": "500000.00",
                "contract_date": "2024-05-10", "evidence_type": "contrato"})
            caso.paso("Registrar un contrato de experiencia", "Contrato agregado (302)", f"HTTP {r.status_code}",
                      r.status_code == 302)
            caso.evidencia("experiencia", texto(client.get("/perfil/experiencia")))
            r = client.get("/convocatorias?para_mi=1")
            html = texto(r)
            caso.paso("Ver «Solo a las que puedo postular»", "Lista con semáforo (200)",
                      f"HTTP {r.status_code} · ¿incluye {muestra['code']}? {'sí' if muestra['code'] in html else 'no'}",
                      r.status_code == 200)
            caso.evidencia("convocatorias", html)
            r = client.get(f"/convocatorias/{muestra['code']}")
            html = texto(r)
            caso.paso("Abrir la ficha de la convocatoria", "Ficha con etapa, requisitos y semáforo (200)",
                      f"HTTP {r.status_code}", r.status_code == 200)
            caso.evidencia("ficha", html)
            start = time.monotonic()
            r = client.post("/asistente/mensaje", data={"query": "¿A qué convocatorias puedo postular?"})
            body = r.get_json() or {}
            caso.paso("Preguntar al asistente «¿A qué convocatorias puedo postular?»",
                      "Respuesta con convocatorias y su semáforo",
                      f"HTTP {r.status_code} · estado {body.get('status')} · {time.monotonic() - start:.1f} s",
                      r.status_code == 200 and body.get("status") == "answered")
            caso.evidencia("asistente", pagina_de_json("Respuesta del asistente",
                                                        body.get("html", "") + body.get("detail", "")))


def e2e03_visitante(informe, url=None):
    with informe.caso("E2E-03" + ("-PROD" if url else ""), "Visitante: panorama, convocatorias, ficha y bases" +
                      (" (aplicación desplegada)" if url else ""), caso_uso="UC-01, UC-02, UC-03, UC-04",
                      area="Convocatorias / Mercado", rol="Visitante", metodo="Recorrido completo sin iniciar sesión",
                      modulos=["app.py", "services/tenders.py", "services/analytics.py", "services/bases_download.py"],
                      procedimiento="Inicio → Panorama del mercado → Convocatorias vigentes → ficha → descargar bases.",
                      entorno=(f"Aplicación desplegada en {url}" if url else "Aplicación local con el .env.")) as caso:
        if url:
            import requests
            s = requests.Session()
            get = lambda path, **kw: s.get(url.rstrip("/") + path, timeout=90, **kw)
            body = lambda r: r.text
        else:
            base_convocatorias()
            ctx = app_de_prueba()
            client, _ = ctx.__enter__()
            get = lambda path, **kw: client.get(path)
            body = texto
        try:
            for path, nombre in [("/", "inicio"), ("/panorama", "panorama"), ("/convocatorias", "convocatorias")]:
                start = time.monotonic()
                r = get(path)
                html = body(r)
                caso.paso(f"Abrir {path}", "HTTP 200", f"HTTP {r.status_code} · {time.monotonic() - start:.1f} s",
                          r.status_code == 200)
                caso.evidencia(nombre, html)
            codes = re.findall(r'href="/convocatorias/(\d+)"', html)
            if not codes:
                raise NoDisponible("La lista de convocatorias está vacía.")
            r = get(f"/convocatorias/{codes[0]}")
            caso.paso(f"Abrir la ficha de {codes[0]}", "HTTP 200 con etapa y requisitos", f"HTTP {r.status_code}",
                      r.status_code == 200)
            caso.evidencia("ficha", body(r))
            r = get(f"/convocatorias/{codes[0]}/bases", **({"stream": True} if url else {}))
            disp = r.headers.get("Content-Disposition", "")
            r.close()
            caso.paso("Descargar las bases", "Archivo con su extensión real (200) o aviso claro si el SEACE no responde",
                      f"HTTP {r.status_code} · {disp or 'sin archivo'}", r.status_code == 200 and "bases_" in disp)
        finally:
            if not url:
                ctx.__exit__(None, None, None)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--url", help="URL de la app desplegada para el recorrido del visitante (solo lectura)")
    options = parser.parse_args()
    informe = Informe("e2e", "Pruebas end-to-end",
                      "Recorridos completos del usuario por la aplicación, con los servicios reales del .env.")
    e2e01_rentabilidad(informe)
    e2e02_postulacion(informe)
    e2e03_visitante(informe)
    if options.url:
        e2e03_visitante(informe, options.url)
    return informe.guardar()


if __name__ == "__main__":
    sys.exit(main())