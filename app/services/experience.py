"""Experiencia de la empresa: los contratos que ya ejecutó (Taller S14, 04/12/2026, pedido del experto).

El experto fue claro: para las contrataciones públicas lo que decide a qué se puede postular es la
experiencia, no el rubro. «Una cosa es el rubro y otra la experiencia»: una empresa de TI especializada en
videovigilancia no puede postular a una licencia de AutoCAD, aunque las dos sean «tecnología».

Aquí la empresa registra cada contrato, orden de compra u orden de servicio que ejecutó, con su
denominación, entidad, monto y sustento. Con eso el sistema:

1. filtra las convocatorias vigentes por parecido con lo que la empresa ya vendió (services/matching.py);
2. busca por palabras clave del perfil o de la pantalla (por ejemplo «videovigilancia»);
3. en el semáforo suma solo los montos de los contratos parecidos a la convocatoria (services/eligibility.py),
   en lugar de un único total declarado que valía igual para cualquier objeto.

El parecido es léxico y determinista (sin modelo de lenguaje): raíces de las palabras significativas, sin
tildes y sin las palabras genéricas de las convocatorias («adquisición», «servicio», «sistema»…). Son datos
declarados por la empresa: no se verifican contra el SEACE.
"""
import math
import re
import unicodedata
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from sqlalchemy import Date, DateTime, ForeignKey, Numeric, String, func, select
from sqlalchemy.orm import Mapped, mapped_column

from services import company_documents
from services.accounts import CATEGORY_LABELS, AccountBase, Company, now

MAX_RECORDS = 200
DESCRIPTION_MAX = 500
ENTITY_MAX = 200

# Sustento del contrato. Pedido del experto: una orden de compra no es lo mismo que una constancia de
# prestación o conformidad; el sistema debe distinguir qué se adjunta.
EVIDENCE_TYPES = {
    "contrato": "Contrato",
    "orden_compra": "Orden de compra",
    "orden_servicio": "Orden de servicio",
    "conformidad": "Constancia de prestación o conformidad",
    "comprobante": "Comprobante de pago",
    "otro": "Otro",
}

# Palabras que aparecen en casi todas las convocatorias y no dicen qué se compra. Sin esta lista,
# «sistema de videovigilancia» se parecía a «sistema informático de gestión de recetas».
GENERIC_WORDS = {
    "adquisicion", "adquisiciones", "contratacion", "contratar", "servicio", "servicios", "suministro",
    "suministros", "compra", "compras", "bienes", "bien", "sistema", "sistemas", "equipo", "equipos",
    "equipamiento", "materiales", "material", "insumos", "insumo", "implementacion", "instalacion",
    "mantenimiento", "general", "generales", "diversos", "diversas", "varios", "para", "como", "segun",
    "entidad", "municipalidad", "distrital", "provincial", "regional", "gobierno", "nacional", "region",
    "local", "sede", "sedes", "unidad", "unidades", "ejecutora", "proyecto", "obra", "obras", "item", "items",
    "periodo", "meses", "dias", "anual", "anos", "minimo", "maximo", "usuarios", "tipo", "otros", "otras",
    "tecnico", "especializado", "especializada", "integral", "publica", "publico", "oficina", "oficinas",
    "nivel", "zona", "distrito", "provincia", "departamento", "peru", "lima", "contrato",
}
# Palabras cortas que no dicen qué se compra (las siglas de 3 letras como GPS, LED o UPS sí cuentan)
STOPWORDS = {"del", "los", "las", "con", "sin", "una", "uno", "unos", "unas", "sus", "que", "por", "via", "mas",
             "son", "ser", "sea", "les", "nos", "dia", "mes", "ano", "año", "desde", "hasta", "entre", "sobre",
             "bajo", "este", "esta", "estos", "estas", "otro", "todo", "todos", "cada", "dicho", "mismo", "serv",
             "adq", "contr", "nro", "num", "and", "the"}


def stem(word):
    """Raíz aproximada en castellano: sin plural ni vocal final de género.

    04/12/2026: antes se cortaba en seis letras y «monitoreo» y «monitores» quedaban iguales («monito»): una
    compra de monitores de un hospital salía parecida a un contrato de monitoreo GPS. Ahora «monitoreo» →
    «monitore» y «monitores» → «monitor»; «cámaras»/«cámara» → «camar»; «fotovoltaicos»/«fotovoltaica» →
    «fotovoltaic»; «servidores»/«servidor» → «servidor».
    """
    if len(word) > 5 and word.endswith("es") and word[-3] not in "aeiou":
        word = word[:-2]
    elif len(word) > 4 and word.endswith("s"):
        word = word[:-1]
    if len(word) > 4 and word[-1] in "aoe":
        word = word[:-1]
    return word


