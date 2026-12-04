"""Asistente de postulación (HU-014): «¿a qué convocatorias puedo postular?».

Responde con datos reales y verificables, no con lo que el modelo recuerde:

1. `load_profile`: lee el perfil guardado (razón social, RUC, rubros, ventas, experiencia y
   personal) desde la base, nunca del mensaje; lee también los documentos de la empresa y el
   consorcio al que pertenece. Solo se pide lo que falta.
2. `resolve_rubros`: convierte el texto libre del perfil o de la consulta en familias UNSPSC
   del catálogo completo (`services.rubros.match`). No hay rubros escritos en el código.
3. `search_tenders`: convocatorias vigentes de esos rubros, con la etapa y el plazo abiertos.
4. `evaluate`: cruza perfil, documentos, consorcio, requisitos leídos de las bases y cronograma,
   y asigna un semáforo (verde, amarillo, rojo o «por verificar»).
5. `answer`: Gemini redacta la explicación, pero el sistema arma las fichas con los códigos,
   fechas y semáforos ya calculados y **valida** que el modelo no cite códigos que no existen.
   Si la validación falla, se responde con el texto determinista.

El semáforo nunca afirma que se cumple un requisito que no se pudo leer en las bases: eso queda
como «por verificar». La norma que se cita es la Ley N.° 32069 y el OECE (services/legal.py).
"""
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, TypedDict

from langgraph.graph import END, START, StateGraph

from services import data, eligibility, eligibility_store, eligibility_chat, assistant_profile, accounts, company_documents, consortia, experience, legal, llm, rubros, schedule, tenders

PROMPT_ANSWER = (Path(__file__).resolve().parent.parent / "prompts" / "assistant_answer.txt").read_text(encoding="utf-8")
PROMPT_NOTE = (Path(__file__).resolve().parent.parent / "prompts" / "assistant_note.txt").read_text(encoding="utf-8")
# Separa el resumen que se muestra en el chat del detalle que el widget abre en una ventana aparte.
DETAIL_MARKER = "\n<!--detalle-->\n"

MAX_TENDERS = 8
# Se evalúan más de las que se muestran para poder ordenar por semáforo («¿con cuál soy candidato?»,
# asesor, 19/11/2026): primero verde, luego amarillo y rojo.
MAX_EVALUATED = 20
SEMAPHORE_ORDER = {"verde": 0, "amarillo": 1, "gris": 2, "rojo": 3}
SOON_DAYS = 5
# Lo que la consulta dice ofrecer, solo para esta búsqueda (no cambia el perfil guardado).
QUERY_CATEGORY = {
    "obras": re.compile(r"\bobras?\b|\bejecut\w*\s+(?:de\s+)?obras?\b", re.IGNORECASE),
    "servicios": re.compile(r"\bservicios?\b|\bconsultor[ií]as?\b", re.IGNORECASE),
    "bienes": re.compile(r"\bbienes\b|\bproductos?\b", re.IGNORECASE),
}
RUC_RE = re.compile(r"(?<!\d)((?:10|15|17|20)\d{9})(?!\d)")
EXP_AMOUNT = re.compile(
    r"(?:experiencia|facturaci[oó]n|contratos?\s+similares)[^.]{0,260}?S\s*/\s*\.?\s*([\d][\d\s.,]*\d)",
    re.IGNORECASE | re.DOTALL)
OSINERGMIN = re.compile(r"osinergmin|registro\s+de\s+hidrocarburos", re.IGNORECASE)
EXPERIENCE_WORD = re.compile(r"experiencia|facturaci[oó]n|contratos?\s+similares", re.IGNORECASE)
QUERY_AMOUNT_BEFORE = re.compile(
    r"(\d[\d.,\s]*)\s*(mil|millones|millon)?\s*(?:(?:en|de)\s+)?(?:ventas|facturaci[oó]n|experiencia)", re.IGNORECASE)
QUERY_AMOUNT_AFTER = re.compile(
    r"(?:ventas|facturaci[oó]n|experiencia)[^\d]{0,30}(?:de|por|:)?\s*(?:S\s*/\s*\.?)?\s*"
    r"(\d[\d.,\s]*)\s*(mil|millones|millon)?", re.IGNORECASE)
DOCUMENT_INTENT = re.compile(
    r"document|constancia|vencid|qu[eé]\s+me\s+falta|me\s+faltan|faltan", re.IGNORECASE)
# 04/12/2026: si además pregunta por convocatorias («¿a cuáles puedo postular si me falta el RNP?»), se buscan
# las convocatorias y lo que falta va como advertencia; no se responde solo con el resumen de documentos.
TENDER_INTENT = re.compile(r"convocatori|licitaci|postul|concurso|subasta|proceso", re.IGNORECASE)
GREETING = re.compile(
    r"^\s*(hola|holi|buenas|buenos\s+d[ií]as|buenas\s+tardes|buenas\s+noches|hey|qu[eé]\s+tal|"
    r"gracias|ok|dale)\b[.!¡?\s]*$", re.IGNORECASE)

SEMAPHORES = {
    "verde": ("🟢", "Postulable con lo verificado"),
    "amarillo": ("🟡", "Viable con condiciones o en consorcio"),
    "rojo": ("🔴", "No recomendable por ahora"),
    "gris": ("⚪", "Por verificar en las bases"),
}
BASES_BLANK = {
    "pendiente": "las bases todavía no se han leído en la ingesta",
    "seccion_no_encontrada": "la sección de requisitos no se encontró en las bases",
    "no_legible": "las bases no tienen texto que se pueda leer",
    "error": "no se pudieron descargar las bases en la última actualización",
    "sin_bases": "la entidad todavía no publica las bases",
    None: "la convocatoria no tiene bases publicadas para leer",
}


