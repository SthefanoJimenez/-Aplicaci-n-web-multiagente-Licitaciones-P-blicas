"""Pruebas de integración de LicitaFácil con los servicios reales de su .env.

Comprueban que los módulos funcionan juntos y con los servicios externos: base de convocatorias (Neon, solo
lectura), Google Gemini (texto y vectores), API de Contrataciones Abiertas (OECE), SEACE y LangSmith. Las
cuentas y empresas de prueba se crean en un SQLite temporal que se borra al terminar.

Uso (desde la carpeta app/, con su .env):
    python pruebas_tesis/integracion.py
    python pruebas_tesis/integracion.py --sin-lectura-bases   # omite PI-10 (descarga y lee unas bases completas)

Gasto aproximado: 10 a 15 llamadas a Gemini.
"""
import argparse
import os
import sys
import time
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import (CEMENTO_TIPO_I, MALLA_ALAMBRE, PERFIL, Informe, NoDisponible, app_de_prueba,  # noqa: E402
                   base_convocatorias, convocatoria_de_muestra, pdf, registrar, requiere_gemini,
                   subir_documento, texto, usuario_actual)
import config  # noqa: E402


def pi01_base(informe):
    from sqlalchemy import func, select, text
    from services import db
    with informe.caso("PI-01", "Conexión a la base de convocatorias en solo lectura", caso_uso="UC-02, UC-16",
                      area="Convocatorias", metodo="Integración aplicación ↔ base de datos (PostgreSQL/Neon)",
                      modulos=["services/db.py", "services/tenders.py", "SQLAlchemy"],
                      entorno="DATABASE_URL del .env; escritura bloqueada por el script.") as caso:
        factory = base_convocatorias()
        start = time.monotonic()
        with factory() as session:
            vigentes = session.scalar(select(func.count()).select_from(db.Tender).where(db.Tender.state == "vigente"))
            por_estado = dict(session.execute(select(db.Tender.requirements_status, func.count())
                                              .where(db.Tender.state == "vigente")
                                              .group_by(db.Tender.requirements_status)).all())
        ms = (time.monotonic() - start) * 1000
        caso.paso("Contar convocatorias vigentes", "Responde con un número mayor que cero",
                  f"{vigentes} vigentes en {ms:.0f} ms", (vigentes or 0) > 0)
        caso.paso("Agrupar por estado de lectura de bases", "Devuelve los estados (extraido, pendiente, …)",
                  ", ".join(f"{k}: {v}" for k, v in sorted(por_estado.items(), key=lambda kv: -kv[1])), bool(por_estado))
        try:
            with factory() as session:
                session.execute(text("UPDATE convocatorias SET title = title WHERE 1 = 0"))
            bloqueado, detalle = False, "la escritura se ejecutó"
        except Exception as e:
            bloqueado, detalle = "Bloqueado por las pruebas" in str(e), f"{type(e).__name__}: bloqueada"
        caso.paso("Intentar escribir (UPDATE que no cambia nada)", "El script lo bloquea: la base queda intacta",
                  detalle, bloqueado)


def pi02_gemini_texto(informe):
    from services import llm
    with informe.caso("PI-02", "Google Gemini: generación de JSON", area="Servicios externos",
                      metodo="Integración aplicación ↔ API de Gemini", modulos=["services/llm.py (generate_json)"],
                      entorno=f"Modelo {config.MODEL}.") as caso:
        requiere_gemini()
        start = time.monotonic()
        answer = llm.generate_json('Responde solo con este JSON: {"ok": true, "palabra": "licitación"}')
        caso.paso("Pedir un JSON fijo", "Devuelve {ok: true}", f"{answer} en {time.monotonic() - start:.1f} s",
                  isinstance(answer, dict) and answer.get("ok") is True)


