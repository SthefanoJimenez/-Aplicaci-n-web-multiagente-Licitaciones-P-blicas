"""Qué bases leer primero: las de las convocatorias que les sirven a las empresas registradas (04/12/2026).

La lectura de bases está limitada por costo (RAG_MAX_BASES_PER_RUN, OCR con Gemini o tesseract). Con más de
3000 convocatorias vigentes sin leer y 25 lecturas por ejecución, leer «las más recientes» dejaba en gris
casi todo lo que los usuarios consultaban. Ahora van primero las convocatorias parecidas a lo que alguna
empresa registrada vende (sus contratos de Mi experiencia y sus palabras clave) o de sus rubros, y entre
ellas las que cierran antes. El resto sigue el orden de siempre.

Usa las mismas reglas que «Solo a las que puedo postular» (services/matching.py y services/experience.py),
para que lo que se lee primero sea lo que la empresa ve. Solo lee la base de cuentas; no escribe nada.
"""
from sqlalchemy import select

from services import accounts, db, experience, matching, rag


def company_interests(accounts_factory, names_map=None):
    """Por cada empresa con algo declarado: {"scope": company_scope, "terms": términos de experiencia y palabras}.

    Las empresas sin experiencia, palabras clave ni rubros no se incluyen: no deben adelantar todo.
    """
    with accounts_factory() as session:
        user_ids = list(session.scalars(select(accounts.Company.user_id)))
    interests = []
    for user_id in user_ids:
        profile = accounts.get_profile(accounts_factory, user_id)
        if not profile:
            continue
        records = experience.list_records(accounts_factory, user_id)
        terms = experience.search_terms(profile.get("search_keywords"), records)
        scope = matching.company_scope(profile, names_map or {})
        if terms or scope["rubros"]:
            interests.append({"scope": scope, "terms": terms})
    return interests


def is_wanted(tender, interests):
    """True si la convocatoria le interesa a alguna empresa: su categoría y su experiencia, palabras o rubros."""
    for interest in interests:
        scope = interest["scope"]
        if not matching.in_categories(tender, scope):
            continue
        if interest["terms"]:
            if experience.best_match(tender, interest["terms"]):
                return True
        elif matching.in_scope(tender, scope):
            return True
    return False


class _Row:
    """Lo mínimo de una convocatoria pendiente para compararla (sin cargar el modelo completo)."""
    __slots__ = ("id", "code", "title", "description", "category", "rubros", "deadline_at", "items")

    def __init__(self, row):
        self.id, self.code, self.title, self.description = row.id, row.code, row.title, row.description
        self.category, self.deadline_at, self.items = row.category, row.deadline_at, []
        self.rubros = str(row.rubros or "").split()


def wanted_pending(session, accounts_factory, names_map=None):
    """Ids de las convocatorias vigentes por leer que le interesan a alguna empresa registrada."""
    interests = company_interests(accounts_factory, names_map)
    if not interests:
        return []
    rows = session.execute(
        select(db.Tender.id, db.Tender.code, db.Tender.title, db.Tender.description, db.Tender.category,
               db.Tender.rubros, db.Tender.deadline_at)
        .where(db.Tender.state == "vigente", db.Tender.requirements_status.in_(rag.RETRY_STATUSES))).all()
    return [row.id for row in map(_Row, rows) if is_wanted(row, interests)]