class AssistantState(TypedDict, total=False):
    query: str
    context: Dict[str, Any]
    profile: Dict[str, Any]
    missing: List[str]
    documents: Dict[str, str]
    document_rows: List[Dict[str, Any]]
    consortium: Optional[Dict[str, Any]]
    rubros: List[Dict[str, Any]]
    rubro_source: str
    experience_terms: List[Dict[str, Any]]
    tenders: List[Any]
    evaluations: List[Dict[str, Any]]
    evaluated: int
    answer: str
    status: str
    db_reason: Optional[str]


# ---------------------------------------------------------------------------
# Utilidades
# ---------------------------------------------------------------------------
def _as_datetime(value):
    if value is None:
        return None
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if isinstance(value, date):
        return datetime(value.year, value.month, value.day, tzinfo=timezone.utc)
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value.strip()):
        # Fecha sin hora (cronograma de las bases): se ancla al mediodía UTC para que al pasarla
        # a hora de Lima siga siendo el mismo día.
        return datetime.combine(date.fromisoformat(value.strip()), time(12, 0), tzinfo=timezone.utc)
    try:
        parsed = datetime.fromisoformat(str(value))
    except ValueError:
        return None
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def _today(state):
    value = state["context"].get("today") or datetime.now(timezone.utc).date()
    return value.date() if isinstance(value, datetime) else value


def _decimal(value):
    try:
        return Decimal(str(value)) if value not in (None, "") else Decimal("0")
    except (InvalidOperation, ValueError):
        return Decimal("0")


def _pen(value):
    return f"S/ {float(value):,.2f}"


def _days_text(moment, today):
    days = (moment.date() - today).days
    if days < 0:
        return "ya venció"
    if days == 0:
        return "vence hoy"
    if days == 1:
        return "vence mañana"
    return f"vence en {days} días"


def _experience_required(blocks):
    """Mayor monto de experiencia/facturación exigido en los fragmentos de las bases, con su página."""
    found = []
    for block in blocks or []:
        text = block.get("text") or ""
        for match in EXP_AMOUNT.finditer(text):
            amount = consortia.parse_pen(match.group(1))
            if amount and amount > 0:
                found.append({"amount": amount, "page": block.get("page"),
                              "excerpt": " ".join(match.group(0).split())[:240]})
    return max(found, key=lambda item: item["amount"]) if found else None


def _mentions_osinergmin(blocks):
    for block in blocks or []:
        if OSINERGMIN.search(block.get("text") or ""):
            return True
    return False


def _documents_state(factory, user_id):
    """Estado de los documentos por tipo: current, expired, future o missing (sin contenido)."""
    inventory = company_documents.evaluation_inventory(factory, user_id)
    state = {}
    for kind, rows in inventory.items():
        if rows["available"]:
            state[kind] = "current"
        elif rows["expired"]:
            state[kind] = "expired"
        elif rows["future"]:
            state[kind] = "future"
        else:
            state[kind] = "missing"
    return state


def _consortium_state(factory, user_id, email):
    """El consorcio del usuario que más facturación similar aporta; None si no tiene."""
    try:
        overview = consortia.overview(factory, user_id, email)
    except Exception:                     # la evaluación no debe romperse por el consorcio
        return None
    best = None
    for row in list(overview.get("led") or []) + list(overview.get("joined") or []):
        detail = consortia.detail(factory, user_id, row["id"])
        if not detail:
            continue
        combined = consortia.combine(detail["members"])
        amount = _decimal(combined["totals"].get("similar_contracts_amount"))
        if best is None or amount > best["amount"]:
            best = {"id": row["id"], "name": row["name"], "amount": amount,
                    "members": len(detail["members"])}
    return best


def _profile_is_empty(profile):
    keys = ("business_activity", "rubros", "monthly_sales", "experience_years",
            "similar_contracts_amount", "specialized_staff")
    return not any(profile.get(key) not in (None, "", 0, Decimal("0")) for key in keys)


def _query_experience(query):
    """Monto de ventas/facturación que el usuario menciona en el chat, si lo menciona.

    Sirve para responder sin obligarlo a llenar el perfil: «tengo 3000 mil ventas en autos»
    aporta S/ 3,000,000 como experiencia declarada en esta conversación.
    """
    text = (query or "").lower()
    # El número de una convocatoria/proceso es una referencia, no facturación.
    text = re.sub(r"\b(convocatoria|proceso|c[oó]digo)\s*(?:n[.°º]?\s*)?\d{4,10}\b", r"\1", text)
    candidates = []
    for pattern in (
        QUERY_AMOUNT_BEFORE,
        QUERY_AMOUNT_AFTER,
    ):
        for match in pattern.finditer(text):
            amount = consortia.parse_pen(match.group(1))
            if not amount:
                continue
            unit = (match.group(2) or "").strip()
            if unit.startswith("mil"):
                amount *= 1000
            elif unit.startswith("millon"):
                amount *= 1_000_000
            if amount > 0:
                candidates.append(amount)
    return max(candidates) if candidates else None


def _rnp_declared(query):
    """True/False si el mensaje afirma tener o no tener RNP; None si no dice nada."""
    text = (query or "").lower()
    if re.search(r"no\s+tengo\s+rnp|sin\s+rnp|no\s+cuento\s+con\s+rnp|no\s+estoy\s+inscrit", text):
        return False
    if re.search(r"tengo\s+rnp|con\s+rnp|rnp\s+vigente|inscrit[oa]\s+en\s+el\s+rnp", text):
        return True
    return None


