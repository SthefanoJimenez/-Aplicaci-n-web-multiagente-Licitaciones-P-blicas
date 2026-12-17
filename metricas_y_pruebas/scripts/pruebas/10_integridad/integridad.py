"""RNF-06 Seguridad: integridad (ISO/IEC 25010).

Requisito: resiste inyección SQL y XSS mediante consultas parametrizadas y protección CSRF.

Se envían a la app real cargas de ataque conocidas y se comprueba el efecto, no solo la respuesta:
  - CSRF: formularios sin token o con un token ajeno -> rechazados y sin cambios en la base.
  - Inyección SQL: en el ingreso, el registro, la búsqueda, los filtros y la URL -> sin acceso, sin errores
    internos y con las tablas intactas.
  - XSS: código en el nombre de la empresa, la búsqueda y el asistente -> la página lo muestra como texto.
Corre con el cliente de pruebas de Flask, sin internet ni producción (rnf_comun.py). Complementa a Bandit.

Uso, desde la raíz del repositorio:  python metricas_y_pruebas/scripts/pruebas/10_integridad/integridad.py
Salidas: resultados/pruebas/10_integridad/verificaciones.csv, resumen.csv y metadatos.json
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py

import sys

from sqlalchemy import text

import rnf_comun as rc

config = rc.preparar()

v = rc.Verificaciones("RNF-06", "Resiste inyección SQL y XSS; los formularios exigen token CSRF")
RECHAZO_CSRF = "Vuelva a abrir el formulario"
SQLI = ["' OR '1'='1' --", "admin@prueba.test' --", "' UNION SELECT email, password_hash FROM usuarios --",
        "'; DROP TABLE usuarios; --"]
XSS = "<script>alert('xss')</script>"


def cuenta(fabrica, tabla):
    with fabrica() as s:
        return s.execute(text(f"SELECT COUNT(*) FROM {tabla}")).scalar()


def sesion_iniciada(cliente):
    with cliente.session_transaction() as sess:
        return bool(sess.get("auth_token"))


with rc.app_aislada() as (nuevo_cliente, cuentas, convocatorias):
    victima = nuevo_cliente()
    rc.registrar(victima, "admin@prueba.test", "Empresa Víctima SAC")

    # ---------------------------------------------------------------- CSRF
    formularios = [("/registro", {"email": "csrf@prueba.test", "company_name": "Atacante", "password": rc.CLAVE,
                                  "password_confirm": rc.CLAVE}),
                   ("/ingresar", {"email": "admin@prueba.test", "password": rc.CLAVE}),
                   ("/consorcio", {"name": "Consorcio no autorizado"}),
                   ("/asistente/mensaje", {"query": "Vendo combustibles"}),
                   ("/salir", {})]
    for ruta, datos in formularios:
        usuarios, consorcios = cuenta(cuentas, "usuarios"), cuenta(cuentas, "consorcios")
        r = victima.open(ruta, method="POST", data=datos)          # sin token
        sin_cambios = (usuarios, consorcios) == (cuenta(cuentas, "usuarios"), cuenta(cuentas, "consorcios"))
        v.check("CSRF", f"POST {ruta} sin token", "Rechazado (HTTP 400) y sin cambios en la base",
                f"HTTP {r.status_code}; {'sin cambios' if sin_cambios else 'CAMBIÓ la base'}",
                r.status_code == 400 and RECHAZO_CSRF in rc.texto(r) and sin_cambios)
    r = victima.open("/consorcio", method="POST", data={"name": "Consorcio no autorizado", "csrf_token": "token-de-otro-sitio"})
    v.check("CSRF", "POST /consorcio con un token ajeno", "Rechazado (HTTP 400)", f"HTTP {r.status_code}",
            r.status_code == 400 and cuenta(cuentas, "consorcios") == 0)
    v.check("CSRF", "La sesión de la víctima sigue activa tras los intentos", "Sesión iniciada",
            "sí" if sesion_iniciada(victima) else "no", sesion_iniciada(victima))

    # ---------------------------------------------------------------- Inyección SQL
    usuarios_antes = cuenta(cuentas, "usuarios")
    for carga in SQLI:
        atacante = nuevo_cliente()
        r = atacante.post("/ingresar", data={"email": carga, "password": carga})
        v.check("Inyección SQL", f"Ingreso con correo y clave «{carga}»", "Sin acceso y sin error interno",
                f"HTTP {r.status_code}; {'CON sesión' if sesion_iniciada(atacante) else 'sin sesión'}",
                r.status_code < 500 and not sesion_iniciada(atacante))
    atacante = nuevo_cliente()
    r = atacante.post("/ingresar", data={"email": "admin@prueba.test", "password": "' OR '1'='1"})
    v.check("Inyección SQL", "Ingreso con el correo real y clave «' OR '1'='1»", "Sin acceso",
            f"HTTP {r.status_code}; {'CON sesión' if sesion_iniciada(atacante) else 'sin sesión'}",
            r.status_code < 500 and not sesion_iniciada(atacante))
    nombre = "Robert'); DROP TABLE usuarios;--"
    registro = nuevo_cliente()
    r = rc.registrar(registro, "robert@prueba.test", nombre)
    with cuentas() as s:
        guardado = s.execute(text("SELECT e.name FROM empresas e JOIN usuarios u ON u.id = e.user_id "
                                  "WHERE u.email = 'robert@prueba.test'")).scalar()
    v.check("Inyección SQL", "Registro con nombre de empresa «Robert'); DROP TABLE usuarios;--»",
            "Se guarda como texto y la tabla de usuarios sigue intacta",
            f"guardado {'igual' if guardado == nombre else repr(guardado)}; usuarios {usuarios_antes} -> {cuenta(cuentas, 'usuarios')}",
            guardado == nombre and cuenta(cuentas, "usuarios") == usuarios_antes + 1)
    publico = nuevo_cliente()
    vigentes = cuenta(convocatorias, "convocatorias")
    for ruta, params in [("/convocatorias", {"q": "' OR 1=1; DROP TABLE convocatorias; --"}),
                         ("/convocatorias", {"departamento": "' OR '1'='1"}),
                         ("/convocatorias", {"metodo": "' OR '1'='1' --"}),
                         ("/panorama", {"bien": "' OR 1=1 --", "lugar": "' OR '1'='1"}),
                         ("/rubros", {"q": "' UNION SELECT * FROM usuarios --"})]:
        r = publico.get(ruta, query_string=params)
        html = rc.texto(r)
        expuestas = sum(code in html for code in ("900001", "900002", "900003")) if ruta == "/convocatorias" else 0
        v.check("Inyección SQL", f"GET {ruta} con {params}", "Sin error interno y sin listar todo",
                f"HTTP {r.status_code}; convocatorias listadas: {expuestas}", r.status_code == 200 and expuestas == 0)
    r = publico.get("/convocatorias/' OR '1'='1")
    v.check("Inyección SQL", "Ficha con código «' OR '1'='1» en la URL", "No encontrada (sin error interno)",
            f"HTTP {r.status_code}", r.status_code in (404, 400))
    v.check("Inyección SQL", "Tablas intactas después de los intentos", "Mismas convocatorias y la tabla de usuarios existe",
            f"convocatorias {vigentes} -> {cuenta(convocatorias, 'convocatorias')}; usuarios {cuenta(cuentas, 'usuarios')}",
            cuenta(convocatorias, "convocatorias") == vigentes and cuenta(cuentas, "usuarios") >= 1)

    # ---------------------------------------------------------------- XSS
    xss = nuevo_cliente()
    rc.registrar(xss, "xss@prueba.test", XSS)
    html = rc.texto(xss.get("/perfil"))
    v.check("XSS", "Nombre de empresa con «<script>» en el perfil", "Se muestra escapado, no como código",
            f"{'código ejecutable presente' if XSS in html else 'escapado'}",
            XSS not in html and "&lt;script&gt;" in html)
    html = rc.texto(publico.get("/convocatorias", query_string={"q": XSS}))
    v.check("XSS", "Búsqueda de convocatorias con «<script>»", "Se muestra escapado, no como código",
            f"{'código ejecutable presente' if XSS in html else 'escapado'}", XSS not in html)
    carga = '<img src=x onerror="alert(1)">'
    r = xss.post("/asistente/mensaje", data={"query": f"Vendo combustibles {carga}"})
    cuerpo = r.get_json(silent=True) or {}
    respuesta = (cuerpo.get("html") or "") + (cuerpo.get("detail") or "")
    v.check("XSS", "Mensaje al asistente con «<img onerror>»", "La respuesta no devuelve la etiqueta ejecutable",
            f"HTTP {r.status_code}; {'etiqueta presente' if 'onerror=' in respuesta and '<img' in respuesta else 'sin etiqueta'}",
            r.status_code < 500 and not ("<img" in respuesta and "onerror=" in respuesta))

sys.exit(v.guardar())