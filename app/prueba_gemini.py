"""Prueba de humo con Gemini real: recorre todo lo que en la app usa el modelo (04/12/2026).

Uso (desde la carpeta app/, con el mismo .env que usa la app):

    python prueba_gemini.py                 # todas las pruebas
    python prueba_gemini.py --sin-asistente # sin el recorrido del asistente (menos llamadas)

Qué prueba, en este orden:
 1. Conexión y modelo (GEMINI_MODEL): una respuesta JSON corta.
 2. Vectores (GEMINI_EMBEDDING_MODEL): dimensión y que «garantía» se parezca más a «carta fianza» que a «pollos».
 3. Lectura de PDF con Gemini (OCR de bases escaneadas).
 4. Clasificador de «Evaluar mi producto»: descripción libre → códigos del catálogo.
 5. Análisis de requisitos de las bases (lo que hace la ingesta con cada convocatoria).
 6. RAG: fragmentos guardados, cuántos tienen vector y una búsqueda real (necesita DATABASE_URL).
 7. Asistente completo con convocatorias reales (necesita DATABASE_URL): por rubro, por experiencia y sin RNP.

No modifica datos: la cuenta de prueba se crea en una base SQLite temporal que se borra al terminar, y las
convocatorias solo se leen. Gasta pocas llamadas a Gemini (unas 10 a 20). No imprime la clave.
"""
import argparse
import sys
import tempfile
import time
import traceback
from decimal import Decimal
from pathlib import Path

import config

OK, FAIL, SKIP = "✔", "✘", "–"
results = []


def report(name, status, detail="", seconds=None):
    took = f" ({seconds:.1f} s)" if seconds is not None else ""
    print(f"{status} {name}{took}")
    for line in str(detail).splitlines():
        print(f"    {line}")
    results.append((name, status))


def run(name, test):
    """Ejecuta una prueba: devuelve (estado, detalle). Una excepción cuenta como falla y se muestra."""
    start = time.monotonic()
    try:
        status, detail = test()
    except Exception as error:      # se informa y se sigue con la siguiente
        status, detail = FAIL, f"{type(error).__name__}: {error}"
        if getattr(error, "detail", None):  # mensaje de Google: modelo inexistente, clave inválida, cuota…
            detail += f"\nDetalle de Google: {str(error.detail)[:400]}"
        if getattr(error, "code", None) == 404:
            detail += "\nPista: el nombre del modelo no existe o su clave no tiene acceso; revise GEMINI_MODEL en el .env."
        elif getattr(error, "code", None) in (400, 401, 403):
            detail += "\nPista: revise que GEMINI_API_KEY sea válida y tenga habilitada la API de Gemini."
        elif getattr(error, "code", None) == 429:
            detail += "\nPista: sin cuota por ahora (plan gratuito). Espere y vuelva a intentar."
        else:
            detail += "\n" + traceback.format_exc(limit=3)
    report(name, status, detail, time.monotonic() - start)


# ---------------------------------------------------------------------------
# 1 a 5: el modelo por sí solo
# ---------------------------------------------------------------------------
def test_generate():
    from services import llm
    answer = llm.generate_json('Responde solo con este JSON, sin texto adicional: {"ok": true, "palabra": "licitación"}')
    ok = isinstance(answer, dict) and answer.get("ok") is True
    return (OK if ok else FAIL), f"Modelo: {config.MODEL} · respuesta: {answer}"


def test_embeddings():
    from services import llm
    texts = ["garantía de fiel cumplimiento", "carta fianza de fiel cumplimiento", "venta de pollos a la brasa"]
    vectors = llm.embed_texts(texts, "RETRIEVAL_DOCUMENT")
    dims = {len(v) for v in vectors}
    dot = lambda a, b: sum(x * y for x, y in zip(a, b))
    near, far = dot(vectors[0], vectors[1]), dot(vectors[0], vectors[2])
    ok = dims == {config.EMBEDDING_DIM} and near > far
    return (OK if ok else FAIL), (f"Modelo: {config.EMBEDDING_MODEL} · dimensión {dims} (esperada {config.EMBEDDING_DIM})\n"
                                  f"Parecido garantía↔carta fianza: {near:.3f} · garantía↔pollos: {far:.3f}")