# ---------------------------------------------------------------------------
# Nodos del grafo
# ---------------------------------------------------------------------------
def load_profile_node(state: AssistantState) -> dict:
    """Perfil guardado, documentos y consorcio. Nada de esto bloquea la respuesta."""
    context = state["context"]
    profile = accounts.get_profile(context["factory"], context["user_id"])
    match = RUC_RE.search(state.get("query") or "")
    if match and not profile.get("ruc"):
        # Si escribe su RUC, se guarda como dato opcional; no se pide para responder.
        if accounts.save_ruc(context["factory"], context["user_id"], match.group(1)):
            profile["ruc"] = match.group(1)
    return {
        "profile": profile,
        "missing": [],
        "documents": _documents_state(context["factory"], context["user_id"]),
        "document_rows": company_documents.list_documents(context["factory"], context["user_id"]),
        "consortium": _consortium_state(context["factory"], context["user_id"], context.get("email")),
        # Taller S14: palabras clave y contratos de Mi experiencia; deciden qué convocatorias se proponen
        "experience_terms": experience.search_terms(profile.get("search_keywords"),
                                                    experience.list_records(context["factory"], context["user_id"])),
    }


def resolve_rubros_node(state: AssistantState) -> dict:
    """Rubros del catálogo que corresponden a la consulta o al perfil.
    
    Se prioriza lo que el usuario escribe en el mensaje actual ('query') antes que
    lo que esté guardado en el perfil, para que si un usuario con perfil de 'calzado'
    pregunta por 'cemento', el bot busque convocatorias de cemento y no de calzado.
    """
    profile, context = state["profile"], state["context"]
    try:
        names_map = tenders.rubro_names()
    except tenders.TendersUnavailable:
        names_map = {}
    found: List[dict] = []
    seen = set()

    # 1. Primero se evalúa la consulta actual del usuario
    query_text = state.get("query") or ""
    for item in rubros.match(query_text, names_map):
        if item["code"] not in seen:
            seen.add(item["code"])
            found.append(item)

    source = "query" if found else ""
    # 2. Si la consulta actual no especificó un rubro, se usan los del perfil guardado
    if not found:
        for text in (profile.get("rubros"), profile.get("business_activity")):
            for item in rubros.match(text or "", names_map):
                if item["code"] not in seen:
                    seen.add(item["code"])
                    found.append(item)

    # 3. Rubro resuelto en un turno anterior de la misma conversación
    if not found:
        for item in context.get("remembered_rubros") or []:
            code = str(item.get("code") or "")
            if code in names_map and code not in seen:
                seen.add(code)
                found.append({"code": code, "name": rubros.clean_name(code, names_map[code]), "score": 0.0})
    source = source or ("profile" if found else "")
    return {"rubros": found, "rubro_source": source, "status": "rubros_ready" if found else "need_rubro"}


def query_categories(query):
    """Categorías que la consulta menciona («ejecuto obras», «vendo bienes»), en el orden bienes, servicios, obras."""
    return [name for name in ("bienes", "servicios", "obras") if QUERY_CATEGORY[name].search(query or "")]


def wanted_categories(state):
    """Lo que dice la consulta manda; si no dice nada, lo que declara el perfil; si tampoco, todas."""
    return query_categories(state.get("query")) or list((state.get("profile") or {}).get("categories") or [])


def _direct_reply(query):
    """Saludo o pregunta solo de documentos: se responden sin buscar ni evaluar convocatorias.

    04/12/2026: antes, un «Hola» buscaba y evaluaba todas las vigentes (unos 17 viajes a la base de
    convocatorias) para luego no usarlas; en la prueba con Neon el saludo tardó 26 s.
    """
    query = query or ""
    if GREETING.match(query):
        return True
    return bool(DOCUMENT_INTENT.search(query) and not TENDER_INTENT.search(query) and not eligibility_chat._code(query))


def route_after_profile(state: AssistantState) -> str:
    if _direct_reply(state.get("query")):
        return "direct"
    if state.get("status") == "need_rubro" and not eligibility_chat._code(state.get("query", "")):
        # Sin rubro reconocido, pero con experiencia, palabras clave o categorías declaradas: se busca igual.
        if state.get("experience_terms") or wanted_categories(state):
            return "search"
        return "need_rubro"
    return "search"


def search_tenders_node(state: AssistantState) -> dict:
    """Convocatorias vigentes de lo que la empresa vende, sin buena pro y con plazo no vencido.

    Taller S14 (04/12/2026, pedido del experto): si la empresa registró contratos en Mi experiencia o palabras
    clave, se proponen las convocatorias parecidas a ellos y el rubro del perfil no filtra. Si el usuario
    nombra en su mensaje un rubro concreto («licitaciones de acero»), manda lo que pidió.
    """
    selected_code = eligibility_chat._code(state.get("query", ""))
    terms = [] if state.get("rubro_source") == "query" else list(state.get("experience_terms") or [])
    codes = set() if terms else {item["code"] for item in state.get("rubros") or []}
    scores = {}
    today = _today(state)
    try:
        available = tenders.open_tenders()
    except tenders.TendersUnavailable as error:
        # Sin base configurada o sin conexión: se responde con un aviso, no con un error 503.
        return {"status": "db_unavailable", "tenders": [], "db_reason": str(error)}

    categories = set(wanted_categories(state))
    candidates = []
    for tender in available:
        if tender.stage == schedule.BUENA_PRO:
            continue
        if selected_code and str(tender.code) != selected_code:
            continue
        if not selected_code and categories and tender.category not in categories:
            continue
        if not selected_code and codes and not (codes & set(tender.rubros or [])):
            continue
        if not selected_code and terms:
            found = experience.best_match(tender, terms)
            if not found:
                continue
            scores[id(tender)] = found["score"]
        deadline = _as_datetime(tender.deadline_at)
        # Solo se descarta si hay una fecha límite explícita y es estrictamente anterior a hoy
        if deadline and deadline.date() < today:
            continue
        candidates.append(tender)
    candidates.sort(key=lambda tender: _as_datetime(tender.published_at) or datetime.min.replace(tzinfo=timezone.utc),
                    reverse=True)
    if scores:      # con experiencia: primero las que más se parecen a lo que la empresa ya vendió
        candidates.sort(key=lambda tender: -scores.get(id(tender), 0))
    selected = candidates[:MAX_EVALUATED]
    return {"tenders": selected, "status": "tenders_ready" if selected else "no_tenders"}