def pi03_vectores(informe):
    from services import llm
    with informe.caso("PI-03", "Google Gemini: vectores (embeddings)", area="Servicios externos",
                      metodo="Integración aplicación ↔ API de Gemini", modulos=["services/llm.py (embed_texts)"],
                      entorno=f"Modelo {config.EMBEDDING_MODEL}, dimensión esperada {config.EMBEDDING_DIM}.") as caso:
        requiere_gemini()
        v = llm.embed_texts(["garantía de fiel cumplimiento", "carta fianza de fiel cumplimiento",
                             "venta de pollos a la brasa"], "RETRIEVAL_DOCUMENT")
        dims = {len(x) for x in v}
        dot = lambda a, b: sum(x * y for x, y in zip(a, b))
        caso.paso("Vectores de 3 textos", f"Dimensión {config.EMBEDDING_DIM}", f"dimensión {dims}",
                  dims == {config.EMBEDDING_DIM})
        near, far = dot(v[0], v[1]), dot(v[0], v[2])
        caso.paso("«garantía» frente a «carta fianza» y a «pollos»", "Más parecido a «carta fianza»",
                  f"carta fianza {near:.3f} · pollos {far:.3f}", near > far)


def pi04_tramo1(informe):
    import orchestrator
    from services import data
    with informe.caso("PI-04", "Orquestador, tramo 1: identificar el bien", caso_uso="UC-12", area="Mercado",
                      metodo="Integración LangGraph ↔ agente clasificador ↔ Gemini ↔ catálogo CUBSO",
                      modulos=["orchestrator.py", "agents/classifier.py", "services/llm.py", "data/catalog.csv"],
                      entorno="Descripciones reales; Gemini real.") as caso:
        requiere_gemini()
        for desc in ["cemento portland tipo I bolsa de 42.5 kg", "fierro corrugado de media pulgada"]:
            r = orchestrator.identify_good(desc)
            codes = [c["code"] for c in r["candidates"]]
            caso.paso(f"«{desc}»", "Resultado «candidatos» con 1 a 3 códigos que existen en el catálogo",
                      f"{r['result']} · {codes}",
                      r["result"] == orchestrator.CANDIDATES and 1 <= len(codes) <= 3
                      and all(c in data.VALID_CODES for c in codes))


def pi05_tramo2(informe):
    import orchestrator
    with informe.caso("PI-05", "Orquestador, tramo 2: analizar el mercado", caso_uso="UC-13", area="Mercado",
                      metodo="Integración LangGraph ↔ agente analista ↔ datos históricos (CSV)",
                      modulos=["orchestrator.py", "agents/market_analyst.py", "rules.py", "data/awards.csv"],
                      entorno="Datos históricos de adjudicaciones del repositorio; sin Gemini.") as caso:
        r = orchestrator.analyze_market(CEMENTO_TIPO_I)
        caso.paso(f"Cemento portland tipo I ({CEMENTO_TIPO_I})", "Rango con veredicto posible (10 o más adjudicaciones)",
                  f"{r['result']} · {r['market']['n_awards']} adjudicaciones",
                  r["result"] == orchestrator.RANGE_WITH_EVIDENCE)
        r = orchestrator.analyze_market(MALLA_ALAMBRE)
        caso.paso(f"Malla de alambre galvanizada ({MALLA_ALAMBRE})", "Rango solo como referencia (5 a 9)",
                  f"{r['result']} · {r['market']['n_awards']} adjudicaciones",
                  r["result"] == orchestrator.RANGE_FOR_REFERENCE)
        caso.nota("El catálogo solo incluye bienes con 5 o más adjudicaciones; el camino «sin evidencia» del tramo 2 "
                  "se prueba en caja blanca (CB-03).")


