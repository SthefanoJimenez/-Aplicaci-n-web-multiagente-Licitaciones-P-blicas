"""Lectura de bases por demanda (04/12/2026).

Con más de 3000 vigentes sin leer y un cupo de 25 lecturas por ejecución (por costo de Gemini y tesseract),
leer «las más recientes» dejaba en gris lo que los usuarios consultaban. Ahora:
- primero se leen las convocatorias que les interesan a las empresas registradas (experiencia, palabras clave
  o rubros, y su categoría), de la que cierra antes a la que cierra después;
- las que no publican bases se marcan sin usar el cupo;
- si una convocatoria marcada sin bases las publica después, vuelve a quedar por leer.
"""
from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from services import accounts, db, demand, experience, ingest, rag

NOW = datetime(2026, 12, 4, 12, tzinfo=timezone.utc)


@pytest.fixture
def public():
    engine = db.make_engine("sqlite://")
    db.create_tables(engine)
    yield db.make_session_factory(engine)
    engine.dispose()


def add(factory, code, title, *, category="bienes", rubros="", days_left=10, bases=True, published_days_ago=1):
    with factory.begin() as session:
        tender = db.Tender(ocid=f"o-{code}", code=code, title=title, description=title, state="vigente",
                           category=category, rubros=rubros, published_at=NOW - timedelta(days=published_days_ago),
                           deadline_at=NOW + timedelta(days=days_left), requirements_status="pendiente")
        if bases:
            tender.documents.append(db.TenderDocument(title="Bases Administrativas", url=f"https://seace.example/{code}",
                                                      doc_format="pdf", is_bases=True))
        session.add(tender)
        session.flush()
        return tender.id


def company(account_factory, email, *, categories=("bienes",), keywords="", rubros="", contracts=()):
    uid = accounts.create_user(account_factory, email, "Clave de prueba larga 2026", email.split("@")[0])
    accounts.save_profile(account_factory, uid, {
        "company_name": email, "ruc": "20512345678", "business_activity": "Venta al Estado", "rubros": rubros,
        "monthly_sales": Decimal("1"), "experience_years": 1, "similar_contracts_amount": Decimal("0"),
        "specialized_staff": "-", "categories": list(categories), "search_keywords": keywords})
    for description in contracts:
        experience.add_record(account_factory, uid, {"description": description, "entity": "",
                                                     "category": categories[0], "amount": Decimal("100000"),
                                                     "contract_date": None, "evidence_type": "contrato"})
    return uid


def test_se_leen_primero_las_que_interesan_y_las_que_cierran_antes(public, account_factory):
    others = [add(public, f"90{i}", f"ADQUISICION DE MOBILIARIO {i}", published_days_ago=0) for i in range(5)]
    late = add(public, "101", "ADQUISICION DE CAMARAS DE VIDEOVIGILANCIA", days_left=20, published_days_ago=9)
    soon = add(public, "102", "SERVICIO DE INSTALACION DE CAMARAS IP", category="servicios", days_left=3,
               published_days_ago=9)
    company(account_factory, "camaras@example.test", categories=("bienes", "servicios"),
            contracts=["Instalación de cámaras de videovigilancia"])
    with public() as session:
        wanted = demand.wanted_pending(session, account_factory)
        assert set(wanted) == {late, soon}
        first_three = rag.pending_ids(session, 3, wanted)
        assert first_three[:2] == [soon, late] and first_three[2] in others          # cierra antes → primero
        assert rag.pending_ids(session, 1, wanted) == [soon]
        everything = rag.pending_ids(session, None, wanted)
        assert everything[:2] == [soon, late] and set(everything[2:]) == set(others)
        assert rag.pending_ids(session, None) != everything                          # sin empresas: orden de siempre


def test_la_categoria_y_las_palabras_clave_tambien_cuentan(public, account_factory):
    goods = add(public, "201", "ADQUISICION DE LUMINARIAS LED", category="bienes")
    works = add(public, "202", "INSTALACION DE LUMINARIAS LED EN PARQUES", category="obras")
    add(public, "203", "ADQUISICION DE PAPEL BOND", category="bienes")
    company(account_factory, "led@example.test", categories=("bienes",), keywords="luminarias LED")
    with public() as session:
        assert demand.wanted_pending(session, account_factory) == [goods]        # la de obras no es su categoría
    assert works


def test_una_empresa_sin_nada_declarado_no_adelanta_todo(public, account_factory):
    add(public, "301", "ADQUISICION DE CAMARAS")
    company(account_factory, "vacia@example.test")
    with public() as session:
        assert demand.wanted_pending(session, account_factory) == []