def _deadlines(tender, today):
    """Próximo hito con fecha del cronograma, del plazo de consultas o de la API."""
    events = []
    if tender.enquiry_end:
        events.append({"label": "Consultas y observaciones", "date": _as_datetime(tender.enquiry_end)})
    for event in tender.schedule or []:
        moment = _as_datetime(event.get("start"))
        if moment:
            events.append({"label": event.get("name") or "Etapa del cronograma", "date": moment})
    if tender.deadline_at:
        events.append({"label": "Presentación de ofertas", "date": _as_datetime(tender.deadline_at)})
    upcoming = sorted((event for event in events if event["date"] and event["date"].date() >= today),
                      key=lambda event: event["date"])
    nxt = upcoming[0] if upcoming else None
    days = (nxt["date"].date() - today).days if nxt else None
    return {"next": nxt, "days": days, "soon": bool(days is not None and days <= SOON_DAYS),
            "has_dates": bool(events)}


def _bases_reason(reqs):
    status = (reqs or {}).get("status")
    return f"No se pudieron verificar los requisitos: {BASES_BLANK.get(status, 'las bases no están disponibles')}."


def _evaluate_tender(tender, reqs, state, today):
    """Semáforo de una convocatoria. Solo afirma lo que se puede verificar."""
    assessment = state["assessments"][str(tender.code)]
    semaphore = assessment["color"]
    reasons = [assessment["reason"]]
    reasons.append(f"**Empresa:** {assessment['company']['name']} · **RUC:** {assessment['company']['ruc'] or 'Pendiente en Mi empresa'}.")
    if assessment["amount"] is not None:
        reasons.append(f"**Monto:** {_pen(assessment['amount'])} ({assessment['amount_source']}).")
    if assessment["guarantee"]["amount"] is not None:
        reasons.append(f"**Garantía orientativa de fiel cumplimiento:** {_pen(assessment['guarantee']['amount'])}.")
    for check in assessment["checks"]:
        where = f" (bases, página {check['page']})" if check.get("page") else ""
        reason = f"**{check['label']}**{where}: {check['reason']}"
        reasons.append(reason)
        if check.get("text"):
            reasons.append("Texto de las bases: " + check["text"][:350].replace("\n", " "))
    reasons.append(f"Documentos evaluados al **{assessment['on_date']}**: {assessment['date_basis']}.")
    bases_read = bool(reqs and reqs.get("available"))
    requirement = _experience_required(reqs["blocks"]) if bases_read else None
    needs_osinergmin = _mentions_osinergmin(reqs["blocks"]) if bases_read else False

    deadlines = _deadlines(tender, today)
    schedule_lines = []
    for event in tender.schedule or []:
        start = _as_datetime(event.get("start"))
        if not start:
            continue
        label = event.get("name") or "Etapa del cronograma"
        text = f"{label}: {schedule.day_text(start)}"
        end = _as_datetime(event.get("end"))
        if end and end.date() != start.date():
            text += f"–{schedule.day_text(end)}"
        schedule_lines.append(text)
    stage_label = schedule.STAGE_NAMES.get(tender.stage) or "Sin bases publicadas"
    if deadlines["next"]:
        deadline_text = (f"{deadlines['next']['label']}: "
                         f"{schedule.day_text(deadlines['next']['date'])} ({_days_text(deadlines['next']['date'], today)})")
    else:
        deadline_text = "Sin fecha publicada en las bases ni en la API"

    # El título de la API suele ser la nomenclatura del proceso; la descripción sí dice qué se compra.
    description = " ".join((tender.description or "").split())
    title = description if len(description) >= 25 else " ".join((tender.title or "").split())
    if not title:
        title = "Convocatoria sin título"

    return {
        "code": str(tender.code or ""),
        "title": title,
        "process": tender.title,
        "entity": tender.entity or "Entidad no publicada",
        "department": tender.department,
        "method": tender.method,
        "category": tender.category,
        "stage": tender.stage,
        "stage_label": stage_label,
        "deadline_text": deadline_text,
        "deadline_soon": deadlines["soon"],
        "deadline_days": deadlines["days"],
        "schedule_lines": schedule_lines[:6],
        "semaphore": semaphore,
        "semaphore_icon": SEMAPHORES[semaphore][0],
        "semaphore_label": assessment["label"],
        "assessment": assessment,
        "reasons": reasons,
        "bases_read": bases_read,
        "bases_status": (reqs or {}).get("status"),
        "experience_required": float(requirement["amount"]) if requirement else None,
        "experience_page": requirement["page"] if requirement else None,
        "requires_osinergmin": needs_osinergmin,
    }


