"""Cambios pedidos por el experto en el Taller S14 (04/12/2026).

- La experiencia manda sobre el rubro: «Mi experiencia» registra los contratos de la empresa y, junto con
  las palabras clave del perfil, decide qué convocatorias se le muestran y cuánto suma en el semáforo.
- Búsqueda de convocatorias por palabras clave («videovigilancia»).
- (Los tipos de procedimiento excluidos están en test_entrevista_ajustes.py y el RUC obligatorio en test_hu008.py.)

Los ejemplos son los del taller: una empresa de TI con contratos de sistemas fotovoltaicos, VoiceBot,
servidores, cámaras y call center no debe ver licencias de AutoCAD ni sistemas de recetas.
"""
from decimal import Decimal

import pytest

from services import eligibility, experience, matching
from test_categorias_servicios_obras import PROFILE, TODAY, add_tender, listing, public_factory, signed_in  # noqa: F401
from test_empresa_frente_a_convocatorias import WORKS, label_status
from test_requisitos_analizados import with_facts

RECORDS = [
    {"description": "Adquisición e instalación de sistemas fotovoltaicos para instituciones educativas",
     "category": "bienes", "amount": Decimal("120000")},
    {"description": "Servicio de VoiceBot para atención al ciudadano", "category": "servicios", "amount": Decimal("80000")},
    {"description": "Adquisición de servidores para el centro de datos", "category": "bienes", "amount": Decimal("200000")},
    {"description": "Instalación de sistema de videovigilancia con cámaras IP", "category": "servicios",
     "amount": Decimal("150000")},
    {"description": "Servicio de call center para orientación al usuario", "category": "servicios",
     "amount": Decimal("90000")},
]


@pytest.mark.parametrize("title, expected", [
    # Lo que salió en el taller con el rubro «TI» y no es de la empresa
    ("Suscripción de una licencia de gestor de contenido y sus extensiones para 180 usuarios por 12 meses", None),
    ("Adquisición e implementación de un sistema informático de gestión de recetas e insumos", None),
    ("Licencia de software Autodesk AutoCAD", None),
    ("Servicio de mantenimiento de vehículos", None),
    # El contexto de la denominación no basta («instituciones educativas», «atención al ciudadano»)
    ("Adquisición de mobiliario para instituciones educativas", None),
    ("Servicio de atención al ciudadano en plataforma presencial", None),
    # Lo que sí es de la empresa
    ("Adquisición de paneles solares y sistemas fotovoltaicos", "experiencia"),
    ("Contratación del servicio de call center", "experiencia"),
    ("Adquisición de servidores tipo rack", "experiencia"),
    ("Adquisición de cámaras de videovigilancia para la municipalidad", "palabra clave"),
])
def test_la_experiencia_elige_las_convocatorias_parecidas(title, expected):
    terms = experience.search_terms("videovigilancia", RECORDS)
    found = experience.best_match({"title": title}, terms)
    assert (found["source"] if found else None) == expected


def test_la_busqueda_por_palabras_clave():
    tender = {"title": "Adquisición de cámaras de videovigilancia", "items": [{"description": "CAMARA IP DOMO"}]}
    assert experience.matches_query(tender, "videovigilancia")
    assert experience.matches_query(tender, "call center, cámaras")          # alternativas separadas por comas
    assert not experience.matches_query({"title": "Servicio de seguridad y vigilancia"}, "cámaras de seguridad")
    assert not experience.matches_query(tender, "autocad")


def test_solo_suman_los_contratos_parecidos_y_del_mismo_objeto():
    tender = {"title": "Instalación de cámaras de videovigilancia"}
    assert experience.for_tender(tender, "servicios", RECORDS)["amount"] == Decimal("150000")
    assert experience.for_tender(tender, "bienes", RECORDS)["amount"] == Decimal("0")


# --------------------------------------------------------------------------- semáforo
def works_records(*descriptions_and_amounts):
    return [{"description": d, "category": "obras", "amount": Decimal(a)} for d, a in descriptions_and_amounts]