def pi06_web_elegibilidad(informe):
    from services import accounts, company_documents, eligibility, experience
    with informe.caso("PI-06", "Web + cuentas + motor de elegibilidad + base de convocatorias", caso_uso="UC-07, UC-08, "
                      "UC-14, UC-18", area="Elegibilidad y asistente",
                      metodo="Integración Flask ↔ base de cuentas ↔ motor de elegibilidad ↔ base de convocatorias",
                      modulos=["auth.py", "documents.py", "experience_views.py", "app.py (ficha)",
                               "services/eligibility.py", "services/experience.py"],
                      entorno="Empresa de prueba en SQLite temporal; convocatoria vigente real (solo lectura).") as caso:
        base_convocatorias()
        muestra = convocatoria_de_muestra()
        caso.nota(f"Convocatoria usada: {muestra['code']} · {(muestra['description'] or muestra['title'] or '')[:100]} · "
                  f"requisitos: {muestra['requirements_status']}")
        with app_de_prueba() as (client, factory):
            r = registrar(client)
            caso.paso("Registrar la cuenta", "HTTP 302 a /perfil", f"HTTP {r.status_code}", r.status_code == 302)
            uid = usuario_actual(client, factory)
            r = client.post("/perfil", data=dict(PERFIL, rubros=(muestra["rubros"] or ["Combustibles"])[0],
                                                 categories=[muestra["category"] or "bienes"]))
            caso.paso("Guardar el perfil de la empresa", "HTTP 302 y perfil guardado",
                      f"HTTP {r.status_code} · RUC guardado: {accounts.get_profile(factory, uid).get('ruc')}",
                      r.status_code == 302)
            r = subir_documento(client, pdf(texto="RNP"), "rnp.pdf")
            docs = company_documents.list_documents(factory, uid)
            caso.paso("Subir la constancia del RNP", "HTTP 302 y un documento guardado",
                      f"HTTP {r.status_code} · documentos: {len(docs)}", r.status_code == 302 and len(docs) == 1)
            denominacion = " ".join((muestra["description"] or muestra["title"] or "").split())[:400]
            r = client.post("/perfil/experiencia", data={
                "description": denominacion, "entity": "Entidad de prueba", "category": muestra["category"] or "bienes",
                "amount": "500000.00", "contract_date": "2024-05-10", "evidence_type": "contrato"})
            records = experience.list_records(factory, uid)
            caso.paso("Registrar un contrato parecido a la convocatoria", "HTTP 302 y un contrato registrado",
                      f"HTTP {r.status_code} · contratos: {len(records)}", r.status_code == 302 and len(records) == 1)
            r = client.get(f"/convocatorias/{muestra['code']}")
            html = texto(r)
            label = next((v for v in eligibility.LABELS.values() if v in html), None)
            caso.paso("Abrir la ficha de la convocatoria con la sesión iniciada",
                      "HTTP 200 con el semáforo de la empresa", f"HTTP {r.status_code} · semáforo: {label or 'no se ve'}",
                      r.status_code == 200 and label is not None)
            caso.evidencia("ficha", html)
            result = eligibility.evaluate_many(factory, uid, [muestra["code"]])[muestra["code"]]
            exp = next((c for c in result["checks"] if "xperiencia" in c.get("label", "")), None)
            caso.paso("Evaluar la elegibilidad con el motor", "Un color y un control por requisito; la experiencia "
                      "registrada se usa en la comparación",
                      f"color {result['color']} · {len(result['checks'])} controles · experiencia: "
                      f"{(exp or {}).get('reason', 'sin control de experiencia')[:120]}",
                      result["color"] in eligibility.LABELS and len(result["checks"]) > 0)