def evaluate_node(state: AssistantState) -> dict:
    today = _today(state)
    context = state["context"]
    codes = [str(tender.code) for tender in state.get("tenders") or []]
    if not codes:
        return {"evaluations": []}
    declaration = _rnp_declared(state.get("query"))
    if declaration is not None:
        inputs = eligibility_store.load_inputs(context["factory"], context["user_id"], codes)
        for code in codes:
            values = inputs.get(code, {})
            values["rnp"] = "yes" if declaration else "no"
            eligibility_store.save_inputs(context["factory"], context["user_id"], code, values)
    assessments = eligibility.evaluate_many(context["factory"], context["user_id"], codes, today=today)
    updated = dict(state, assessments=assessments)
    # 04/12/2026: los requisitos de todas en un solo viaje (antes, una sesión y dos consultas por convocatoria)
    try:
        all_reqs = tenders.requirements_many([code for code in codes if code in assessments])
    except tenders.TendersUnavailable:
        all_reqs = {}
    evaluations = []
    for tender in state.get("tenders") or []:
        if str(tender.code) not in assessments:
            continue
        evaluations.append(_evaluate_tender(tender, all_reqs.get(str(tender.code)), updated, today))
    # «¿Con cuál de todas soy candidata?»: primero las verdes; dentro de cada color, el orden de publicación.
    evaluations.sort(key=lambda item: SEMAPHORE_ORDER.get(item["semaphore"], 9))
    return {"evaluations": evaluations[:MAX_TENDERS], "evaluated": len(evaluations)}


# ---------------------------------------------------------------------------
# Respuesta
# ---------------------------------------------------------------------------
def _company_facts(state):
    profile = state["profile"]
    return {
        "razon_social": profile.get("company_name"),
        "ruc": profile.get("ruc") or "no registrado",
        "rubros_declarados": profile.get("rubros") or None,
        "giro": profile.get("business_activity") or None,
        "ventas_mensuales": float(_decimal(profile.get("monthly_sales"))),
        "experiencia_anios": profile.get("experience_years"),
        "monto_facturado_similar": float(_decimal(profile.get("similar_contracts_amount"))),
        "personal_declarado": profile.get("specialized_staff") or None,
        "documentos": state.get("documents") or {},
        "consorcio": ({"nombre": state["consortium"]["name"],
                       "monto_facturado": float(state["consortium"]["amount"]),
                       "integrantes": state["consortium"]["members"]}
                      if state.get("consortium") else None),
    }


def _facts(state, evaluations):
    return {
        # 04/12/2026: el total va explícito; en una prueba real Gemini escribió «7 convocatorias» con 8 en pantalla
        "total_convocatorias": len(evaluations),
        "empresa": _company_facts(state),
        "rubros": [{"codigo": item["code"], "nombre": item["name"]} for item in state.get("rubros") or []],
        "convocatorias": [
            {key: value for key, value in evaluation.items()
             if key not in ("semaphore_icon", "reasons", "assessment")} | {"motivos": evaluation["reasons"]}
            for evaluation in evaluations
        ],
    }


def _allowed_numbers(facts):
    """Números que el modelo puede escribir: códigos de convocatoria, montos y años del marco legal."""
    allowed = set()
    for convocatoria in facts["convocatorias"]:
        allowed.add(str(convocatoria["code"]))
        if convocatoria.get("experience_required"):
            allowed.add(str(int(convocatoria["experience_required"])))
    empresa = facts["empresa"]
    for key in ("monto_facturado_similar", "ventas_mensuales"):
        allowed.add(str(int(empresa.get(key) or 0)))
    if empresa.get("consorcio"):
        allowed.add(str(int(empresa["consorcio"]["monto_facturado"])))
    allowed.update({"32069", "009", "2025", "2026", "2024", "1", "5", "10", "11", "15", "17", "20"})
    return allowed


def _valid_payload(payload, codes, facts):
    """Acepta la redacción del modelo solo si cita convocatorias de la lista y no inventa códigos."""
    if not isinstance(payload, dict):
        return None
    items = []
    for item in payload.get("items") or []:
        if not isinstance(item, dict):
            continue
        code = str(item.get("codigo") or item.get("code") or "").strip()
        text = str(item.get("texto") or item.get("text") or "").strip()
        if code in codes and text and code not in {row["code"] for row in items}:
            items.append({"code": code, "text": text[:900]})
    if not items:
        return None
    intro = str(payload.get("intro") or "").strip()[:1200]
    cierre = str(payload.get("cierre") or "").strip()[:600]
    blob = " ".join([intro, cierre] + [row["text"] for row in items])
    invented = set(re.findall(r"(?<!\d)(\d{5,8})(?!\d)", blob)) - _allowed_numbers(facts)
    if invented:
        return None
    # Una introducción o cierre que cuenta mal las convocatorias se descarta: se usa la frase determinista
    total = len(facts.get("convocatorias") or [])
    if _wrong_count(intro, total):
        intro = ""
    if _wrong_count(cierre, total):
        cierre = ""
    return {"intro": intro, "items": items, "cierre": cierre}


NUMBER_WORDS = {"una": 1, "un": 1, "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5, "seis": 6, "siete": 7,
                "ocho": 8, "nueve": 9, "diez": 10, "once": 11, "doce": 12}
COUNT = re.compile(r"\b(\d{1,3}|" + "|".join(NUMBER_WORDS) + r")\s+(?:\w+\s+){0,2}?convocatorias?\b", re.IGNORECASE)


def _wrong_count(text, total):
    """True si el texto dice «N convocatorias» con un N distinto del que se muestra."""
    for match in COUNT.finditer(text or ""):
        word = match.group(1).lower()
        number = int(word) if word.isdigit() else NUMBER_WORDS[word]
        if number != total:
            return True
    return False