def test_el_semaforo_usa_el_monto_de_los_contratos_parecidos():
    tender = with_facts(WORKS)            # «EJECUCION DE OBRA: MEJORAMIENTO DE PISTAS», pide S/ 900,000
    enough = works_records(("Mejoramiento de pistas y veredas del centro poblado", "950000"),
                           ("Construcción de losa deportiva", "400000"))
    result = eligibility.evaluate(tender, PROFILE, [], {}, TODAY, members=[], experiences=enough)
    status, reason = label_status(result, "Facturación en obras")
    assert status == "pass" and "1 contrato parecido de Mi experiencia" in reason
    assert label_status(result, "Experiencia en contratos parecidos")[0] == "nota"

    short = works_records(("Mejoramiento de pistas en el jirón Lima", "300000"),
                          ("Construcción de losa deportiva", "800000"))
    status, _ = label_status(eligibility.evaluate(tender, PROFILE, [], {}, TODAY, members=[], experiences=short),
                             "Facturación en obras")
    assert status != "pass"                # el total declarado (S/ 900,000) ya no basta


def test_sin_contratos_parecidos_no_da_verde_con_el_total_declarado():
    unrelated = works_records(("Construcción de losa deportiva", "2000000"))
    result = eligibility.evaluate(with_facts(WORKS), PROFILE, [], {}, TODAY, members=[], experiences=unrelated)
    status, reason = label_status(result, "Facturación en obras")
    assert status == "pending" and "ninguno de sus 1 contratos de Mi experiencia" in reason
    assert label_status(result, "Experiencia en contratos parecidos")[0] == "pending"
    assert result["color"] != "verde"


def test_sin_contratos_registrados_se_mantiene_el_monto_declarado():
    result = eligibility.evaluate(with_facts(WORKS), PROFILE, [], {}, TODAY, members=[], experiences=[])
    assert label_status(result, "Facturación en obras")[0] == "pass"
    assert not any(c["key"] == "experiencia_registrada" for c in result["checks"])


# --------------------------------------------------------------------------- pantallas
def test_mi_experiencia_agrega_lista_y_borra_solo_lo_propio(account_client, account_factory):
    uid = signed_in(account_client, account_factory)
    page = account_client.get("/perfil/experiencia")
    assert page.status_code == 200 and "Aún no registra contratos" in page.text
    bad = account_client.post("/perfil/experiencia", data={"description": "Servicio", "category": "servicios",
                                                           "amount": "1000", "evidence_type": "contrato"})
    assert bad.status_code == 400                    # «Servicio» no dice qué se prestó
    ok = account_client.post("/perfil/experiencia", data={
        "description": "Instalación de sistema de videovigilancia", "entity": "Municipalidad de Trujillo",
        "category": "servicios", "amount": "150000.50", "contract_date": "2025-03-10", "evidence_type": "conformidad"})
    assert ok.status_code == 302
    records = experience.list_records(account_factory, uid)
    assert [(r["description"], r["amount"], r["evidence_label"]) for r in records] == [
        ("Instalación de sistema de videovigilancia", Decimal("150000.50"), "Constancia de prestación o conformidad")]
    assert "videovigilancia" in account_client.get("/perfil/experiencia").text
    # Otra cuenta no puede borrarlo
    from services import accounts
    other = accounts.create_user(account_factory, "otra@example.test", "Clave de prueba larga 2026", "Otra")
    assert experience.delete_record(account_factory, other, records[0]["id"]) is False
    assert account_client.post(f"/perfil/experiencia/{records[0]['id']}/eliminar").status_code == 302
    assert experience.list_records(account_factory, uid) == []


def test_para_mi_empresa_con_experiencia_no_filtra_por_rubro(account_client, account_factory, public_factory):  # noqa: F811
    # Perfil de obras con rubro 7214; la convocatoria parecida a su experiencia es de otro rubro.
    add_tender(public_factory, "2001", "obras", "9999", "Licitación Pública Abreviada",
               title="MEJORAMIENTO DE PISTAS Y VEREDAS EN EL DISTRITO")
    add_tender(public_factory, "2002", "obras", "7214", "Licitación Pública Abreviada",
               title="CONSTRUCCION DE PUENTE PEATONAL")
    uid = signed_in(account_client, account_factory)
    html = account_client.get("/convocatorias?para_mi=1").get_data(as_text=True)
    assert "PUENTE PEATONAL" in html and "MEJORAMIENTO DE PISTAS" not in html      # sin experiencia: por rubro
    assert "registre sus contratos" in html
    experience.add_record(account_factory, uid, {"description": "Mejoramiento de pistas y veredas", "entity": "",
                                                 "category": "obras", "amount": Decimal("950000"),
                                                 "contract_date": None, "evidence_type": "contrato"})
    html = account_client.get("/convocatorias?para_mi=1").get_data(as_text=True)
    assert "MEJORAMIENTO DE PISTAS" in html and "PUENTE PEATONAL" not in html
    assert "data-match-reason" in html and "El rubro no se usa para filtrar" in html
    result = matching.candidates(account_factory, uid, __import__("services").tenders.open_tenders())
    assert result["mode"] == "experiencia" and list(result["reasons"]) == ["2001"]