class CompanyExperience(AccountBase):
    __tablename__ = "experiencia_empresa"
    id: Mapped[int] = mapped_column(primary_key=True)
    company_id: Mapped[int] = mapped_column(ForeignKey("empresas.id"), index=True)
    description: Mapped[str] = mapped_column(String(DESCRIPTION_MAX))   # denominación del contrato
    entity: Mapped[str] = mapped_column(String(ENTITY_MAX), default="")  # entidad o cliente
    category: Mapped[str] = mapped_column(String(10))                     # bienes, servicios u obras
    amount: Mapped[Decimal] = mapped_column(Numeric(16, 2))               # monto facturado (S/)
    contract_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    evidence_type: Mapped[str] = mapped_column(String(20))                # EVIDENCE_TYPES
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now)


class ExperienceError(ValueError):
    """Mensaje apto para mostrar."""


# ---------------------------------------------------------------------------
# Comparación de textos
# ---------------------------------------------------------------------------

def plain(text):
    """Minúsculas sin tildes ni signos."""
    text = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", text)).strip()


def ordered_stems(text):
    """Raíces de las palabras significativas, en orden y sin repetir (sin números ni palabras genéricas)."""
    found = []
    for word in plain(text).split():
        if len(word) < 3 or word.isdigit() or word in GENERIC_WORDS or word in STOPWORDS:
            continue
        root = stem(word)
        if root not in found:
            found.append(root)
    return found


def stems(text):
    """Conjunto de raíces significativas de un texto."""
    return set(ordered_stems(text))


def phrases(text):
    """«videovigilancia, cámaras de seguridad; call center» → ['videovigilancia', 'cámaras de seguridad', 'call center']."""
    return [p.strip() for p in re.split(r"[,;\n]+", str(text or "")) if p.strip()]


def needed(count):
    """Cuántas raíces de una frase deben aparecer en la convocatoria si no aparece su núcleo.

    Las frases de hasta tres palabras deben aparecer completas; en las más largas bastan tres. Con menos, el
    contexto de la denominación («para instituciones educativas», «atención al ciudadano») hacía parecer
    iguales contratos de objetos distintos.
    """
    return count if count <= 3 else 3


def similarity(phrase, text_stems):
    """(¿se parece?, puntaje) entre una frase (lista de raíces en orden) y las raíces de una convocatoria.

    Se parece si aparece su núcleo —la primera palabra significativa: «fotovoltaicos» en «Adquisición e
    instalación de sistemas fotovoltaicos para instituciones educativas»— o si aparece la mayor parte de la
    frase (needed). La denominación de un contrato trae detalles (lugar, cantidades) que la convocatoria no
    repite; su núcleo, en cambio, dice qué se vendió.
    """
    phrase = list(phrase or [])
    if not phrase:
        return False, 0.0
    shared = len(set(phrase) & text_stems)
    head = phrase[0] in text_stems
    score = shared / len(phrase) + (0.5 if head else 0.0)
    return head or shared >= needed(len(phrase)), score


def tender_text(tender):
    """Título, descripción e ítems de una convocatoria (objeto de services.tenders o dict de eligibility)."""
    get = (lambda key: tender.get(key)) if isinstance(tender, dict) else (lambda key: getattr(tender, key, None))
    items = get("items") or []
    item_text = " ".join(str(i.get("description") or "") for i in items if isinstance(i, dict))
    return " ".join(str(part or "") for part in (get("title"), get("description"), item_text))


def matches_query(tender, query):
    """True si la convocatoria tiene las palabras buscadas (búsqueda por palabras clave de la pantalla).

    Varias frases separadas por comas se buscan como alternativas: «cámaras, videovigilancia».
    """
    text = stems(tender_text(tender))
    for phrase in phrases(query):
        found, _ = similarity(ordered_stems(phrase), text)
        if found:
            return True
    return False


def search_terms(keywords, records):
    """Lo que la empresa busca: sus palabras clave y la denominación de cada contrato registrado.

    Devuelve [{"text", "stems", "source", "record"}]; source es "palabra clave" o "experiencia".
    """
    terms = []
    for phrase in phrases(keywords):
        found = ordered_stems(phrase)
        if found:
            terms.append({"text": phrase, "stems": found, "source": "palabra clave", "record": None})
    for record in records or []:
        found = ordered_stems(record["description"])
        if found:
            terms.append({"text": record["description"], "stems": found, "source": "experiencia", "record": record})
    return terms