def _gemini_answer(state, evaluations):
    """Redacción de Gemini sobre los hechos ya calculados. None si falla o inventa."""
    facts = _facts(state, evaluations)
    prompt = PROMPT_ANSWER.replace("{{DATOS}}", json.dumps(facts, ensure_ascii=False, default=str))
    try:
        payload = state["context"]["call_model"](prompt)
    except Exception:                     # cuota, red o JSON inválido: se usa el texto determinista
        return None
    return _valid_payload(payload, {item["code"] for item in evaluations}, facts)


def _rnp_warning(state):
    """Advertencia si no se subió el RNP o no está vigente (04/12/2026, pedido del equipo).

    No subir la constancia del RNP no impide consultar: el asistente igual muestra y evalúa las
    convocatorias. Solo se avisa, porque para presentar la oferta sí se necesita la inscripción vigente.
    """
    status = (state.get("documents") or {}).get("rnp", "missing")
    if status == "current":
        return ""
    what = {"expired": "Su constancia del RNP cargada en Documentos de mi empresa está **vencida**",
            "future": "Su constancia del RNP cargada en Documentos de mi empresa **aún no está vigente**"}.get(
        status, "No ha subido su constancia del RNP en Documentos de mi empresa")
    return (f"> ⚠️ **Advertencia:** {what}. Igual le muestro las convocatorias a las que puede postular; "
            "para presentar una oferta necesitará su inscripción vigente en el RNP. "
            "[Subir el RNP](/documentos)")


def _render(state, evaluations, payload):
    lines = []
    warning = _rnp_warning(state)
    if warning:
        lines.append(warning)
        lines.append("")
    if payload and payload.get("intro"):
        lines.append(payload["intro"])
    else:
        n = len(evaluations)
        plural = "s" if n != 1 else ""
        verb = "coinciden" if n != 1 else "coincide"
        evaluated = state.get("evaluated") or n
        scope = ", ".join(wanted_categories(state)) or "bienes, servicios y obras"
        lines.append(f"Revisé las convocatorias vigentes del OECE de **{scope}** para su perfil y evalué "
                     f"**{evaluated}**. Le muestro {n} convocatoria{plural} que {verb} con lo que ofrece, "
                     f"primero aquellas en las que es candidata por sí sola:")
    lines.append("")
    missing = _profile_questions(state)
    if missing:
        lines.append(missing)
        lines.append("")
    by_code = {row["code"]: row["text"] for row in (payload or {}).get("items", [])}
    counts = {key: sum(1 for item in evaluations if item["semaphore"] == key)
              for key in ("verde", "amarillo", "gris", "rojo")}
    if evaluations:
        lines.append(f"**Resumen:** {counts['verde']} cumple(n) por sí sola, "
                     f"{counts['amarillo']} requiere(n) atención, "
                     + (f"{counts['gris']} por verificar en las bases, " if counts["gris"] else "")
                     + f"{counts['rojo']} no cumple(n) ni en consorcio.")
        lines.append("")
        lines.append("Marco: **Ley N.° 32069** y **OECE**. El detalle de cada convocatoria está "
                     "en el botón «Ver detalle».")
        lines.append(DETAIL_MARKER)
    for evaluation in evaluations:
        icon = evaluation["semaphore_icon"]
        lines.append(f"#### {icon} Proceso {evaluation['code']}")
        lines.append(f"**{evaluation['title']}**")
        lines.append("")
        lines.append(f"- **Entidad:** {evaluation['entity']}"
                     + (f" ({evaluation['department']})" if evaluation.get("department") else ""))
        if evaluation.get("method"):
            lines.append(f"- **Procedimiento:** {evaluation['method']}")
        lines.append(f"- **Etapa:** {evaluation['stage_label']}")
        lines.append(f"- **Plazo:** {evaluation['deadline_text']}")
        if evaluation.get("schedule_lines"):
            lines.append(f"- **Cronograma:** {' · '.join(evaluation['schedule_lines'])}")
        elif evaluation.get("bases_status") == "sin_bases":
            lines.append("- **Cronograma:** la entidad aún no publica las bases con su cronograma")
        else:
            lines.append("- **Cronograma:** las bases no publican las fechas; revíselas en el SEACE")
        if evaluation["deadline_soon"]:
            lines.append(f"- **Aviso:** el plazo está por vencer; prepare su oferta o sus consultas.")
        lines.append(f"- **Semáforo:** {evaluation['semaphore_label']}")
        for reason in evaluation["reasons"]:
            lines.append(f"- {reason}")
        lines.append(f"- [Ver ficha, bases y cronograma](/convocatorias/{evaluation['code']})")
        if by_code.get(evaluation["code"]):
            lines.append("")
            lines.append(by_code[evaluation["code"]])
        lines.append("")
    if payload and payload.get("cierre"):
        lines.append(payload["cierre"])
    return "\n".join(lines)


def _profile_questions(state):
    """Lo que el asesor pidió que el asistente pregunte (19/11/2026), si el perfil no lo dice."""
    profile = state.get("profile") or {}
    asks = []
    if not profile.get("supplier_type"):
        asks.append("si postula como **empresa** o como **persona natural** (especialista)")
    if not profile.get("categories") and not query_categories(state.get("query")):
        asks.append("si ofrece **bienes**, **servicios** u **obras**")
    if not asks:
        return ""
    consortium = " Si va a postular con otras empresas, forme el grupo en [Consorcios](/consorcio)." if not state.get("consortium") else ""
    return ("Para afinar la búsqueda, indíqueme " + " y ".join(asks)
            + ", o complételo en [Mi empresa](/perfil)." + consortium)