def test_el_listado_busca_por_palabras_clave(account_client, public_factory):  # noqa: F811
    add_tender(public_factory, "3001", "bienes", "4617", "Subasta Inversa Electrónica",
               title="ADQUISICION DE CAMARAS DE VIDEOVIGILANCIA")
    add_tender(public_factory, "3002", "bienes", "4321", "Subasta Inversa Electrónica",
               title="LICENCIA DE SOFTWARE AUTODESK AUTOCAD")
    html = account_client.get("/convocatorias?q=videovigilancia").get_data(as_text=True)
    assert "CAMARAS DE VIDEOVIGILANCIA" in html and "AUTOCAD" not in html
    assert 'value="videovigilancia"' in html


# --------------------------------------------------------------------------- consorcio: condiciones
def test_la_invitacion_lleva_participacion_operador_y_representante(account_factory):
    from test_hu012_consorcio import company
    leader = company(account_factory, "lider@example.test", "Cámaras del Norte SAC")
    partner = company(account_factory, "socia@example.test", "Servidores Andinos SAC")
    third = company(account_factory, "tercera@example.test", "Redes del Sur EIRL")
    assert leader.post("/consorcio", data={"name": "Consorcio Videovigilancia"}).status_code == 302
    sent = leader.post("/consorcio/1/invitar", data={
        "email": "socia@example.test", "share": "30", "tax_operator": "invitada",
        "common_representative": "lider", "notes": "La socia aporta la experiencia en servidores."})
    assert sent.status_code == 302
    page = leader.get("/consorcio/1").text
    assert "Propuesta: participación 30 %" in page and "operador tributario: la empresa invitada" in page

    # La suma no puede dejar a la líder sin participación; solo un operador tributario entre las invitadas
    too_much = leader.post("/consorcio/1/invitar", data={"email": "tercera@example.test", "share": "70"})
    assert too_much.status_code == 400 and "menos de 70 %" in too_much.text
    second_operator = leader.post("/consorcio/1/invitar", data={"email": "tercera@example.test",
                                                               "tax_operator": "invitada"})
    assert second_operator.status_code == 400 and "operador tributario" in second_operator.text
    assert leader.post("/consorcio/1/invitar", data={"email": "tercera@example.test", "share": "abc"}).status_code == 400

    # La invitada ve las condiciones antes de aceptar
    inbox = partner.get("/consorcio").text
    assert "participación de su empresa 30 %" in inbox and "operador tributario (factura y cobra): su empresa" in inbox
    assert partner.post("/consorcio/invitaciones/1/aceptar").status_code == 302
    summary = partner.get("/consorcio/1").text
    assert "Condiciones del consorcio" in summary and "70 % (líder)" in summary
    assert "Operador tributario:</strong> Servidores Andinos SAC" in summary
    assert "Representante común:</strong> Cámaras del Norte SAC" in summary
    assert third.get("/consorcio").status_code == 200


def test_condiciones_por_defecto_y_validacion():
    from services import consortia
    terms, error = consortia.parse_terms({})
    assert error is None and terms == {"share": None, "tax_operator": "por_definir",
                                       "common_representative": "por_definir", "notes": ""}
    assert consortia.parse_terms({"share": "100"})[1] and consortia.parse_terms({"share": "0"})[1]
    assert consortia.parse_terms({"share": "12,5"})[0]["share"] == Decimal("12.5")
    assert consortia.parse_terms({"tax_operator": "otra"})[1]