def pi07_asistente(informe):
    import re
    from services import assistant, llm, tenders
    with informe.caso("PI-07", "Asistente de postulación completo", caso_uso="UC-15", area="Elegibilidad y asistente",
                      metodo="Integración LangGraph ↔ motor de elegibilidad ↔ base de convocatorias ↔ Gemini",
                      modulos=["services/assistant.py", "services/eligibility.py", "services/tenders.py", "Gemini"],
                      entorno="Empresa de prueba en SQLite temporal con el rubro de una convocatoria real.") as caso:
        requiere_gemini()
        base_convocatorias()
        muestra = convocatoria_de_muestra()
        with app_de_prueba() as (client, factory):
            registrar(client)
            uid = usuario_actual(client, factory)
            client.post("/perfil", data=dict(PERFIL, rubros=(muestra["rubros"] or ["Combustibles"])[0],
                                             categories=[muestra["category"] or "bienes"]))
            calls, accepted = [], []
            def model(prompt):
                try:
                    out = llm.generate_json(prompt)
                    calls.append("ok")
                    return out
                except Exception as e:
                    calls.append(type(e).__name__)
                    raise
            original = assistant._valid_payload
            def recording(payload, codes, facts):
                r = original(payload, codes, facts)
                accepted.append(r is not None)
                return r
            assistant._valid_payload = recording
            try:
                start = time.monotonic()
                result = assistant.ask_assistant("¿A qué convocatorias puedo postular?", user_id=uid, factory=factory,
                                                 email="prueba@example.test", call_model=model)
                took = time.monotonic() - start
            finally:
                assistant._valid_payload = original
            text = result["response"]
            shown = sorted(set(re.findall(r"Proceso (\d+)", text)))
            caso.paso("Preguntar «¿A qué convocatorias puedo postular?»", "Responde con convocatorias y su semáforo",
                      f"estado {result['status']} · {len(shown)} convocatorias · {took:.1f} s",
                      result["status"] == "answered" and bool(shown))
            existentes = [c for c in shown if tenders.tender_by_code(c) is not None]
            caso.paso("Comprobar en la base cada convocatoria citada", "Todas existen (ninguna inventada)",
                      f"{len(existentes)} de {len(shown)} existen", len(existentes) == len(shown))
            caso.paso("Redacción con Gemini", "Gemini responde y su redacción se acepta, o se usa el texto determinista",
                      f"llamadas: {calls or 'ninguna'} · redacción aceptada: "
                      f"{'sí' if any(accepted) else 'no, se usó el texto determinista' if accepted else 'no se pidió'}",
                      all(c == "ok" for c in calls))


def pi08_ocds(informe):
    from services import ocds_source
    with informe.caso("PI-08", "API de Contrataciones Abiertas (OECE)", caso_uso="UC-16", area="Actualización de convocatorias",
                      metodo="Integración ingesta ↔ API OCDS", modulos=["services/ocds_source.py (diagnose)"],
                      entorno=f"Cliente identificado como «{config.OCDS_USER_AGENT[:40]}»; solo encabezados.") as caso:
        results = ocds_source.diagnose()
        for label, status, detail in results:
            esperado = "HTTP 200" if label.startswith("listado") else "HTTP 200 (o 404 si el mes aún no se publica)"
            ok = status == 200 or (not label.startswith("listado") and status == 404)
            caso.paso(f"Consultar {label}", esperado, f"{status} · {detail}", ok)


def pi09_seace(informe):
    from services import bases_download, tenders
    with informe.caso("PI-09", "Descarga de bases desde el SEACE", caso_uso="UC-04", area="Convocatorias",
                      metodo="Integración aplicación ↔ SEACE", modulos=["services/bases_download.py", "app.py (/bases)"],
                      entorno="Bases de una convocatoria vigente real; se leen solo los primeros bytes.") as caso:
        base_convocatorias()
        muestra = convocatoria_de_muestra()
        tender = tenders.tender_by_code(muestra["code"])
        url = tenders.seace_url(tender)
        if not url:
            raise NoDisponible(f"La convocatoria {muestra['code']} no tiene enlace de bases.")
        start = time.monotonic()
        try:
            f = bases_download.open_bases(url)
            first = next(f.chunks)
            f.chunks.close()
            caso.paso(f"Descargar las bases de {muestra['code']}", "Un archivo reconocible (PDF, Word o comprimido)",
                      f"formato {f.kind} · {len(first)} bytes iniciales en {time.monotonic() - start:.1f} s", True)
        except bases_download.BasesUnavailable as e:
            caso.paso(f"Descargar las bases de {muestra['code']}", "Un archivo reconocible", f"no disponible: {e.reason}",
                      False)
        with app_de_prueba() as (client, _):
            r = client.get(f"/convocatorias/{muestra['code']}/bases")
            disp = r.headers.get("Content-Disposition", "")
            r.close()
            caso.paso("Descargar por la aplicación (/convocatorias/<código>/bases)",
                      "HTTP 200 con el nombre y la extensión real del archivo", f"HTTP {r.status_code} · {disp}",
                      r.status_code == 200 and "bases_" in disp)