def best_match(tender, terms):
    """El término que mejor se parece a la convocatoria, o None. {"text", "source", "score"}."""
    text = stems(tender_text(tender))
    best = None
    for term in terms:
        found, score = similarity(term["stems"], text)
        if found and (best is None or score > best["score"]):
            best = {"text": term["text"], "source": term["source"], "score": score}
    return best


def similar_records(tender, category, records):
    """Contratos registrados que se parecen a la convocatoria y son del mismo objeto (bienes, servicios u obras)."""
    text = stems(tender_text(tender))
    found = []
    for record in records or []:
        if category and record["category"] != category:
            continue
        ok, score = similarity(ordered_stems(record["description"]), text)
        if ok:
            found.append({**record, "score": score})
    return sorted(found, key=lambda r: (-r["score"], -(r["amount"] or 0)))


def for_tender(tender, category, records):
    """Resumen para el semáforo: {"registered", "matched", "amount"}.

    registered: cuántos contratos tiene registrados la empresa (0 = el semáforo usa el monto declarado).
    matched: los parecidos a esta convocatoria y de su mismo objeto; amount: la suma de sus montos.
    """
    matched = similar_records(tender, category, records)
    return {"registered": len(records or []), "matched": matched,
            "amount": sum((Decimal(r["amount"]) for r in matched), Decimal("0"))}


# ---------------------------------------------------------------------------
# Registro
# ---------------------------------------------------------------------------

def _company_id(db, user_id):
    company = db.scalar(select(Company).where(Company.user_id == user_id))
    if company is None:
        raise ExperienceError("La cuenta no tiene empresa.")
    return company.id


def as_dict(record):
    return {"id": record.id, "description": record.description, "entity": record.entity or "",
            "category": record.category, "category_label": CATEGORY_LABELS.get(record.category, record.category),
            "amount": record.amount, "contract_date": record.contract_date, "evidence_type": record.evidence_type,
            "evidence_label": EVIDENCE_TYPES.get(record.evidence_type, "Otro")}


def validate(form):
    values = {key: (form.get(key) or "").strip() for key in ("description", "entity", "category", "evidence_type")}
    errors = {}
    if not 4 <= len(values["description"]) <= DESCRIPTION_MAX:
        errors["description"] = (f"Escriba la denominación del contrato tal como figura en el contrato u orden "
                                 f"(de 4 a {DESCRIPTION_MAX} caracteres).")
    elif not stems(values["description"]):
        errors["description"] = ("Describa qué vendió o prestó, no solo el tipo de contrato. Por ejemplo: "
                                 "«Instalación de sistema de videovigilancia con 40 cámaras IP».")
    if len(values["entity"]) > ENTITY_MAX:
        errors["entity"] = f"Máximo {ENTITY_MAX} caracteres."
    if values["category"] not in CATEGORY_LABELS:
        errors["category"] = "Elija si fue de bienes, servicios u obras."
    if values["evidence_type"] not in EVIDENCE_TYPES:
        errors["evidence_type"] = "Elija el documento que sustenta el contrato."
    raw = (form.get("amount") or "").strip()
    values["amount"] = raw
    if not re.fullmatch(r"[0-9]{1,14}([.,][0-9]{1,2})?", raw):
        errors["amount"] = "Escriba el monto en soles, sin separadores de miles y con hasta dos decimales."
    else:
        try:
            values["amount"] = Decimal(raw.replace(",", "."))
        except InvalidOperation:
            errors["amount"] = "Escriba el monto en soles."
    raw_date = (form.get("contract_date") or "").strip()
    values["contract_date"] = None
    if raw_date:
        try:
            values["contract_date"] = date.fromisoformat(raw_date)
            if values["contract_date"] > date.today():
                errors["contract_date"] = "La fecha del contrato no puede ser futura."
        except ValueError:
            values["contract_date"] = raw_date
            errors["contract_date"] = "Use una fecha válida (aaaa-mm-dd)."
    return values, errors