# --------------------------------------------------------------------------- evaluar mi producto
def test_entidades_que_compran_el_bien_todos_los_anios():
    import pandas as pd
    from services import analytics
    rows = pd.DataFrame([
        {"entidad": "MUNICIPALIDAD A", "lugar": "LA LIBERTAD", "fecha_buenapro": "2023-03-10", "bp_year": 2023,
         "bp_month": 3, "precio_unitario": 10.0, "cantidad": 100.0},
        {"entidad": "MUNICIPALIDAD A", "lugar": "LA LIBERTAD", "fecha_buenapro": "2024-03-15", "bp_year": 2024,
         "bp_month": 3, "precio_unitario": 12.0, "cantidad": 120.0},
        {"entidad": "MUNICIPALIDAD A", "lugar": "LA LIBERTAD", "fecha_buenapro": "2025-04-02", "bp_year": 2025,
         "bp_month": 4, "precio_unitario": 11.0, "cantidad": 90.0},
        {"entidad": "HOSPITAL B", "lugar": "LIMA", "fecha_buenapro": "2025-05-01", "bp_year": 2025,
         "bp_month": 5, "precio_unitario": 9.0, "cantidad": 50.0},          # una sola vez: no es recurrente
    ])
    found = analytics.recurring_buyers(rows)
    assert [r["name"] for r in found] == ["MUNICIPALIDAD A"]
    assert found[0]["years"] == [2023, 2024, 2025] and found[0]["months"] == ["marzo"]
    assert found[0]["last_date"] == "2025-04-02" and found[0]["last_price"] == 11.0


# --------------------------------------------------------------------------- sustentos en Mi experiencia (04/12/2026)
def _contract(factory, uid, description="Instalación de sistema de videovigilancia"):
    return experience.add_record(factory, uid, {"description": description, "entity": "", "category": "servicios",
                                                "amount": Decimal("150000"), "contract_date": None,
                                                "evidence_type": "conformidad"})


def _upload_evidence(client, record_id, content, kind="contrato", filename="contrato.pdf"):
    import io
    return client.post(f"/perfil/experiencia/{record_id}/documentos",
                       data={"kind": kind, "file": (io.BytesIO(content), filename)})


def test_cada_contrato_tiene_su_propio_sustento(account_client, account_factory):
    from test_hu015 import pdf_bytes
    from services import company_documents
    uid = signed_in(account_client, account_factory)
    record = _contract(account_factory, uid)
    response = _upload_evidence(account_client, record, pdf_bytes(label="Contrato 001"), filename="contrato 001.pdf")
    assert response.status_code == 302 and response.location.endswith(f"#contrato-{record}")
    saved = experience.list_records(account_factory, uid)[0]["documents"]
    assert [(d["filename"], d["kind_label"]) for d in saved] == [("contrato 001.pdf", "Contrato")]
    page = account_client.get("/perfil/experiencia").text
    assert "contrato 001.pdf" in page and "data-experience-upload" in page and "sin sustento" not in page
    # Cuenta como documento de experiencia para el semáforo, pero no se lista en Documentos de mi empresa
    inventory = company_documents.evaluation_inventory(account_factory, uid)
    assert inventory["experiencia"]["available"] == [saved[0]["id"]]
    documents_page = account_client.get("/documentos").text
    assert "contrato 001.pdf" not in documents_page and "tiene 1 documento allí" in documents_page
    # Editarlo desde Documentos lleva a Mi experiencia; se quita desde su contrato
    assert account_client.get(f"/documentos/{saved[0]['id']}/editar").location.endswith(f"#contrato-{record}")
    assert account_client.post(f"/perfil/experiencia/documentos/{saved[0]['id']}/eliminar").status_code == 302
    assert experience.list_records(account_factory, uid)[0]["documents"] == []
    assert "1 contrato sin sustento subido" in account_client.get("/perfil/experiencia").text