def test_las_que_no_publican_bases_no_usan_el_cupo(public):
    without = [add(public, f"40{i}", f"CONVOCATORIA SIN BASES {i}", bases=False) for i in range(3)]
    with_bases = add(public, "410", "CONVOCATORIA CON BASES")
    calls = []
    summary = rag.index_pending(public, limit=1, fetch=lambda url: calls.append(url) or b"%PDF-1.4",
                                embed=lambda texts, task: [[0.0] * 768 for _ in texts], use_ocr=False)
    assert summary["without_bases"] == 3 and summary["processed"] == 1
    assert calls == ["https://seace.example/410"]                                   # el cupo fue para la que sí tiene
    with public() as session:
        statuses = {t.id: t.requirements_status for t in session.query(db.Tender)}
    assert all(statuses[i] == "no_legible" for i in without) and statuses[with_bases] != "pendiente"


def test_si_publica_las_bases_despues_vuelve_a_quedar_por_leer(public):
    tender_id = add(public, "501", "CONVOCATORIA QUE PUBLICA TARDE", bases=False)
    rag.mark_without_bases(public)
    with public.begin() as session:
        tender = session.get(db.Tender, tender_id)
        assert tender.requirements_status == "no_legible"
        ingest._sync_documents(tender, {"documents": [{"title": "Bases Administrativas", "type": "biddingDocuments",
                                                       "format": "pdf", "url": "https://seace.example/501"}]})
        assert tender.requirements_status == "pendiente"
    # Y una convocatoria nueva, que ya estaba pendiente, no cambia
    other = add(public, "502", "CONVOCATORIA NUEVA", bases=False)
    with public.begin() as session:
        tender = session.get(db.Tender, other)
        ingest._sync_documents(tender, {"documents": [{"title": "Bases Administrativas", "type": "biddingDocuments",
                                                       "format": "pdf", "url": "https://seace.example/502"}]})
        assert tender.requirements_status == "pendiente"


def test_si_la_base_de_cuentas_falla_se_sigue_con_el_orden_de_siempre(monkeypatch, capsys):
    import config
    import ingest_job
    monkeypatch.setattr(config, "ACCOUNTS_DATABASE_URL", "sqlite:////ruta/que/no/existe/cuentas.db")
    engine = db.make_engine("sqlite://")
    db.create_tables(engine)
    assert ingest_job.wanted_pending(db.make_session_factory(engine)) == []
    assert "se sigue con el orden de siempre" in capsys.readouterr().out


# --------------------------------------------------------------------------- lector: casos del diagnóstico (04/12/2026)
from services import bases_reader  # noqa: E402

BODY = ("A. CAPACIDAD LEGAL\nHabilitación: inscripción vigente en el RNP.\n"
        "B. EXPERIENCIA DEL POSTOR EN LA ESPECIALIDAD\nRequisito: monto facturado acumulado equivalente a "
        "S/ 150,000.00 por la venta de bienes iguales o similares.\n") * 5


def verdict_of(text):
    found = bases_reader.candidates(text)
    return [c["verdict"] for c in found if c["kind"] == "requisitos"]


@pytest.mark.parametrize("heading", [
    "3.4.1 REQUISITO DE CALIFICACIÓN ADICIONAL",          # 1264258: en singular
    "EREQUISITOS DE CALIFICACIÓN",                         # 1266413: letra pegada por el OCR
    "ye Las REQUISITOS DE CALIFICACIÓN OBLIGATORIOS",      # 1266413: palabritas sueltas del OCR
    "A 3.5.2 REQUISITOS DE CALIFICACIÓN ADICIONAL",        # 1266413
    "3.6 REQUISITOS DE CALIFICACIÓN",
])
def test_titulos_reales_se_reconocen(heading):
    assert verdict_of(f"texto previo\n{heading}\n{BODY}") == ["seccion"]


@pytest.mark.parametrize("line", [
    "b. Revisión de los requisitos de calificación: los evaluadores verifican",
    "de los requisitos de calificación que se detallan en el capítulo",
    "Documentos para acreditar los requisitos de calificación",
])
def test_las_menciones_en_un_parrafo_siguen_sin_ser_titulo(line):
    assert verdict_of(f"texto previo\n{line}\n{BODY}") == ["mencion"]


def test_anexo_dentro_de_la_seccion_no_la_corta():
    text = (f"x\n3.6 REQUISITOS DE CALIFICACIÓN\nPresentar la declaración jurada según el\nAnexo N° 6 de las bases.\n"
            f"{BODY}\nCAPÍTULO IV\nFACTORES DE EVALUACIÓN")
    start, end = bases_reader.best_section(text)
    assert "S/ 150,000.00" in text[start:end] and "CAPÍTULO IV" not in text[start:end]
    for title in ("\nANEXOS\n", "\nCapítulo IV Factores\n", "\n4. Factores de evaluación\n"):
        text = f"x\n3.6 REQUISITOS DE CALIFICACIÓN\n{BODY}{title}otra cosa " * 1
        start, end = bases_reader.best_section(text + "y" * 2000)
        assert title.strip() not in text[start:end]


