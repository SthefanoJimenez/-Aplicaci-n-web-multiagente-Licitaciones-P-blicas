"""Reglas de la aplicación con entradas fijas y dependencias locales."""

from datetime import date
from decimal import Decimal
from types import SimpleNamespace

import pytest

from services import accounts, assistant_profile, charts, demand, experience, matching, staff


@pytest.mark.parametrize(("value", "expected"), [
    ("20123456789", True),
    ("2012345678", False),
    ("201234567890", False),
    (" 20123456789", False),
    ("２０１２３４５６７８９", False),
    (20123456789, False),
], ids=["once-cifras", "diez-cifras", "doce-cifras", "espacio", "digitos-unicode", "entero"])
def test_ruc_valida_el_formato_del_perfil(value, expected):
    assert accounts.valid_ruc(value) is expected


def test_alcance_deduplica_el_rubro_y_filtra_por_categoria():
    profile = {"categories": ["bienes"], "rubros": "3011, 3011", "business_activity": "Venta de cemento"}
    scope = matching.company_scope(profile, {"3011": "Cemento"})

    assert scope["rubros"] == [{"code": "3011", "name": "Cemento"}]
    assert matching.in_scope(SimpleNamespace(category="bienes", rubros=["3011"]), scope)
    assert not matching.in_scope(SimpleNamespace(category="servicios", rubros=["3011"]), scope)
    assert not matching.in_scope(SimpleNamespace(category="bienes", rubros=["1510"]), scope)


def test_prioridad_de_lectura_respeta_la_actividad_y_la_categoria():
    scope = matching.company_scope({"categories": ["servicios"], "rubros": "3011"}, {})
    interests = [{"scope": scope, "terms": experience.search_terms("cámaras de videovigilancia", [])}]
    matching_tender = SimpleNamespace(category="servicios", rubros=["4321"], title="Instalación de cámaras de videovigilancia")
    unrelated = SimpleNamespace(category="servicios", rubros=["3011"], title="Servicio de transporte escolar")
    other_category = SimpleNamespace(category="bienes", rubros=["3011"], title=matching_tender.title)

    assert demand.is_wanted(matching_tender, interests)
    assert not demand.is_wanted(unrelated, interests)
    assert not demand.is_wanted(other_category, interests)


@pytest.mark.parametrize(("message", "field", "expected"), [
    ("No tengo RNP", "has_rnp", False),
    ("Estoy inscrito en el RNP", "has_rnp", True),
    ("No vendo al Estado", "sold_to_state", False),
    ("He vendido al Estado", "sold_to_state", True),
    ("Vendo cemento", "rubro", "3011"),
    ("Tengo experiencia de S/ 25 mil", "experience_amount", 25000.0),
], ids=["sin-rnp", "rnp-vigente", "sin-ventas", "con-ventas", "rubro", "monto-declarado"])
def test_datos_del_asistente_conservan_el_perfil_de_entrada(message, field, expected):
    profile = {"ruc": "20123456789", "company_name": "Empresa de prueba"}
    updates = assistant_profile.extract_profile_updates(message, profile)

    assert updates[field] == expected
    assert updates["company_name"] == "Empresa de prueba"
    assert profile == {"ruc": "20123456789", "company_name": "Empresa de prueba"}


@pytest.mark.parametrize(("months", "expected"), [("0", 24), ("11", 35), ("12", None)])
def test_experiencia_del_personal_se_convierte_a_meses(months, expected):
    values, errors = staff.validate(
        {"name": "Ana Pérez", "profession": "Ingeniera civil", "years": "2", "months": months})
    assert values.get("experience_months") == expected
    assert set(errors) == ({"experience"} if expected is None else set())


@pytest.mark.parametrize(("amount", "expected"), [("1234,50", Decimal("1234.50")), ("1,234.50", None)])
def test_experiencia_de_empresa_valida_y_normaliza_monto(amount, expected):
    values, errors = experience.validate({
        "description": "Instalación de cámaras de videovigilancia",
        "category": "servicios",
        "evidence_type": "contrato",
        "amount": amount,
        "contract_date": "2025-07-01",
    })
    assert values["contract_date"] == date(2025, 7, 1)
    if expected is None:
        assert set(errors) == {"amount"}
    else:
        assert errors == {}
        assert values["amount"] == expected


def test_grafico_mensual_conserva_el_pico_y_el_mes_seleccionado():
    first = {"label": "ene 2026", "n": 4, "selected": True}
    peak = {"label": "feb 2026", "n": 11}

    assert charts.area_chart([]) is None
    chart = charts.area_chart([first, peak])
    assert chart["peak"]["point"] == peak
    assert [p["point"] for p in chart["selected"]] == [first]
    assert chart["hits"][0]["cy"] > chart["hits"][1]["cy"]
    assert chart["area"].endswith("Z")