def test_un_pdf_de_experiencia_subido_antes_se_mueve_a_su_contrato(account_client, account_factory):
    from test_hu015 import pdf_bytes
    from services import company_documents
    uid = signed_in(account_client, account_factory)
    content = pdf_bytes(label="Conformidad antigua")
    pdf = {"filename": "conformidad.pdf", "content": content, "size_bytes": len(content), "page_count": 1,
           "sha256": __import__("hashlib").sha256(content).hexdigest()}
    legacy = company_documents.add_document(account_factory, uid, {"document_type": "experiencia", "valid_from": None,
                                                                   "expires_on": None, "license_kind": None,
                                                                   "license_name": None}, pdf)
    assert "data-legacy-experience" in account_client.get("/documentos").text
    record = _contract(account_factory, uid)
    _upload_evidence(account_client, record, content, kind="conformidad")
    docs = experience.list_records(account_factory, uid)[0]["documents"]
    assert [d["id"] for d in docs] == [legacy]                    # se movió; no se duplicó
    # Otro contrato no puede reclamar el mismo PDF
    second = _contract(account_factory, uid, "Instalación de cámaras de seguridad")
    _upload_evidence(account_client, second, content)
    by_id = {r["id"]: r for r in experience.list_records(account_factory, uid)}
    assert by_id[second]["documents"] == [] and [d["id"] for d in by_id[record]["documents"]] == [legacy]
    assert "como sustento de otro contrato" in account_client.get("/perfil/experiencia").text


def test_borrar_el_contrato_borra_sus_sustentos_y_no_se_toca_lo_ajeno(account_client, account_factory):
    from test_hu015 import pdf_bytes
    from services import accounts, company_documents
    uid = signed_in(account_client, account_factory)
    record = _contract(account_factory, uid)
    _upload_evidence(account_client, record, pdf_bytes(label="Contrato a borrar"))
    other = accounts.create_user(account_factory, "otra2@example.test", "Clave de prueba larga 2026", "Otra")
    with pytest.raises(experience.ExperienceError):
        experience.add_document(account_factory, other, record, "contrato", {"sha256": "x"})
    doc_id = experience.list_records(account_factory, uid)[0]["documents"][0]["id"]
    assert experience.delete_document(account_factory, other, doc_id) is False
    assert account_client.post(f"/perfil/experiencia/{record}/eliminar").status_code == 302
    assert company_documents.list_documents(account_factory, uid) == []


def test_el_semaforo_avisa_si_los_contratos_parecidos_no_tienen_sustento():
    """04/12/2026: la experiencia escrita a mano cuenta; sin PDF hay un aviso, pero no cambia el color."""
    tender = with_facts(WORKS)
    without = [{"description": "Mejoramiento de pistas y veredas", "category": "obras", "amount": Decimal("950000"),
                "documents": []}]
    result = eligibility.evaluate(tender, PROFILE, [], {}, TODAY, members=[], experiences=without)
    status, reason = label_status(result, "Experiencia en contratos parecidos")
    assert status == "aviso" and "Aviso: ninguno tiene su sustento" in reason
    assert label_status(result, "Facturación en obras")[0] == "pass"
    with_doc = [dict(without[0], documents=[{"id": 1}])]
    result = eligibility.evaluate(tender, PROFILE, [], {}, TODAY, members=[], experiences=with_doc)
    status, reason = label_status(result, "Experiencia en contratos parecidos")
    assert status == "nota" and "Aviso" not in reason


def test_bases_sin_analizar_usan_la_experiencia_registrada_y_no_piden_el_pdf():
    """En bases leídas pero no analizadas por Gemini (bloques de texto), el mínimo se compara con los contratos
    parecidos registrados, y la falta del PDF de experiencia o del RNP declarado no es un problema del requisito."""
    block = ("El postor debe acreditar experiencia por un monto facturado acumulado equivalente a S/ 500,000.00 "
             "en mejoramiento de pistas, e inscripción vigente en el RNP.")
    tender = {"code": "7001", "ocid": "o-7001", "title": "MEJORAMIENTO DE PISTAS Y VEREDAS", "category": "obras",
              "state": "vigente", "requirements_status": "extraido", "currency": "PEN", "estimated_value": Decimal("900000"),
              "deadline_at": None, "published_at": None, "rubros": [], "items": [], "facts": None,
              "requirements": [{"text": block, "page": 3, "file_name": "bases.pdf", "key": "k1"}]}
    profile = dict(PROFILE, similar_contracts_amount=Decimal("0"), rnp_registers=["ejecutor_obras"])
    records = [{"description": "Mejoramiento de pistas y veredas", "category": "obras", "amount": Decimal("650000"),
                "documents": []}]
    check = next(c for c in eligibility.evaluate(tender, profile, [], {}, TODAY, members=[], experiences=records)["checks"]
                 if c["key"] == "k1")
    assert "experiencia propia" not in check["reason"] and "Documentos de" not in check["reason"]
    short = [dict(records[0], amount=Decimal("100000"))]
    check = next(c for c in eligibility.evaluate(tender, profile, [], {}, TODAY, members=[], experiences=short)["checks"]
                 if c["key"] == "k1")
    assert "La experiencia propia (100000) es menor al mínimo de las bases (500000" in check["reason"]