def _with_legal(text):
    """Cierra toda respuesta con la norma vigente y las fuentes oficiales."""
    sources = "\n".join(f"- [{item['label']}]({item['url']})" for item in legal.sources())
    return f"{text}\n\n---\n{legal.CLOSING}\n\n{sources}"


def _polish(state, text):
    """Gemini reescribe un aviso ya calculado. Si falla o inventa cifras, se usa el original."""
    if not text:
        return text
    facts = {"empresa": _company_facts(state),
             "rubros": [{"codigo": item["code"], "nombre": item["name"]} for item in state.get("rubros") or []],
             "estado": state.get("status")}
    prompt = (PROMPT_NOTE
              .replace("{{DATOS}}", json.dumps(facts, ensure_ascii=False, default=str))
              .replace("{{AVISO}}", text))
    try:
        payload = state["context"]["call_model"](prompt)
    except Exception:                     # sin clave, cuota o JSON inválido
        return text
    candidate = str(payload.get("respuesta") or "").strip() if isinstance(payload, dict) else ""
    if not candidate or len(candidate) > 1200:
        return text
    # No se acepta una reescritura que introduzca códigos o montos que no estaban.
    allowed = re.findall(r"(?<!\d)\d{1,4}(?!\d)", text)
    if set(re.findall(r"(?<!\d)(\d{5,8})(?!\d)", candidate)) - set(allowed) - {"32069", "009", "2025", "2026"}:
        return text
    return candidate


def _greeting_answer(state):
    name = (state.get("profile") or {}).get("company_name")
    return ("### Hola" + (f", {name}" if name else "") + "\n\n"
            "Soy el asistente de postulación de LicitaFácil. Reviso el perfil de su empresa, sus "
            "documentos y las convocatorias vigentes del OECE para decirle a cuáles puede postular "
            "sin que lo rechacen.\n\n"
            "Para empezar, cuénteme **qué ofrece su empresa**: bienes (por ejemplo «diésel y gasolina»), "
            "servicios (por ejemplo «mantenimiento de redes») u obras (por ejemplo «construcción de "
            "pistas»), y si postula como empresa o como persona natural. También puede completarlo en "
            "[Mi empresa](/perfil).")


def _rubro_answer(state):
    profile = state["profile"]
    declared = (profile.get("rubros") or profile.get("business_activity") or "").strip()
    lines = ["### Necesito saber qué ofrece su empresa", ""]
    if declared:
        lines.append(f"En su perfil figura «{declared}», pero no encontré un rubro del catálogo del OECE "
                     f"que coincida con ese texto.")
    else:
        lines.append("Su perfil todavía no indica qué bienes, servicios u obras ofrece, y sin eso no puedo buscar convocatorias.")
    lines += ["", "Escríbame lo principal que ofrece (por ejemplo «diésel y gasolina», «mantenimiento de redes» "
                  "o «ejecuto obras de saneamiento») y lo busco en el catálogo completo; o marque en "
                  "[Mi empresa](/perfil) si ofrece bienes, servicios u obras."]
    return "\n".join(lines)


def _no_tenders_answer(state):
    names = ", ".join(f"**{item['name']}** ({item['code']})" for item in state.get("rubros") or []) \
        or ("**" + ", ".join(wanted_categories(state)) + "**")
    return ("### No hay convocatorias vigentes para esos rubros\n\n"
            f"El OECE no publica hoy convocatorias vigentes de {names} que cumplan el filtro "
            f"(etapa abierta y plazo no vencido).\n\n"
            "- Revise el [listado completo de convocatorias](/convocatorias) por si cambió el rubro.\n"
            "- Si su rubro aún no se descarga, [solicítelo en el catálogo](/rubros).\n"
            "- Mientras tanto, puede revisar el [panorama del mercado](/panorama) para ver quién compra "
            "ese bien y a qué precios.")


def _documents_answer(state):
    """Resumen de los documentos de la empresa: cuáles están vigentes, vencidos o faltan."""
    rows = state.get("document_rows") or []
    documents = state.get("documents") or {}
    labels = {"rnp": "RNP", "experiencia": "Sustentos de experiencia", "personal": "Personal", "habilitacion": "Habilitaciones",
              "otro": "Otros"}
    lines = ["### Los documentos de su empresa", ""]
    pending = []
    for kind, label in labels.items():
        status = documents.get(kind, "missing")
        current = next((row for row in rows if row["document_type"] == kind and row["state"] == status), None)
        if status == "current":
            if current and current.get("expires_on"):
                lines.append(f"- **{label}:** vigente hasta el {schedule.day_text(current['expires_on'])}.")
            else:
                lines.append(f"- **{label}:** cargado, sin vencimiento declarado.")
        elif status == "expired":
            until = schedule.day_text(current["expires_on"]) if current and current.get("expires_on") else "una fecha anterior"
            lines.append(f"- **{label}:** **vencido** el {until}. Vuelva a cargarlo.")
            pending.append(label)
        elif status == "future":
            lines.append(f"- **{label}:** cargado, pero todavía no está vigente según la fecha declarada.")
        elif kind == "habilitacion":
            # No todas las empresas las necesitan: solo si sus convocatorias las piden (24/11/2026)
            lines.append(f"- **{label}:** ninguna cargada. Súbalas si las convocatorias que le interesan las piden.")
        else:
            lines.append(f"- **{label}:** no cargado.")
            pending.append(label)
    lines.append("")
    if pending:
        lines.append(f"Le falta cargar o renovar: **{', '.join(pending)}**. Puede seguir consultando convocatorias: "
                     "se las muestro igual y le aviso lo que falta. Para presentar una oferta sí necesitará su RNP "
                     "vigente y el sustento de su experiencia.")
    else:
        lines.append("No le falta ningún documento de los que el sistema controla. Recuerde revisar también "
                     "los requisitos específicos de cada convocatoria.")
    lines.append("")
    lines.append("Actualícelos en [Documentos de mi empresa](/documentos); los sustentos de cada contrato, en "
                 "[Mi experiencia](/perfil/experiencia).")
    return "\n".join(lines)