def tiny_pdf(lines):
    """PDF de una página con texto (sin dependencias), para probar la lectura con Gemini."""
    def esc(text):
        return text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    body = "BT /F1 14 Tf 72 760 Td 18 TL " + " ".join(f"({esc(line)}) Tj T*" for line in lines) + " ET"
    objects = ["<< /Type /Catalog /Pages 2 0 R >>",
               "<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
               "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
               "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
               f"<< /Length {len(body)} >>\nstream\n{body}\nendstream"]
    out, offsets = bytearray(b"%PDF-1.4\n"), []
    for number, obj in enumerate(objects, start=1):
        offsets.append(len(out))
        out += f"{number} 0 obj\n{obj}\nendobj\n".encode("latin-1")
    xref = len(out)
    out += f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode()
    out += "".join(f"{offset:010d} 00000 n \n" for offset in offsets).encode()
    out += f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF\n".encode()
    return bytes(out)


def test_ocr():
    from services import llm
    pdf = tiny_pdf(["REQUISITOS DE CALIFICACION", "Experiencia del postor: S/ 150,000.00",
                    "Codigo de prueba: LICITA-7391"])
    text, tokens = llm.transcribe_pdf(pdf, "Transcribe el texto de este PDF tal como aparece, sin comentarios.")
    ok = "7391" in (text or "") and "150" in (text or "")
    return (OK if ok else FAIL), f"Modelo: {config.GEMINI_OCR_MODEL} · tokens: {tokens}\nLeído: {(text or '').strip()[:200]}"


def test_classifier():
    from agents import classifier
    found = classifier.classify("fierro corrugado de media pulgada para construcción")
    names = [f"{c.get('code')} · {c.get('name')}" for c in found["candidates"]]
    ok = bool(found["candidates"])
    return (OK if ok else FAIL), (f"Reformulación: {found['rephrased_description']}\nCandidatos: {names or 'ninguno'}"
                                  + (f"\nCódigos inventados descartados: {found['discarded']}" if found["discarded"] else ""))


SAMPLE_BASES = """CAPÍTULO III REQUISITOS DE CALIFICACIÓN
B. CAPACIDAD TÉCNICA Y PROFESIONAL
B.1 Experiencia del postor en la especialidad
Requisito: El postor debe acreditar un monto facturado acumulado equivalente a S/ 150,000.00 (Ciento cincuenta
mil con 00/100 soles), por la venta de bienes iguales o similares al objeto de la convocatoria, durante los
ocho (8) años anteriores a la fecha de la presentación de ofertas.
En el caso de postores que declaren en el Anexo N° 1 tener la condición de micro y pequeña empresa, se
acredita una experiencia de S/ 30,000.00 (Treinta mil con 00/100 soles).
Se consideran bienes similares: barras de acero corrugado, alambre negro recocido.
A. CAPACIDAD LEGAL
A.1 Inscripción vigente en el Registro Nacional de Proveedores (RNP), registro de bienes.
Garantía de fiel cumplimiento: 10 % del monto del contrato original."""


def test_bases_analysis():
    from services import bases_facts
    facts = bases_facts.analyze(SAMPLE_BASES, category="bienes")
    reqs = facts.get("requisitos") or []
    experience = [r for r in reqs if r.get("tipo") == "experiencia"]
    amount = experience[0].get("monto_minimo") if experience else None
    mype = experience[0].get("monto_minimo_mype") if experience else None
    lines = [f"- {r.get('tipo')}: {r.get('descripcion')} (mínimo: {r.get('monto_minimo')}, MYPE: {r.get('monto_minimo_mype')})"
             for r in reqs]
    ok = amount == 150000.0
    return (OK if ok else FAIL), (f"Requisitos leídos: {len(reqs)} · experiencia mínima {amount} (esperada 150000.0), "
                                  f"MYPE {mype} (esperada 30000.0)\n" + "\n".join(lines[:8]))