# --------------------------------------------------------------------------- hallazgos de prueba_gemini.py (04/12/2026)
def test_se_descarta_la_introduccion_que_cuenta_mal_las_convocatorias():
    from services import assistant
    facts = {"convocatorias": [{"code": c} for c in ("1001", "1002", "1003")], "empresa": {}, "rubros": []}
    items = [{"codigo": c, "texto": "Revise las bases."} for c in ("1001", "1002", "1003")]
    payload = assistant._valid_payload({"intro": "Se han revisado 7 convocatorias vigentes.", "items": items,
                                        "cierre": "Le muestro tres convocatorias."}, {"1001", "1002", "1003"}, facts)
    assert payload["intro"] == "" and payload["cierre"] == "Le muestro tres convocatorias."
    ok = assistant._valid_payload({"intro": "Encontré 3 convocatorias para usted (Ley 32069).", "items": items},
                                  {"1001", "1002", "1003"}, facts)
    assert ok["intro"].startswith("Encontré 3")


def test_saludo_y_documentos_no_buscan_convocatorias(account_factory, monkeypatch):
    from services import assistant
    from test_assistant import make_user
    uid = make_user(account_factory)
    monkeypatch.setattr(assistant, "search_tenders_node", lambda state: pytest.fail("no debía buscar convocatorias"))
    graph = assistant.build_assistant_graph()
    monkeypatch.setattr(assistant, "ASSISTANT_GRAPH", graph)
    for query, status in (("Hola", "greeting"), ("¿Qué documentos me faltan?", "documents")):
        result = assistant.ask_assistant(query, user_id=uid, factory=account_factory, call_model=lambda p: {})
        assert result["status"] == status


def test_el_semaforo_no_carga_los_vectores_del_rag(monkeypatch):
    from sqlalchemy import event
    from services import db, tenders
    engine = db.make_engine("sqlite://")
    db.create_tables(engine)
    factory = db.make_session_factory(engine)
    monkeypatch.setattr(tenders, "_factory", factory, raising=False)
    tenders.use_session_factory(factory)
    with factory.begin() as session:
        row = db.Tender(ocid="ocds-x-1", code="5001", title="ADQUISICION DE CAMARAS", state="vigente")
        row.chunks.append(db.RequirementChunk(chunk_index=0, text="Experiencia del postor", page=1, embedding=[0.1] * 768))
        session.add(row)
    seen = []
    event.listen(engine, "before_cursor_execute", lambda c, cur, st, p, ctx, em: seen.append(st))
    loaded = eligibility.load_tenders(["5001"])
    assert "5001" in loaded
    assert not any("fragmentos.embedding" in st for st in seen)


def test_requisitos_por_lote_iguales_a_uno_por_uno(monkeypatch):
    """El asistente lee los requisitos de todas las convocatorias juntas; debe dar lo mismo que de una en una."""
    from services import db, tenders
    engine = db.make_engine("sqlite://")
    db.create_tables(engine)
    factory = db.make_session_factory(engine)
    tenders.use_session_factory(factory)
    with factory.begin() as session:
        read = db.Tender(ocid="o-1", code="6001", title="A", state="vigente", requirements_status="extraido")
        for k, page in enumerate((2, 2, 5)):
            read.chunks.append(db.RequirementChunk(chunk_index=k, page=page, text=f"Requisito {k}", file_name="bases.pdf"))
        empty = db.Tender(ocid="o-2", code="6002", title="B", state="vigente", requirements_status="extraido")
        empty.documents.append(db.TenderDocument(title="Bases", url="https://x/6002.pdf", is_bases=True))
        pending = db.Tender(ocid="o-3", code="6003", title="C", state="vigente", requirements_status=None)
        session.add_all([read, empty, pending])
    batch = tenders.requirements_many(["6001", "6002", "6003", "9999"])
    assert set(batch) == {"6001", "6002", "6003"}
    for code in ("6001", "6002", "6003"):
        assert batch[code] == tenders.requirements_of(code)
    # 6002 publica bases pero sin texto: no_legible; 6003 no publica bases: sin_bases (no «no pudimos leer»)
    assert batch["6001"]["available"] and batch["6002"]["status"] == "no_legible" and batch["6003"]["status"] == "sin_bases"
    assert tenders.requirements_many([]) == {}