def test_tildes_de_un_word_antiguo():
    wrong = ("RevisiÛn de los requisitos de calificaciÛn: EvaluaciÛn tÈcnica en el CapÌtulo III. "
             "Los ac·pites ìDocumentosî.")
    assert bases_reader.fix_mac_roman(wrong) == ("Revisión de los requisitos de calificación: Evaluación técnica en "
                                                 "el Capítulo III. Los acápites “Documentos”.")
    right = "Revisión de los requisitos de calificación: evaluación técnica. Precio · cantidad."
    assert bases_reader.fix_mac_roman(right) == right


def test_el_texto_de_una_imagen_del_word_va_donde_esta_la_imagen(monkeypatch):
    import io
    import zipfile
    document = (
        '<w:document xmlns:w="w" xmlns:r="r"><w:body>'
        "<w:p><w:r><w:t>17. Plazo de entrega</w:t></w:r></w:p>"
        "<w:p><w:r><w:t>18. Requisitos de calificación</w:t></w:r></w:p>"
        '<w:p><w:r><w:drawing><a:blip r:embed="rId5"/></w:drawing></w:r></w:p>'
        "<w:p><w:r><w:t>19. Otras condiciones</w:t></w:r></w:p>"
        + "<w:p><w:r><w:t>Texto general de las bases.</w:t></w:r></w:p>" * 40 +
        "</w:body></w:document>")
    rels = ('<Relationships><Relationship Id="rId5" Type="image" Target="media/image1.png"/></Relationships>')
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("word/document.xml", document)
        archive.writestr("word/_rels/document.xml.rels", rels)
        archive.writestr("word/media/image1.png", b"\x89PNG" + b"\0" * 40_000)
    monkeypatch.setattr(bases_reader, "ocr_image", lambda name, data: BODY)
    doc = bases_reader.document_text("bases.docx", buffer.getvalue(), use_ocr=True, word_images=True)
    heading = doc.text.index("18. Requisitos de calificación")
    assert doc.text.index("S/ 150,000.00") < doc.text.index("19. Otras condiciones")
    assert heading < doc.text.index("S/ 150,000.00") and doc.ocr_pages == {1}
    section = bases_reader._section_of(doc)
    assert section and "S/ 150,000.00" in section.text and section.source == "ocr"


def test_tildes_mezcladas_se_corrigen_solo_en_las_palabras_danadas():
    """05/12/2026: la base 1264288 trae partes bien y partes mal; antes no se corregía nada."""
    mixed = ("Licitación pública. Revisión técnica. RevisiÛn de los requisitos de calificaciÛn en el CapÌtulo III, "
             "ac·pites ìDocumentosî. 3.5 REQUISITOS DE CALIFICACI”N OBLIGATORIOS. Precio · cantidad.")
    assert bases_reader.fix_mac_roman(mixed) == (
        "Licitación pública. Revisión técnica. Revisión de los requisitos de calificación en el Capítulo III, "
        "acápites “Documentos”. 3.5 REQUISITOS DE CALIFICACIÓN OBLIGATORIOS. Precio · cantidad.")


def test_seccion_breve_que_termina_en_el_capitulo_siguiente_se_usa():
    """05/12/2026: en la subasta 1266167, «3.6 REQUISITOS DE CALIFICACIÓN» mide ~300 caracteres y sigue
    «CAPÍTULO IV EVALUACIÓN». Antes se descartaba por corta."""
    body = ("3.6.1 REQUISITOS DE CALIFICACIÓN OBLIGATORIOS\nA. CAPACIDAD LEGAL\nHABILITACIÓN: registro sanitario "
            "vigente emitido por DIGESA para el producto ofertado, conforme a la ficha técnica aprobada.\n"
            "Acreditación: copia simple del registro sanitario vigente a nombre del postor.\n")
    text = f"x\n3.6 REQUISITOS DE CALIFICACIÓN\n{body}CAPÍTULO IV\nEVALUACIÓN\nEl único factor es el precio. " + "y" * 3000
    assert set(verdict_of(text)) == {"breve"}
    start, end = bases_reader.best_section(text)
    assert "DIGESA" in text[start:end] and "CAPÍTULO IV" not in text[start:end]
    # Si hay una sección de largo normal, gana esa
    longer = text + f"\n7. REQUISITOS DE CALIFICACIÓN\n{BODY}"
    start, end = bases_reader.best_section(longer)
    assert "S/ 150,000.00" in longer[start:end]
    # Sin título de capítulo al final (se corta por otra cosa o termina el texto), sigue siendo «corta»
    assert set(verdict_of(f"x\n3.6 REQUISITOS DE CALIFICACIÓN\n{body}")) == {"corta"}