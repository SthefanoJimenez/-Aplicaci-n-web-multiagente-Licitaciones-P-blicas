"""Contrato del cliente MiAPI, con respuestas locales y sin credenciales reales."""

from io import BytesIO
import json
from urllib.error import HTTPError

import pytest

from services import ruc_lookup


RUC_DE_PRUEBA = "20123456789"
TOKEN_DE_PRUEBA = "solo-para-la-prueba"


def test_consulta_envia_bearer_y_devuelve_los_campos_del_perfil(monkeypatch):
    body = json.dumps({"success": True, "datos": {
        "ruc": RUC_DE_PRUEBA,
        "razon_social": "  Empresa ficticia SAC  ",
        "estado": "ACTIVO",
        "condicion": "HABIDO",
        "direccion": "Datos ajenos al perfil",
    }}).encode()

    def respuesta_local(request, *, timeout):
        assert request.full_url == f"https://miapi.cloud/v1/ruc/{RUC_DE_PRUEBA}"
        assert request.get_method() == "GET"
        assert request.get_header("Authorization") == f"Bearer {TOKEN_DE_PRUEBA}"
        assert request.get_header("Accept") == "application/json"
        assert timeout == 5
        return BytesIO(body)

    monkeypatch.setattr(ruc_lookup._opener, "open", respuesta_local)
    assert ruc_lookup.lookup(TOKEN_DE_PRUEBA, RUC_DE_PRUEBA) == ruc_lookup.RucDetails(
        RUC_DE_PRUEBA, "Empresa ficticia SAC", "ACTIVO", "HABIDO")


def test_ruc_incompleto_se_rechaza_sin_llamar_al_proveedor(monkeypatch):
    def llamada_inesperada(*args, **kwargs):
        pytest.fail("El RUC no tiene 11 dígitos")

    monkeypatch.setattr(ruc_lookup._opener, "open", llamada_inesperada)
    with pytest.raises(ruc_lookup.LookupError) as error:
        ruc_lookup.lookup(TOKEN_DE_PRUEBA, "2012345678")
    assert error.value.status == 400


def test_respuesta_con_otro_ruc_se_descarta(monkeypatch):
    body = json.dumps({"success": True, "datos": {
        "ruc": "20987654321", "razon_social": "Otra empresa", "estado": "ACTIVO", "condicion": "HABIDO",
    }}).encode()
    monkeypatch.setattr(ruc_lookup._opener, "open", lambda *args, **kwargs: BytesIO(body))
    with pytest.raises(ruc_lookup.LookupError) as error:
        ruc_lookup.lookup(TOKEN_DE_PRUEBA, RUC_DE_PRUEBA)
    assert error.value.status == 503


@pytest.mark.parametrize(("status_remoto", "status_esperado", "mensaje"), [
    (404, 404, "No se encontraron datos"),
    (422, 404, "No se encontraron datos"),
    (429, 429, "Se alcanzó el límite de consultas"),
    (401, 503, "La consulta de RUC no está disponible"),
], ids=["sin-registro", "no-encontrado", "cuota", "credencial-rechazada"])
def test_error_del_proveedor_se_convierte_en_un_mensaje_para_el_perfil(
        monkeypatch, status_remoto, status_esperado, mensaje):
    def error_local(request, *, timeout):
        raise HTTPError(request.full_url, status_remoto, "Error simulado", None, None)

    monkeypatch.setattr(ruc_lookup._opener, "open", error_local)
    with pytest.raises(ruc_lookup.LookupError, match=mensaje) as error:
        ruc_lookup.lookup(TOKEN_DE_PRUEBA, RUC_DE_PRUEBA)

    assert error.value.status == status_esperado
