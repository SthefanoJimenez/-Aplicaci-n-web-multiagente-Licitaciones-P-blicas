"""Reglas de registro y documentos con datos sintéticos."""

from datetime import date
from types import SimpleNamespace

import pytest

from auth import password_errors
from services.company_documents import document_status, validate_metadata


@pytest.mark.parametrize(("password", "confirmation", "fields"), [
    ("Aa1!", "Aa1!", set()),
    ("Aa1", "Aa1", {"password"}),
    ("Aa1!", "Aa1?", {"password_confirm"}),
], ids=["limite-valido", "sin-simbolo", "confirmacion-distinta"])
def test_politica_de_contrasena_del_registro(password, confirmation, fields):
    assert set(password_errors(password, confirmation)) == fields


def test_fecha_de_vencimiento_anterior_al_inicio_es_invalida():
    values = {
        "document_type": "ficha_ruc",
        "valid_from": "2026-11-01",
        "expires_on": "2026-10-31",
    }
    _, errors, _ = validate_metadata(values)
    assert errors == {"expires_on": "El vencimiento no puede ser anterior al inicio de vigencia."}


@pytest.mark.parametrize(("day", "status"), [
    (date(2026, 10, 31), "future"),
    (date(2026, 11, 1), "current"),
    (date(2026, 11, 30), "current"),
    (date(2026, 12, 1), "expired"),
], ids=["antes-del-inicio", "inicio", "dia-del-vencimiento", "despues-del-vencimiento"])
def test_vigencia_del_documento_incluye_el_ultimo_dia(day, status):
    document = SimpleNamespace(valid_from=date(2026, 11, 1), expires_on=date(2026, 11, 30))
    assert document_status(document, on_date=day)[0] == status