def list_records(factory, user_id):
    """Contratos de la empresa con sus sustentos: cada uno trae "documents" [{id, filename, kind, kind_label…}]."""
    Document = company_documents.CompanyDocument
    with factory() as db:
        company_id = _company_id(db, user_id)
        rows = db.scalars(select(CompanyExperience).where(CompanyExperience.company_id == company_id)
                          .order_by(CompanyExperience.contract_date.desc(), CompanyExperience.id.desc())).all()
        docs = db.execute(select(Document.id, Document.filename, Document.experience_id, Document.experience_kind,
                                 Document.size_bytes, Document.page_count, Document.uploaded_at)
                          .where(Document.company_id == company_id, Document.experience_id.is_not(None))
                          .order_by(Document.uploaded_at, Document.id)).all()
        by_record = {}
        for doc in docs:
            by_record.setdefault(doc.experience_id, []).append(
                {"id": doc.id, "filename": doc.filename, "kind": doc.experience_kind,
                 "kind_label": EVIDENCE_TYPES.get(doc.experience_kind or "", "Sustento"),
                 "size_bytes": doc.size_bytes, "page_count": doc.page_count, "uploaded_at": doc.uploaded_at})
        return [as_dict(r) | {"documents": by_record.get(r.id, [])} for r in rows]


def add_document(factory, user_id, record_id, kind, pdf):
    """Sube el sustento (PDF ya validado con company_documents.read_pdf) de un contrato de la empresa.

    Se guarda como documento de tipo «experiencia» enlazado al contrato. Si el mismo PDF ya estaba en
    Documentos de mi empresa como experiencia sin contrato (antes del 04/12/2026), se mueve a este contrato.
    Devuelve "added" o "moved".
    """
    if kind not in EVIDENCE_TYPES:
        raise ExperienceError("Elija qué documento está subiendo.")
    Document = company_documents.CompanyDocument
    with factory.begin() as db:
        company_id = _company_id(db, user_id)
        record = db.get(CompanyExperience, record_id)
        if record is None or record.company_id != company_id:
            raise ExperienceError("No se encontró el contrato.")
        existing = db.scalar(select(Document).where(Document.company_id == company_id, Document.sha256 == pdf["sha256"]))
        if existing is not None:
            if existing.document_type == "experiencia" and existing.experience_id is None and existing.staff_id is None:
                existing.experience_id, existing.experience_kind = record.id, kind
                return "moved"
            raise ExperienceError("Este PDF ya está guardado en su empresa"
                                  + (" como sustento de otro contrato." if existing.experience_id else "."))
    company_documents.add_document(
        factory, user_id,
        {"document_type": "experiencia", "valid_from": None, "expires_on": None, "license_kind": None, "license_name": None},
        pdf, experience={"experience_id": record_id, "experience_kind": kind})
    return "added"


def delete_document(factory, user_id, document_id):
    """Borra un sustento de experiencia de la propia empresa. False si no existe o no es un sustento."""
    doc = company_documents.get_document(factory, user_id, document_id)
    if doc is None or not doc.get("experience_id"):
        return False
    return company_documents.delete_document(factory, user_id, document_id)


def add_record(factory, user_id, values):
    with factory.begin() as db:
        company_id = _company_id(db, user_id)
        count = db.scalar(select(func.count()).select_from(CompanyExperience)
                          .where(CompanyExperience.company_id == company_id))
        if count >= MAX_RECORDS:
            raise ExperienceError(f"Puede registrar hasta {MAX_RECORDS} contratos.")
        record = CompanyExperience(company_id=company_id, description=values["description"], entity=values["entity"],
                                   category=values["category"], amount=values["amount"],
                                   contract_date=values["contract_date"], evidence_type=values["evidence_type"])
        db.add(record)
        db.flush()
        return record.id


def delete_record(factory, user_id, record_id):
    """Solo borra contratos de la propia empresa. Devuelve False si no existe o es de otra empresa."""
    with factory.begin() as db:
        company_id = _company_id(db, user_id)
        record = db.get(CompanyExperience, record_id)
        if record is None or record.company_id != company_id:
            return False
        # Sus sustentos se borran con él (no tienen sentido sin el contrato)
        Document = company_documents.CompanyDocument
        for doc in db.scalars(select(Document).where(Document.company_id == company_id,
                                                     Document.experience_id == record.id)).all():
            db.delete(doc)
        db.delete(record)
        return True


def totals(records):
    """Monto registrado por objeto: {"bienes": Decimal, ...} (solo los objetos con contratos)."""
    result = {}
    for record in records:
        result[record["category"]] = result.get(record["category"], Decimal("0")) + Decimal(record["amount"])
    return result