# ---------------------------------------------------------------------------
# 6 y 7: con la base de convocatorias
# ---------------------------------------------------------------------------
def test_rag():
    from sqlalchemy import func, select
    from services import db, rag, tenders
    with tenders._session_factory()() as session:
        total = session.scalar(select(func.count()).select_from(db.RequirementChunk)) or 0
        with_vector = session.scalar(select(func.count()).select_from(db.RequirementChunk)
                                     .where(db.RequirementChunk.embedding.is_not(None))) or 0
        if not with_vector:
            return FAIL, (f"Fragmentos guardados: {total} · con vector: 0. Ejecute la ingesta "
                          "(python ingest_job.py) o complete vectores (python ingest_job.py --completar-vectores).")
        found = rag.search(session, "garantía de fiel cumplimiento carta fianza", k=3)
    lines = [f"[{r['similarity']:.3f}] {r['code']} · pág. {r['page']} · {r['text'][:120].replace(chr(10), ' ')}"
             for r in found]
    return (OK if found else FAIL), (f"Fragmentos guardados: {total} · con vector: {with_vector}"
                                     + (f" (faltan {total - with_vector})" if total > with_vector else "")
                                     + "\nBúsqueda «garantía de fiel cumplimiento»:\n" + "\n".join(lines))


def assistant_checks(skip):
    """Recorrido real del asistente con una cuenta temporal. Varias pruebas en una."""
    from collections import Counter
    import re
    from services import accounts, assistant, db, eligibility, experience, llm, tenders

    open_rows = [t for t in tenders.open_tenders() if t.code]
    if not open_rows:
        report("7. Asistente", SKIP, "No hay convocatorias vigentes en la base; ejecute la ingesta primero.")
        return
    rubro = Counter(r for t in open_rows for r in (t.rubros or [])).most_common(1)
    rubro = rubro[0][0] if rubro else None
    # Para 7b: una convocatoria cuyo texto diga qué se compra (al menos dos palabras significativas)
    sample = next((t for t in open_rows if len(experience.ordered_stems(t.description or t.title or "")) >= 2), None)

    folder = tempfile.mkdtemp(prefix="prueba_gemini_")
    engine = db.make_engine(f"sqlite:///{Path(folder) / 'cuentas.sqlite3'}")
    accounts.initialize_schema(engine)
    factory = db.make_session_factory(engine)
    uid = accounts.create_user(factory, "prueba-gemini@example.test", "Clave de prueba larga 2026", "Empresa de prueba")
    accounts.save_profile(factory, uid, {
        "company_name": "Empresa de prueba", "ruc": "20123456789", "business_activity": "Venta y servicios al Estado",
        "rubros": rubro or "", "monthly_sales": Decimal("100000"), "experience_years": 6,
        "similar_contracts_amount": Decimal("300000"), "specialized_staff": "Ingeniero de telecomunicaciones"})

    calls, accepted = [], []
    def recording_model(prompt):
        start = time.monotonic()
        try:
            answer = llm.generate_json(prompt)
            gemini_time.append(time.monotonic() - start)
            calls.append("ok")
            return answer
        except Exception as error:
            calls.append(f"{type(error).__name__}: {error}")
            raise
    original_valid = assistant._valid_payload
    def recording_valid(payload, codes, facts):
        result = original_valid(payload, codes, facts)
        accepted.append(result is not None)
        return result
    assistant._valid_payload = recording_valid

    # Desglose de tiempos: cada etapa del asistente, consultas a la base de convocatorias y Gemini
    from sqlalchemy import event
    stages, sql = {}, {"n": 0, "s": 0.0}
    gemini_time = []
    node_names = {"load_profile_node": "perfil", "resolve_rubros_node": "rubros", "search_tenders_node": "búsqueda",
                  "evaluate_node": "evaluación", "answer_node": "respuesta"}
    originals = {name: getattr(assistant, name) for name in node_names}
    def timed(name, fn):
        def wrapper(state):
            start = time.monotonic()
            try:
                return fn(state)
            finally:
                stages[node_names[name]] = stages.get(node_names[name], 0.0) + time.monotonic() - start
        return wrapper
    for name, fn in originals.items():
        setattr(assistant, name, timed(name, fn))
    original_graph = assistant.ASSISTANT_GRAPH
    assistant.ASSISTANT_GRAPH = assistant.build_assistant_graph()
    tenders_engine = tenders._session_factory().kw["bind"]
    def before(conn, cursor, statement, params, context, executemany):
        conn.info["prueba_inicio"] = time.monotonic()
    def after(conn, cursor, statement, params, context, executemany):
        sql["n"] += 1
        sql["s"] += time.monotonic() - conn.info.pop("prueba_inicio", time.monotonic())
    event.listen(tenders_engine, "before_cursor_execute", before)
    event.listen(tenders_engine, "after_cursor_execute", after)

    def ask(query):
        calls.clear(); accepted.clear(); stages.clear(); gemini_time.clear(); sql.update(n=0, s=0.0)
        start = time.monotonic()
        result = assistant.ask_assistant(query, user_id=uid, factory=factory, email="prueba-gemini@example.test",
                                         call_model=recording_model)
        return result, time.monotonic() - start

    def summary(result):
        text = result["response"]
        n = text.count("#### ")
        times = " · ".join(f"{name} {seconds:.1f} s" for name, seconds in stages.items())
        return (f"Estado: {result['status']} · convocatorias mostradas: {n} · llamadas a Gemini: {len(calls)} "
                f"(fallidas: {sum(1 for c in calls if c != 'ok')}) · redacción de Gemini aceptada: "
                f"{'sí' if any(accepted) else 'no (se usó el texto determinista)' if accepted else 'no se pidió'}\n"
                f"Tiempos: {times}\n"
                f"  de ellos, Gemini {sum(gemini_time):.1f} s · base de convocatorias {sql['n']} consultas en {sql['s']:.1f} s")

    try:
        # a) Por rubro, sin RNP subido: debe advertir y mostrar convocatorias igual
        result, took = ask("¿A qué convocatorias puedo postular?")
        text = result["response"]
        problems = []
        if result["status"] != "answered":
            problems.append(f"se esperaba status «answered»")
        if "#### " not in text:
            problems.append("no mostró convocatorias")
        if "Advertencia:" not in text:
            problems.append("no advirtió que falta el RNP")
        if calls and not any(accepted):
            problems.append("Gemini respondió pero su redacción fue rechazada (inventó datos o JSON inválido)")
        failed_calls = [c for c in calls if c != "ok"]
        report("7a. Asistente por rubro, sin RNP subido", FAIL if problems or failed_calls else OK,
               f"Rubro usado: {rubro}\n{summary(result)}"
               + (f"\nProblemas: {'; '.join(problems)}" if problems else "")
               + (f"\nErrores de Gemini: {failed_calls[0]}" if failed_calls else "")
               + "\nInicio de la respuesta:\n" + text[:600], took)

        # b) Por experiencia: un contrato con la denominación de una convocatoria vigente
        if sample is None:
            report("7b. Asistente por experiencia", SKIP, "Ninguna convocatoria vigente tiene un título descriptivo.")
        else:
            experience.add_record(factory, uid, {"description": " ".join((sample.description or sample.title).split())[:400],
                                                 "entity": "", "category": sample.category or "bienes",
                                                 "amount": Decimal("300000"), "contract_date": None,
                                                 "evidence_type": "contrato"})
            result, took = ask("¿A qué convocatorias puedo postular?")
            found = str(sample.code) in result["response"]
            report("7b. Asistente por experiencia", OK if found and result["status"] == "answered" else FAIL,
                   f"Contrato registrado: «{(sample.description or sample.title)[:90]}…» (convocatoria {sample.code})\n"
                   f"{summary(result)}\n¿Propuso esa convocatoria? {'sí' if found else 'no'}", took)

        # c) «No tengo RNP»: advertencia; ninguna convocatoria debe quedar en rojo por el RNP
        result, took = ask("No tengo RNP, ¿a qué convocatorias puedo postular?")
        text = result["response"]
        measured = summary(result)          # antes de las consultas propias de esta comprobación
        shown = re.findall(r"Proceso (\d+)", text)
        rnp_fails = [code for code, r in eligibility.evaluate_many(factory, uid, shown).items()
                     if any(c["status"] == "fail" and "RNP" in c["reason"] for c in r["checks"])]
        ok = "#### " in text and "Advertencia:" in text and not rnp_fails
        report("7c. Asistente con «no tengo RNP»", OK if ok else FAIL,
               measured + f"\nRojos: {text.count('🔴')} · amarillos: {text.count('🟡')} · verdes: {text.count('🟢')}"
               + (f"\nEn rojo por el RNP (no debería): {rnp_fails}" if rnp_fails else
                  "\nNinguna en rojo por el RNP (los rojos, si hay, son por otros motivos)."), took)

        # d) Mensajes cortos que Gemini reescribe (saludo y documentos)
        for label, query in (("7d. Saludo", "Hola"), ("7e. Resumen de documentos", "¿Qué documentos me faltan?")):
            result, took = ask(query)
            failed_calls = [c for c in calls if c != "ok"]
            report(label, FAIL if failed_calls or not result["response"].strip() else OK,
                   f"Estado: {result['status']} · llamadas a Gemini: {len(calls)}"
                   + (f" · error: {failed_calls[0]}" if failed_calls else "")
                   + "\n" + result["response"][:300], took)
    finally:
        assistant._valid_payload = original_valid
        for name, fn in originals.items():
            setattr(assistant, name, fn)
        assistant.ASSISTANT_GRAPH = original_graph
        event.remove(tenders_engine, "before_cursor_execute", before)
        event.remove(tenders_engine, "after_cursor_execute", after)
        engine.dispose()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sin-asistente", action="store_true", help="no ejecutar el recorrido del asistente")
    options = parser.parse_args()

    print("Prueba de humo con Gemini real\n")
    if not config.GEMINI_API_KEY:
        print(f"{FAIL} Falta GEMINI_API_KEY en el entorno o en el .env. No se puede probar.")
        return 2
    print(f"Modelos: texto {config.MODEL} · respaldo {config.FALLBACK_MODEL or '(ninguno)'} · "
          f"vectores {config.EMBEDDING_MODEL} · lectura de PDF {config.GEMINI_OCR_MODEL}")
    print(f"Base de convocatorias: {'configurada' if config.DATABASE_URL else 'NO configurada (se omiten 6 y 7)'}\n")

    run("1. Conexión y modelo de texto", test_generate)
    run("2. Vectores (embeddings)", test_embeddings)
    run("3. Lectura de PDF (OCR)", test_ocr)
    run("4. Clasificador de productos", test_classifier)
    run("5. Análisis de requisitos de bases", test_bases_analysis)
    if config.DATABASE_URL:
        run("6. RAG: fragmentos y búsqueda", test_rag)
        if options.sin_asistente:
            report("7. Asistente", SKIP, "Omitido con --sin-asistente.")
        else:
            try:
                assistant_checks(options.sin_asistente)
            except Exception as error:
                report("7. Asistente", FAIL, f"{type(error).__name__}: {error}\n" + traceback.format_exc(limit=4))
    else:
        report("6. RAG", SKIP, "Sin DATABASE_URL.")
        report("7. Asistente", SKIP, "Sin DATABASE_URL.")

    failed = [name for name, status in results if status == FAIL]
    print(f"\nResultado: {sum(1 for _, s in results if s == OK)} bien, {len(failed)} con problemas, "
          f"{sum(1 for _, s in results if s == SKIP)} omitidas.")
    if failed:
        print("Revise: " + ", ".join(failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())