# --------------------------------------------------------------------------- 04/12/2026 (tarde)
def test_el_listado_y_la_ficha_muestran_que_se_compra(account_client, public_factory):  # noqa: F811
    from services import db as _db
    add_tender(public_factory, "4001", "bienes", "4211", "Licitación Pública Abreviada", title="LP-ABR-22-2026-HEJCU-1")
    with public_factory.begin() as session:
        session.scalar(__import__("sqlalchemy").select(_db.Tender).where(_db.Tender.code == "4001")).description = \
            "ADQUISICION DE MONITORES DE FUNCIONES VITALES PARA EL SERVICIO DE EMERGENCIA"
    listing = account_client.get("/convocatorias").get_data(as_text=True)
    assert "ADQUISICION DE MONITORES DE FUNCIONES VITALES" in listing and "Nomenclatura: LP-ABR-22-2026-HEJCU-1" in listing
    sheet = account_client.get("/convocatorias/4001").get_data(as_text=True)
    assert '<h1 class="page-title">ADQUISICION DE MONITORES' in sheet and "LP-ABR-22-2026-HEJCU-1" in sheet


@pytest.mark.parametrize("title, expected", [
    ("ADQUISICION DE MONITORES DE FUNCIONES VITALES PARA EL HOSPITAL", False),   # el caso de la captura
    ("ADQUISICION DE MONITOR MULTIPARAMETRO", False),
    ("SERVICIO DE MONITOREO SATELITAL GPS DE UNIDADES", True),
    ("CONTRATACION DEL SERVICIO DE MONITOREO VEHICULAR", True),
])
def test_monitoreo_no_se_confunde_con_monitores(title, expected):
    terms = experience.search_terms("", [{"description": "SERVICIO DE MONITOREO DE VEHICULOS VIA GPS PARA LA "
                                                         "SUBGERENCIA DE SERENAZGO", "category": "servicios",
                                          "amount": Decimal("87000")}])
    assert bool(experience.best_match({"title": title}, terms)) is expected


def test_las_siglas_cortas_cuentan():
    assert "gps" in experience.ordered_stems("Monitoreo vía GPS")
    assert "led" in experience.ordered_stems("Luminarias LED")
    assert experience.ordered_stems("de la por con sin") == []


@pytest.mark.parametrize("status, has_bases, expected", [
    ("pendiente", False, "todavía no publica las bases"),
    ("no_legible", False, "todavía no publica las bases"),
    ("pendiente", True, "se leerán en la próxima actualización"),
    ("error", True, "No se pudieron descargar"),
    ("no_legible", True, "no tienen texto que se pueda leer"),
    ("seccion_no_encontrada", True, "no encontramos la sección"),
])
def test_sin_requisitos_el_semaforo_queda_gris_y_explica_el_caso(status, has_bases, expected):
    tender = {"code": "8001", "ocid": "o-8001", "title": "X", "category": "bienes", "state": "vigente",
              "requirements_status": status, "requirements": [], "currency": "PEN", "estimated_value": Decimal("50000"),
              "deadline_at": None, "published_at": None, "rubros": [], "items": [], "facts": None,
              "bases_url": "https://seace.example/8001.pdf" if has_bases else None}
    result = eligibility.evaluate(tender, PROFILE, [], {}, TODAY, members=[])
    assert result["color"] == "gris" and result["label"] == "Por verificar en las bases"
    assert expected in result["reason"]
    if not has_bases:
        assert "ábralas" not in result["reason"].lower() and "revíselas" not in result["reason"].lower()