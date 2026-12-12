"""Pruebas de caja negra de LicitaFácil (Anexo «Documento de Pruebas de Caja Negra»).

Los casos se diseñan solo con la especificación (historias de usuario y reglas de negocio), sin mirar el código:
particiones de equivalencia, valores límite y tablas de decisión. Cada escenario tiene sus condiciones iniciales
numeradas, como en la plantilla.

Uso (desde la carpeta app/, con su .env):
    python pruebas_tesis/caja_negra.py
    python pruebas_tesis/caja_negra.py --sin-gemini     # omite los escenarios que llaman a Gemini

Necesita: GEMINI_API_KEY para CN-05 y DATABASE_URL (solo lectura) para CN-07. Lo demás corre sin red.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import (CEMENTO_TIPO_I, CLAVE_PRUEBA, PERFIL, Informe, NoDisponible, app_de_prueba,  # noqa: E402
                   base_convocatorias, convocatoria_de_muestra, mensaje_error, pagina_de_json, pdf, registrar,
                   requiere_gemini, subir_documento, texto, tiene_error, usuario_actual)

HW = "Computadora del equipo con Python 3.12 y el .env del proyecto; navegador no requerido (cliente HTTP de Flask)."


def cn01_registro(informe):
    with informe.caso("CN-01", "Registro de un nuevo usuario", caso_uso="UC-06", area="Cuenta y empresa",
                      rol="Visitante", metodo="Partición de equivalencia",
                      entorno="Formulario de registro: correo, nombre de la empresa, contraseña y confirmación.",
                      parametros=["Correo", "Nombre de la empresa", "Contraseña", "Confirmación de contraseña"],
                      modulos=["auth.py (register, password_errors)", "services/accounts.py (create_user)"],
                      procedimiento="Ir a /registro, completar el formulario y presionar «Crear cuenta».",
                      dependencias="Ninguna; es el primer paso para usar las funciones privadas.") as caso:
        with app_de_prueba() as (client, _):
            def post(email, clave, confirma=None, empresa="Empresa de Prueba SAC"):
                r = client.post("/registro", data={"email": email, "company_name": empresa, "password": clave,
                                                   "password_confirm": clave if confirma is None else confirma})
                return r, texto(r)
            casos = [
                ("Correo vacío", "", CLAVE_PRUEBA, None, "email"),
                ("Correo sin dominio válido: empresa@ejemplo", "empresa@ejemplo", CLAVE_PRUEBA, None, "email"),
                ("Contraseña «abcd» (sin mayúscula, número ni símbolo)", "a@example.test", "abcd", None, "password"),
                ("Contraseña «Abcd1234» (sin símbolo)", "a@example.test", "Abcd1234", None, "password"),
                ("Confirmación distinta de la contraseña", "a@example.test", CLAVE_PRUEBA, "Otra#2026", "password_confirm"),
                ("Nombre de empresa de 1 carácter", "a@example.test", CLAVE_PRUEBA, None, "company_name"),
            ]
            for entrada, email, clave, confirma, campo in casos:
                empresa = "X" if campo == "company_name" else "Empresa de Prueba SAC"
                r, html = post(email, clave, confirma, empresa)
                ok = r.status_code == 400 and tiene_error(html, campo)
                caso.paso(entrada, f"No registra la cuenta y muestra un error en «{campo}» (HTTP 400)",
                          f"HTTP {r.status_code} · {mensaje_error(html, campo) or 'sin mensaje en el campo'}", ok)
            r, _ = post("prueba@example.test", CLAVE_PRUEBA)
            caso.paso("Datos válidos (correo correcto y contraseña «Prueba#2026»)",
                      "Crea la cuenta, inicia sesión y lleva a /perfil (HTTP 302)",
                      f"HTTP {r.status_code} → {r.headers.get('Location', '')}",
                      r.status_code == 302 and r.headers.get("Location", "").endswith("/perfil"))
            client.post("/salir")
            r, html = post("prueba@example.test", CLAVE_PRUEBA)
            caso.paso("El mismo correo por segunda vez", "No crea otra cuenta y avisa que el correo ya existe",
                      f"HTTP {r.status_code} · {mensaje_error(html, 'email') or 'sin mensaje'}",
                      r.status_code == 400 and tiene_error(html, "email"))


def cn02_ruc(informe):
    with informe.caso("CN-02", "RUC en el perfil de la empresa", caso_uso="UC-07", area="Cuenta y empresa",
                      metodo="Partición de equivalencia y valores límite (10, 11 y 12 dígitos)",
                      entorno="Formulario «Mi empresa»: el RUC es obligatorio salvo para una empresa extranjera "
                              "no domiciliada (Taller S14).",
                      parametros=["RUC", "Casilla «empresa extranjera no domiciliada»", "Demás datos del perfil"],
                      modulos=["auth.py (validate_profile)", "services/accounts.py (valid_ruc, save_profile)"],
                      procedimiento="Con la sesión iniciada, ir a /perfil, escribir el RUC y guardar.",
                      dependencias="CN-01: requiere una cuenta registrada.") as caso:
        with app_de_prueba() as (client, _):
            registrar(client)
            casos = [
                ("RUC vacío, sin marcar extranjera no domiciliada", "", False, False),
                ("RUC de 10 dígitos: 1234567890", "1234567890", False, False),
                ("RUC de 12 dígitos: 123456789012", "123456789012", False, False),
                ("RUC con guion: 20-12345678", "20-12345678", False, False),
                ("RUC con una letra: 2012345678A", "2012345678A", False, False),
                ("RUC vacío y marcada «extranjera no domiciliada»", "", True, True),
                ("RUC de 11 dígitos: 20123456789", "20123456789", False, True),
            ]
            for entrada, ruc, extranjera, valido in casos:
                data = dict(PERFIL, ruc=ruc)
                if extranjera:
                    data["foreign_non_domiciled"] = "1"
                r = client.post("/perfil", data=data)
                html = texto(r)
                if valido:
                    caso.paso(entrada, "Guarda el perfil (HTTP 302)", f"HTTP {r.status_code}", r.status_code == 302)
                else:
                    caso.paso(entrada, "No guarda y muestra un error en el RUC (HTTP 400)",
                              f"HTTP {r.status_code} · {mensaje_error(html, 'ruc') or 'sin mensaje'}",
                              r.status_code == 400 and tiene_error(html, "ruc"))


def cn03_costo(informe):
    from agents import market_analyst
    import rules
    with informe.caso("CN-03", "Costo unitario y veredicto de rentabilidad", caso_uso="UC-11", area="Mercado",
                      metodo="Partición de equivalencia y valores límite (P25 y P75)",
                      entorno=f"Bien con evidencia suficiente: cemento portland tipo I (código {CEMENTO_TIPO_I}).",
                      parametros=["Costo unitario escrito por el usuario", "Respuesta sobre el RNP"],
                      modulos=["agents/evaluator.py (parse_cost, evaluate)", "rules.py (verdict)",
                               "app.py (/costo, /veredicto)"],
                      procedimiento="Con un bien confirmado, ir a /costo, escribir el costo y presionar «Ver veredicto».",
                      dependencias="Requiere un bien confirmado con 10 o más adjudicaciones (UC-12, UC-13).") as caso:
        m = market_analyst.analyze(CEMENTO_TIPO_I)
        caso.nota(f"Rango del bien: P25 = {m['p25']:.4f} · mediana = {m['median']:.4f} · P75 = {m['p75']:.4f} "
                  f"({m['n_awards']} adjudicaciones)")
        with app_de_prueba() as (client, _):
            registrar(client)
            with client.session_transaction() as s:
                s["code"], s["candidates"] = CEMENTO_TIPO_I, [CEMENTO_TIPO_I]
            labels = rules.VERDICT_LABELS
            casos = [
                ("Costo vacío", "", None), ("Texto «abc»", "abc", None), ("Cero", "0", None), ("Negativo: -5", "-5", None),
                (f"P25 − 0.01 = {m['p25'] - 0.01:.4f}", repr(m["p25"] - 0.01), labels[rules.PARTICIPATE]),
                (f"Igual a P25 = {m['p25']:.4f}", repr(m["p25"]), labels[rules.PARTICIPATE_WITH_CAUTION]),
                (f"Igual a P75 = {m['p75']:.4f}", repr(m["p75"]), labels[rules.PARTICIPATE_WITH_CAUTION]),
                (f"P75 + 0.01 = {m['p75'] + 0.01:.4f}", repr(m["p75"] + 0.01), labels[rules.NOT_PROFITABLE]),
                ("Con coma decimal: «" + f"{m['median']:.2f}".replace(".", ",") + "»",
                 f"{m['median']:.2f}".replace(".", ","), None),
            ]
            for entrada, cost, label in casos:
                r = client.post("/veredicto", data={"cost": cost, "rnp": "si"})
                html = texto(r)
                if label is None and entrada.startswith("Con coma"):
                    ok = r.status_code == 200 and 'aria-label="Veredicto:' in html
                    caso.paso(entrada, "Acepta la coma decimal y muestra un veredicto", f"HTTP {r.status_code}", ok)
                    caso.evidencia("veredicto", html)
                elif label is None:
                    caso.paso(entrada, "Rechaza el costo y pide un número válido (HTTP 400)",
                              f"HTTP {r.status_code}", r.status_code == 400 and "class=\"error" in html)
                else:
                    shown = next((v for v in labels.values() if f'aria-label="Veredicto: {v}"' in html), "ninguno")
                    caso.paso(entrada, f"Veredicto «{label}»", f"HTTP {r.status_code} · veredicto «{shown}»",
                              r.status_code == 200 and shown == label)
            with client.session_transaction() as s:
                guardado = any("cost" in k for k in s) or repr(m["p25"]) in json.dumps(dict(s), default=str)
            caso.paso("Revisar la sesión después de enviar costos", "El costo no queda guardado (privacidad)",
                      "se encontró el costo en la sesión" if guardado else "no se encontró el costo", not guardado)


def cn04_documentos(informe):
    from services import company_documents
    with informe.caso("CN-04", "Subida de documentos de la empresa", caso_uso="UC-08", area="Cuenta y empresa",
                      metodo="Partición de equivalencia y valor límite (5 MB)",
                      entorno="Sección «Documentos de mi empresa»: solo PDF de hasta 5 MB y 200 páginas.",
                      parametros=["Archivo", "Tipo de documento (RNP)", "Fecha de vencimiento"],
                      modulos=["documents.py", "services/company_documents.py (read_pdf)", "services/pdf_validation.py"],
                      procedimiento="Con la sesión iniciada, ir a /documentos, elegir el archivo y presionar «Subir».",
                      dependencias="CN-01: requiere una cuenta registrada.") as caso:
        with app_de_prueba() as (client, factory):
            registrar(client)
            uid = usuario_actual(client, factory)
            def total():
                return len(company_documents.list_documents(factory, uid))
            casos = [
                ("Archivo de texto con extensión .txt", b"hola", "constancia.txt", False),
                ("Archivo .pdf cuyo contenido no es PDF", b"esto no es un pdf", "constancia.pdf", False),
                ("PDF protegido con contraseña", pdf(cifrado=True), "constancia.pdf", False),
                ("PDF de más de 5 MB (5 MB + 1 KB)", b"%PDF-1.7\n" + b"x" * (5 * 1024 * 1024 + 1024) + b"\n%%EOF",
                 "constancia.pdf", False),
                ("PDF válido de 1 página", pdf(), "constancia.pdf", True),
            ]
            for entrada, contenido, nombre, valido in casos:
                antes = total()
                r = subir_documento(client, contenido, nombre)
                despues = total()
                if valido:
                    caso.paso(entrada, "Lo guarda y vuelve a la lista (HTTP 302, un documento más)",
                              f"HTTP {r.status_code} · documentos: {antes} → {despues}",
                              r.status_code == 302 and despues == antes + 1)
                else:
                    caso.paso(entrada, "Lo rechaza con un mensaje y no guarda nada",
                              f"HTTP {r.status_code} · documentos: {antes} → {despues}",
                              r.status_code in (400, 413) and despues == antes)
            caso.evidencia("documentos", texto(client.get("/documentos")))


def cn05_clasificador(informe, usar_gemini):
    with informe.caso("CN-05", "Descripción libre del bien a evaluar", caso_uso="UC-11, UC-12", area="Mercado",
                      metodo="Partición de equivalencia (descripción directa, coloquial, ajena al catálogo, vacía, "
                             "demasiado larga)",
                      entorno="Pantalla «Evaluar mi producto»: el usuario describe el bien con sus palabras.",
                      parametros=["Descripción del bien (hasta 300 caracteres)"],
                      modulos=["orchestrator.py (identify_good)", "agents/classifier.py", "Google Gemini"],
                      procedimiento="Con la sesión iniciada, ir a /evaluar, escribir la descripción y buscar.",
                      dependencias="CN-01: requiere sesión. Usa Gemini.") as caso:
        if not usar_gemini:
            raise NoDisponible("Omitido con --sin-gemini.")
        requiere_gemini()
        with app_de_prueba() as (client, _):
            registrar(client)
            casos = [
                ("Directa: «cemento portland tipo I bolsa de 42.5 kg»", "cemento portland tipo I bolsa de 42.5 kg", "candidatos"),
                ("Coloquial: «fierro de media para construcción»", "fierro de media para construcción", "candidatos"),
                ("Con detalle comercial: «guantes de nitrilo descartables talla M caja x 100»",
                 "guantes de nitrilo descartables talla M caja x 100", "candidatos"),
                ("Ajena al catálogo de bienes: «animación de fiestas infantiles con payasos»",
                 "animación de fiestas infantiles con payasos", "sin_evidencia"),
                ("Vacía", "", "error"),
                ("De 301 caracteres", "cemento " * 37 + "abcde", "error"),
            ]
            for i, (entrada, desc, esperado) in enumerate(casos, start=1):
                r = client.post("/candidatos", data={"description": desc})
                html = texto(r)
                pantalla = ("candidatos" if "Elija el bien que mejor representa" in html else
                            "sin_evidencia" if "Sin evidencia para evaluar" in html else
                            "error" if r.status_code == 400 else
                            "error_modelo" if "El buscador del catálogo no respondió" in html else "otra")
                import re as _re
                codes = _re.findall(r'name="code" value="(\d+)"', html)
                texto_esperado = {"candidatos": "Muestra de 1 a 3 bienes del catálogo para elegir",
                                  "sin_evidencia": "Indica que no hay evidencia y pide describirlo de otra forma",
                                  "error": "No busca y pide corregir la descripción (HTTP 400)"}[esperado]
                caso.paso(entrada, texto_esperado,
                          f"HTTP {r.status_code} · pantalla «{pantalla}»" + (f" · códigos {codes}" if codes else ""),
                          pantalla == esperado and (esperado != "candidatos" or 1 <= len(codes) <= 3))
                if pantalla == "candidatos" and i == 1:
                    caso.evidencia("candidatos", html)


def cn06_experiencia(informe):
    with informe.caso("CN-06", "Registro de un contrato de experiencia", caso_uso="UC-18", area="Cuenta y empresa",
                      metodo="Partición de equivalencia",
                      entorno="Sección «Mi experiencia»: denominación, entidad, objeto, monto, fecha y sustento.",
                      parametros=["Denominación del contrato", "Entidad", "Objeto (bienes, servicios u obras)",
                                  "Monto facturado (S/)", "Fecha del contrato", "Tipo de sustento"],
                      modulos=["experience_views.py", "services/experience.py (validate, add_record)"],
                      procedimiento="Con la sesión iniciada, ir a /perfil/experiencia, completar y agregar.",
                      dependencias="CN-01: requiere una cuenta registrada.") as caso:
        valido = {"description": "Suministro de petróleo diésel B5 para la flota vehicular municipal",
                  "entity": "Municipalidad Provincial de Trujillo", "category": "bienes", "amount": "185000.50",
                  "contract_date": "2025-06-15", "evidence_type": "contrato"}
        with app_de_prueba() as (client, _):
            registrar(client)
            casos = [
                ("Denominación sin objeto: «Contrato»", {"description": "Contrato"}, "description"),
                ("Monto con separador de miles: «1,200,000.00»", {"amount": "1,200,000.00"}, "amount"),
                ("Fecha futura: 2099-01-01", {"contract_date": "2099-01-01"}, "contract_date"),
                ("Sin objeto (bienes, servicios u obras)", {"category": ""}, "category"),
                ("Sin tipo de sustento", {"evidence_type": ""}, "evidence_type"),
            ]
            for entrada, cambio, campo in casos:
                r = client.post("/perfil/experiencia", data=dict(valido, **cambio))
                html = texto(r)
                caso.paso(entrada, f"No lo agrega y marca el error en «{campo}» (HTTP 400)",
                          f"HTTP {r.status_code} · {mensaje_error(html, campo) or 'sin mensaje en el campo'}",
                          r.status_code == 400 and tiene_error(html, campo))
            r = client.post("/perfil/experiencia", data=valido)
            caso.paso("Contrato válido de bienes por S/ 185,000.50", "Lo agrega a la lista (HTTP 302)",
                      f"HTTP {r.status_code}", r.status_code == 302)
            caso.evidencia("experiencia", texto(client.get("/perfil/experiencia")))


def cn07_asistente(informe):
    with informe.caso("CN-07", "Preguntas al asistente de postulación", caso_uso="UC-15", area="Elegibilidad y asistente",
                      metodo="Tabla de decisión (tipo de pregunta × RNP cargado o no)",
                      entorno="Widget del asistente con una empresa de prueba cuyo rubro es el de una convocatoria "
                              "vigente real (base de convocatorias en solo lectura).",
                      parametros=["Pregunta escrita por el usuario", "RNP cargado o no en Documentos de mi empresa"],
                      modulos=["app.py (/asistente/mensaje)", "services/assistant.py", "services/eligibility.py",
                               "Google Gemini (redacción)", "Base de convocatorias"],
                      procedimiento="Con la sesión iniciada y el perfil completo, abrir el asistente y enviar la pregunta.",
                      dependencias="CN-01, CN-02 y CN-04.") as caso:
        base_convocatorias()
        muestra = convocatoria_de_muestra()
        rubro = (muestra["rubros"] or [""])[0]
        with app_de_prueba() as (client, _):
            registrar(client)
            r = client.post("/perfil", data=dict(PERFIL, rubros=rubro or "Combustibles",
                                                 categories=[muestra["category"] or "bienes"]))
            caso.nota(f"Perfil con el rubro {rubro or '(sin rubro)'} de la convocatoria {muestra['code']}; "
                      f"perfil guardado: HTTP {r.status_code}")

            def ask(q):
                r = client.post("/asistente/mensaje", data={"query": q})
                try:
                    body = r.get_json() or {}
                except Exception:
                    body = {}
                return r.status_code, body.get("status", ""), body.get("html", "") + body.get("detail", "")
            code, status, _ = ask("")
            caso.paso("Mensaje vacío", "No consulta y responde «vacío» (HTTP 400)", f"HTTP {code} · {status}",
                      code == 400 and status == "empty")
            code, status, html = ask("Hola")
            caso.paso("Saludo: «Hola»", "Responde un saludo sin buscar convocatorias", f"HTTP {code} · {status}",
                      code == 200 and status == "greeting")
            code, status, html = ask("¿Qué documentos me faltan?")
            caso.paso("«¿Qué documentos me faltan?»", "Resume los documentos de la empresa, sin buscar convocatorias",
                      f"HTTP {code} · {status}", code == 200 and status == "documents")
            code, status, html = ask("¿A qué convocatorias puedo postular?")
            caso.paso("«¿A qué convocatorias puedo postular?» sin RNP cargado",
                      "Muestra convocatorias con su semáforo y advierte que falta el RNP, sin bloquear",
                      f"HTTP {code} · {status} · advertencia: {'sí' if 'Advertencia' in html else 'no'}",
                      code == 200 and status == "answered" and "Advertencia" in html)
            caso.evidencia("asistente_sin_rnp", pagina_de_json("Asistente: sin RNP cargado", html))
            subir_documento(client, pdf(texto="RNP vigente"), "rnp.pdf", vence="2027-12-31")
            code, status, html = ask("¿A qué convocatorias puedo postular?")
            caso.paso("La misma pregunta con el RNP vigente cargado", "Muestra convocatorias sin la advertencia del RNP",
                      f"HTTP {code} · {status} · advertencia: {'sí' if 'Advertencia' in html else 'no'}",
                      code == 200 and status == "answered" and "Advertencia" not in html)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sin-gemini", action="store_true", help="omite los escenarios que llaman a Gemini")
    options = parser.parse_args()
    informe = Informe("caja_negra", "Pruebas de caja negra",
                      "Particiones de equivalencia, valores límite y tablas de decisión sobre la especificación.")
    cn01_registro(informe)
    cn02_ruc(informe)
    cn03_costo(informe)
    cn04_documentos(informe)
    cn05_clasificador(informe, not options.sin_gemini)
    cn06_experiencia(informe)
    cn07_asistente(informe)
    return informe.guardar()


if __name__ == "__main__":
    sys.exit(main())