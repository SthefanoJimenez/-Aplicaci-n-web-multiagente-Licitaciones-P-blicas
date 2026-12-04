"""¿A cuáles convocatorias vigentes puede postular mi empresa? (pedido del asesor, 19/11/2026)

El asesor pidió el cruce directo: con el perfil, los documentos y el personal que ya guarda la empresa,
decir con cuáles de todas las vigentes es candidata. Este módulo:
1. acota las vigentes a lo que la empresa ofrece: sus categorías (bienes, servicios, obras) y sus rubros
   (familias UNSPSC que se reconocen en el texto libre del perfil con services.rubros.match);
2. evalúa cada una con el mismo semáforo de la ficha (services.eligibility.evaluate_many);
3. las ordena: primero verde, luego amarillo y al final rojo; dentro de cada color, la que vence antes.

Para no leer cientos de bases en una sola visita, se evalúan como máximo MAX_EVALUATED convocatorias,
las más recientes del alcance; la pantalla dice cuántas quedaron fuera.
"""
import re

from services import accounts, eligibility, experience, rubros, tenders

MAX_EVALUATED = 60
COLOR_ORDER = {"verde": 0, "amarillo": 1, "gris": 2, "rojo": 3}


def company_scope(profile, names_map=None):
    """{"categories": [...], "rubros": [{"code","name"}], "declared": bool} a partir del perfil guardado."""
    if names_map is None:
        try:
            names_map = tenders.rubro_names()
        except tenders.TendersUnavailable:
            names_map = {}
    found, seen = [], set()
    for text in (profile.get("rubros"), profile.get("business_activity")):
        for code in re.findall(r"(?<!\d)(\d{4})(?!\d)", str(text or "")):
            if code not in seen:
                seen.add(code)
                found.append({"code": code, "name": rubros.clean_name(code, names_map.get(code) or f"Rubro {code}")})
        for item in rubros.match(text or "", names_map):
            if item["code"] not in seen:
                seen.add(item["code"])
                found.append({"code": item["code"], "name": item["name"]})
    categories = list(profile.get("categories") or [])
    return {"categories": categories, "rubros": found, "declared": bool(categories or found)}


def in_categories(tender, scope):
    """True si la convocatoria es de una categoría que la empresa ofrece (si no declaró ninguna, todas)."""
    return not scope["categories"] or tender.category in scope["categories"]


def in_scope(tender, scope):
    """True si la convocatoria es de una categoría y un rubro que la empresa ofrece (lo no declarado no filtra)."""
    if scope["categories"] and tender.category not in scope["categories"]:
        return False
    codes = {item["code"] for item in scope["rubros"]}
    return not codes or bool(codes & set(tender.rubros or []))


def candidates(account_factory, user_id, open_rows, today=None, limit=MAX_EVALUATED):
    """Las vigentes del alcance de la empresa, evaluadas y ordenadas por semáforo.

    Taller S14 (04/12/2026, pedido del experto): la experiencia manda. Si la empresa registró contratos en
    Mi experiencia o palabras clave en Mi empresa, se muestran las convocatorias parecidas a ellos (de las
    categorías que ofrece) y el rubro no filtra. Si no registró ninguna de las dos, se usa el rubro como antes.

    open_rows: convocatorias vigentes (contratos de services.tenders.open_tenders), ya filtradas por la
    pantalla si corresponde. Devuelve {"scope", "mode", "rows": [(tender, result)], "reasons", "counts",
    "skipped", "total"}; reasons: {código: {"text", "source"}} con lo que hizo coincidir cada convocatoria.
    """
    profile = accounts.get_profile(account_factory, user_id)
    scope = company_scope(profile)
    records = experience.list_records(account_factory, user_id)
    terms = experience.search_terms(profile.get("search_keywords"), records)
    scope["records"], scope["keywords"] = len(records), experience.phrases(profile.get("search_keywords"))
    reasons = {}
    if terms:
        mode, rows = "experiencia", []
        for t in open_rows:
            if not (t.code and in_categories(t, scope)):
                continue
            found = experience.best_match(t, terms)
            if found:
                reasons[str(t.code)] = found
                rows.append(t)
        # Primero las que más se parecen; luego el semáforo ordena dentro de lo evaluado.
        rows.sort(key=lambda t: -reasons[str(t.code)]["score"])
    else:
        mode, rows = "rubro", [t for t in open_rows if t.code and in_scope(t, scope)]
    evaluated, skipped = rows[:limit], max(0, len(rows) - limit)
    results = eligibility.evaluate_many(account_factory, user_id, [t.code for t in evaluated], today=today)
    pairs = [(t, results[str(t.code)]) for t in evaluated if str(t.code) in results]
    pairs.sort(key=lambda pair: (COLOR_ORDER.get(pair[1]["color"], 3), -_negative(pair[0])))
    counts = {color: sum(1 for _, r in pairs if r["color"] == color) for color in COLOR_ORDER}
    return {"scope": scope, "mode": mode, "rows": pairs, "reasons": reasons, "counts": counts,
            "skipped": skipped, "total": len(rows)}


def _negative(tender):
    """Para ordenar: primero la que vence (o se publicó) antes."""
    moment = tender.deadline_at or tender.published_at
    return -moment.timestamp() if moment else float("-inf")