def _db_answer(state):
    """Aviso honesto cuando la base de convocatorias no está configurada o no responde."""
    if (state.get("db_reason") or "") == "sin_configurar":
        return ("### Falta conectar la base de convocatorias\n\n"
                "Este servidor todavía no tiene configurada la base de convocatorias del OECE "
                "(`DATABASE_URL`), así que no puedo buscar procesos vigentes ni evaluar sus bases. "
                "No voy a inventar convocatorias.\n\n"
                "- Para habilitarlo, configure `DATABASE_URL` y ejecute la ingesta (`python ingest_job.py`).\n"
                "- Mientras tanto, puede revisar el [panorama del mercado](/panorama) con las "
                "adjudicaciones históricas.\n"
                "- [Ver el estado de los datos](/convocatorias/estado)")
    return ("### No puedo consultar las convocatorias ahora\n\n"
            "La base de convocatorias del OECE no respondió en este momento. No voy a inventar "
            "convocatorias: vuelva a intentarlo en unos minutos.\n\n"
            "- [Ver el estado de los datos](/convocatorias/estado)\n"
            "- [Revisar convocatorias vigentes](/convocatorias)")


def answer_node(state: AssistantState) -> dict:
    status = state.get("status")
    query = state.get("query") or ""
    if DOCUMENT_INTENT.search(query) and not TENDER_INTENT.search(query) and not eligibility_chat._code(query):
        return {"answer": _with_legal(_polish(state, _documents_answer(state))), "status": "documents"}
    if GREETING.match(query):
        return {"answer": _with_legal(_polish(state, _greeting_answer(state))), "status": "greeting"}
    if status == "db_unavailable":
        return {"answer": _with_legal(_polish(state, _db_answer(state))), "status": "db_unavailable"}
    if status == "need_rubro":
        return {"answer": _with_legal(_polish(state, _rubro_answer(state))), "status": "need_rubro"}
    if status == "no_tenders":
        return {"answer": _with_legal(_no_tenders_answer(state)), "status": "no_tenders"}

    evaluations = state.get("evaluations") or []
    payload = _gemini_answer(state, evaluations)
    return {"answer": _with_legal(_render(state, evaluations, payload)), "status": "answered"}


# ---------------------------------------------------------------------------
# Grafo
# ---------------------------------------------------------------------------
def build_assistant_graph():
    graph = StateGraph(AssistantState)
    graph.add_node("load_profile", load_profile_node)
    graph.add_node("resolve_rubros", resolve_rubros_node)
    graph.add_node("search_tenders", search_tenders_node)
    graph.add_node("evaluate", evaluate_node)
    graph.add_node("answer", answer_node)

    graph.add_edge(START, "load_profile")
    graph.add_edge("load_profile", "resolve_rubros")
    graph.add_conditional_edges(
        "resolve_rubros", route_after_profile,
        {"need_rubro": "answer", "direct": "answer", "search": "search_tenders"})
    graph.add_edge("search_tenders", "evaluate")
    graph.add_edge("evaluate", "answer")
    graph.add_edge("answer", END)
    return graph.compile(name="Assistant: Tender Qualification")


ASSISTANT_GRAPH = build_assistant_graph()


def ask_assistant(query, user_id=None, factory=None, email=None, history=None, remembered_rubros=None, profile=None,
                  today=None, call_model=None):
    """Punto de entrada del asistente.

    query: texto del usuario. user_id y factory: la cuenta autenticada y su base de cuentas.
    email: para resolver las invitaciones y los consorcios de la empresa.
    remembered_rubros: rubros resueltos en turnos anteriores (los guarda la sesión de Flask).
    today y call_model: puntos de inyección para las pruebas.
    """
    query = (query or "").strip()
    if not query:
        return {"response": "", "status": "empty", "rubros": [], "missing": []}
    if assistant_profile.check_profile_node({"query": query, "profile": profile or {}}).get("status") == "general_guidance":
        return {"response": assistant_profile.preparation_guide_node({})["response"],
                "status": "general_guidance", "rubros": [], "profile": profile or {}, "evaluations": []}
    company = accounts.get_profile(factory, user_id)
    declared_amount = _query_experience(query)
    if declared_amount is not None and company.get("similar_contracts_amount") is not None and declared_amount != company["similar_contracts_amount"]:
        return {"response": "La experiencia de la consulta difiere de la guardada en **Mi empresa**. Actualice allí el monto facturado en contratos similares antes de evaluar; el chat no sustituye silenciosamente el perfil.",
                "status": "profile_conflict", "rubros": [], "profile": company, "evaluations": []}
    state: AssistantState = {
        "query": query,
        "context": {
            "factory": factory,
            "user_id": user_id,
            "email": email,
            "today": today or datetime.now(timezone.utc),
            "remembered_rubros": remembered_rubros or [],
            "call_model": call_model or llm.generate_json,
        },
        "status": "start",
    }
    result = ASSISTANT_GRAPH.invoke(state)
    return {
        "response": result.get("answer", ""),
        "status": result.get("status", "answered"),
        "rubros": [{"code": item["code"], "name": item["name"]} for item in result.get("rubros") or []],
        "missing": result.get("missing") or [],
        "profile": result.get("profile") or {},
        "detail_count": len(result.get("evaluations") or []),
        "evaluations": result.get("evaluations") or [],
    }