def pi10_lectura(informe, correr):
    from services import rag, tenders
    with informe.caso("PI-10", "Lectura de bases: descarga, texto, sección, vectores y análisis", caso_uso="UC-17",
                      area="Actualización de convocatorias",
                      metodo="Integración lector de bases ↔ OCR ↔ Gemini (vectores y análisis), sin guardar",
                      modulos=["services/rag.py (prepare_bases)", "services/bases_reader.py", "services/bases_facts.py"],
                      entorno="Bases reales de una convocatoria vigente; nada se guarda en la base.") as caso:
        if not correr:
            raise NoDisponible("Omitido con --sin-lectura-bases.")
        requiere_gemini()
        base_convocatorias()
        muestra = convocatoria_de_muestra()
        url = tenders.seace_url(tenders.tender_by_code(muestra["code"]))
        if not url:
            raise NoDisponible(f"La convocatoria {muestra['code']} no tiene enlace de bases.")
        start = time.monotonic()
        result, pieces, vectors, facts = rag.prepare_bases(url, analyze=None, category=muestra["category"])
        caso.nota(f"Convocatoria {muestra['code']} · {time.monotonic() - start:.1f} s en total")
        caso.paso("Leer las bases y ubicar la sección de requisitos", "Estado «extraido» con la sección y su página",
                  f"estado {result.status} · {len(result.section.text) if result.section else 0} caracteres · "
                  f"documento {result.section.document if result.section else '-'} · fuente "
                  f"{result.section.source if result.section else '-'}", result.status == "extraido")
        if result.status == "extraido":
            caso.paso("Dividir en fragmentos y generar vectores", "Un vector por fragmento",
                      f"{len(pieces)} fragmentos · {len(vectors)} vectores", len(pieces) == len(vectors) > 0)
            if facts is None:
                caso.nota("El análisis de requisitos con Gemini está desactivado (ANALISIS_BASES) o no respondió.")
            else:
                reqs = facts.get("requisitos", [])
                con_cifra = [r for r in reqs if r.get("monto_minimo")]
                caso.paso("Analizar los requisitos con Gemini y verificar las cifras",
                          "Requisitos en JSON; solo se conservan cifras escritas en las bases",
                          f"{len(reqs)} requisitos · {len(con_cifra)} con monto mínimo verificado", bool(reqs))


def pi11_langsmith(informe):
    with informe.caso("PI-11", "Trazas en LangSmith", area="Servicios externos",
                      metodo="Integración aplicación ↔ LangSmith", modulos=["langsmith (decoradores @traceable)"],
                      entorno="Proyecto de LangSmith del .env.") as caso:
        if os.environ.get("LANGSMITH_TRACING", "").lower() != "true" or not os.environ.get("LANGSMITH_API_KEY"):
            raise NoDisponible("LangSmith no está activo en el .env (LANGSMITH_TRACING y LANGSMITH_API_KEY).")
        from datetime import datetime, timedelta, timezone
        from langsmith import Client
        project = os.environ.get("LANGSMITH_PROJECT", "default")
        since = datetime.now(timezone.utc) - timedelta(minutes=30)
        time.sleep(5)                       # las trazas se envían en segundo plano
        runs = list(Client().list_runs(project_name=project, start_time=since, limit=20))
        names = sorted({r.name for r in runs})
        caso.paso(f"Buscar trazas de los últimos 30 minutos en el proyecto «{project}»",
                  "Aparecen las trazas del clasificador y del analista de esta ejecución",
                  f"{len(runs)} trazas: {', '.join(names)[:150] or 'ninguna'}", bool(runs))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sin-lectura-bases", action="store_true", help="omite PI-10")
    options = parser.parse_args()
    informe = Informe("integracion", "Pruebas de integración",
                      "Los módulos se ejecutan juntos y con los servicios reales del .env (Neon en solo lectura).")
    for prueba in (pi01_base, pi02_gemini_texto, pi03_vectores, pi04_tramo1, pi05_tramo2, pi06_web_elegibilidad,
                   pi07_asistente, pi08_ocds, pi09_seace):
        prueba(informe)
    pi10_lectura(informe, not options.sin_lectura_bases)
    pi11_langsmith(informe)
    return informe.guardar()


if __name__ == "__main__":
    sys.exit(main())