"""RNF-05 Disponibilidad (ISO/IEC 25010: fiabilidad, tolerancia a fallos).

Requisito: si Gemini, la API del OECE, el SEACE o la base de datos fallan, la aplicación sigue respondiendo,
avisa del fallo y muestra la última actualización.

Prueba de interrupción: se provoca cada falla, una a la vez, y se comprueba que la aplicación no responde con
un error interno (HTTP 500), que muestra un aviso y que las partes que no dependen del servicio caído siguen
funcionando. Corre la app real con el cliente de pruebas de Flask, sin internet ni producción (rnf_comun.py).

Uso, desde la raíz del repositorio:  python metricas_y_pruebas/scripts/pruebas/09_disponibilidad/disponibilidad.py
Salidas: resultados/pruebas/09_disponibilidad/verificaciones.csv, resumen.csv y metadatos.json
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py

import sys
from datetime import datetime, timezone

import rnf_comun as rc

config = rc.preparar()
from services import bases_download, db, ingest, ocds_source, tenders  # noqa: E402

v = rc.Verificaciones("RNF-05", "La aplicación sigue respondiendo y avisa si Gemini, el OECE, el SEACE o la base fallan")


def no_es_500(r):
    return r.status_code < 500 or r.status_code in (502, 503)


with rc.app_aislada() as (nuevo_cliente, cuentas, convocatorias):
    # ---------------------------------------------------------------- Línea base: todo funciona
    c = nuevo_cliente()
    r = c.get("/convocatorias")
    v.check("Línea base", "Convocatorias con todos los servicios activos", "HTTP 200 y fecha de la última actualización",
            f"HTTP {r.status_code}; {'muestra' if rc.contiene(rc.texto(r), 'Actualizado el') else 'no muestra'} la fecha",
            r.status_code == 200 and rc.contiene(rc.texto(r), "Actualizado el"))

    # ---------------------------------------------------------------- 1. Gemini no responde (HTTP 503)
    rc.registrar(c, "gemini@prueba.test")
    with rc.gemini_espia() as espia:
        r = c.post("/candidatos", data={"description": "cemento portland tipo I en bolsa de 42.5 kg"})
        html = rc.texto(r)
        v.check("Gemini caído", "Clasificar un bien con el modelo", "Aviso del fallo (no HTTP 500) y salida sin IA",
                f"HTTP {r.status_code}; {'ofrece' if 'Buscar en catálogo (sin IA)' in html else 'no ofrece'} la búsqueda sin IA; "
                f"{len(espia.envios)} intento(s) de llamada al modelo",
                r.status_code == 503 and "Buscar en catálogo (sin IA)" in html and espia.envios)
        r = c.get("/candidatos/directo", query_string={"description": "cemento portland tipo I en bolsa de 42.5 kg"})
        v.check("Gemini caído", "Búsqueda en el catálogo sin IA", "HTTP 200 con candidatos",
                f"HTTP {r.status_code}; {rc.texto(r).count('name=\"code\"')} candidatos",
                r.status_code == 200 and 'name="code"' in rc.texto(r))
        antes = len(espia.envios)
        r = c.post("/asistente/mensaje", data={"query": "¿A qué convocatorias de bienes puedo postular? Vendo combustibles"})
        cuerpo = r.get_json(silent=True) or {}
        v.check("Gemini caído", "Consulta al asistente de postulación", "Respuesta (no HTTP 500) con texto para el usuario",
                f"HTTP {r.status_code}; estado «{cuerpo.get('status')}»; {len(espia.envios) - antes} intento(s) de llamada al modelo",
                r.status_code in (200, 503) and bool(cuerpo.get("html")))
    r = c.get("/panorama")
    v.check("Gemini caído", "Panorama del mercado (no usa el modelo)", "HTTP 200", f"HTTP {r.status_code}", r.status_code == 200)

    # ---------------------------------------------------------------- 2. API del OECE no responde
    def fuente_caida(now, months):
        raise ocds_source.SourceError("simulado: el portal del OECE no respondió", status=503)

    with convocatorias() as s:
        vigentes_antes = s.query(db.Tender).filter(db.Tender.state == "vigente").count()
    resultado = ingest.run_ingestion(convocatorias, fetch=fuente_caida, rubros=["1510"], trigger="prueba RNF-05")
    with convocatorias() as s:
        vigentes_despues = s.query(db.Tender).filter(db.Tender.state == "vigente").count()
    v.check("API del OECE caída", "Ingesta diaria con la fuente sin responder", "Ejecución registrada como fallida, sin borrar datos",
            f"estado «{resultado['status']}»; vigentes {vigentes_antes} antes y {vigentes_despues} después",
            resultado["status"] == "fallida" and vigentes_antes == vigentes_despues > 0)
    r = nuevo_cliente().get("/convocatorias")
    html = rc.texto(r)
    avisa = "La última consulta al portal del OECE falló" in html
    fecha = "Se muestran los datos de la última actualización correcta" in html
    v.check("API del OECE caída", "Convocatorias después de la falla", "HTTP 200, aviso de la falla y fecha de la última actualización correcta",
            f"HTTP {r.status_code}; aviso {'sí' if avisa else 'no'}; fecha {'sí' if fecha else 'no'}",
            r.status_code == 200 and avisa and fecha)
    v.check("API del OECE caída", "Las convocatorias guardadas se siguen mostrando", "Las 3 convocatorias de ejemplo",
            f"{sum(code in html for code in ('900001', '900002', '900003'))} de 3",
            all(code in html for code in ("900001", "900002", "900003")))

    # ---------------------------------------------------------------- 3. SEACE no responde
    original = bases_download.open_bases

    def seace_caido(url):
        raise bases_download.BasesUnavailable("el SEACE no respondió")

    bases_download.open_bases = seace_caido
    try:
        r = nuevo_cliente().get("/convocatorias/900001/bases")
    finally:
        bases_download.open_bases = original
    v.check("SEACE caído", "Descargar las bases de una convocatoria", "Aviso del fallo (no HTTP 500)",
            f"HTTP {r.status_code}; {'muestra' if 'No pudimos obtener las bases' in rc.texto(r) else 'no muestra'} el aviso",
            no_es_500(r) and r.status_code != 500 and "No pudimos obtener las bases" in rc.texto(r))

    # ---------------------------------------------------------------- 4. Base de convocatorias no responde
    caida = db.make_session_factory(db.make_engine("sqlite:////ruta/que/no/existe/convocatorias.sqlite3"))
    tenders.use_session_factory(caida)
    try:
        cliente = nuevo_cliente()
        r = cliente.get("/convocatorias")
        v.check("Base de convocatorias caída", "Listado de convocatorias", "HTTP 200 con aviso de que la base no respondió",
                f"HTTP {r.status_code}; {'avisa' if 'No pudimos consultar las convocatorias' in rc.texto(r) else 'no avisa'}",
                r.status_code == 200 and "No pudimos consultar las convocatorias" in rc.texto(r))
        r = cliente.get("/convocatorias/estado")
        cuerpo = r.get_json(silent=True) or {}
        v.check("Base de convocatorias caída", "Estado de la base (JSON)", "HTTP 503 con el motivo",
                f"HTTP {r.status_code}; motivo «{cuerpo.get('reason')}»", r.status_code == 503 and cuerpo.get("reason"))
        r = cliente.get("/panorama")
        v.check("Base de convocatorias caída", "Panorama del mercado (datos históricos)", "HTTP 200", f"HTTP {r.status_code}",
                r.status_code == 200)
    finally:
        tenders.use_session_factory(convocatorias)

    # ---------------------------------------------------------------- 5. Base de cuentas no responde
    from app import app
    sana = app.config["ACCOUNTS_SESSION_FACTORY"]
    app.config["ACCOUNTS_SESSION_FACTORY"] = db.make_session_factory(db.make_engine("sqlite:////ruta/que/no/existe/cuentas.sqlite3"))
    try:
        r = nuevo_cliente().post("/ingresar", data={"email": "gemini@prueba.test", "password": rc.CLAVE})
        v.check("Base de cuentas caída", "Ingresar con una cuenta", "Aviso de servicio no disponible (HTTP 503, no 500)",
                f"HTTP {r.status_code}; {'avisa' if 'No pudimos acceder a su cuenta' in rc.texto(r) else 'no avisa'}",
                r.status_code == 503 and "No pudimos acceder a su cuenta" in rc.texto(r))
        r = c.get("/perfil")
        v.check("Base de cuentas caída", "Abrir el perfil con la sesión iniciada", "Aviso de servicio no disponible (HTTP 503, no 500)",
                f"HTTP {r.status_code}", r.status_code == 503)
        r = nuevo_cliente().get("/panorama")
        v.check("Base de cuentas caída", "Panorama del mercado sin sesión", "HTTP 200", f"HTTP {r.status_code}", r.status_code == 200)
    finally:
        app.config["ACCOUNTS_SESSION_FACTORY"] = sana

    r = c.get("/perfil")
    v.check("Recuperación", "Perfil cuando la base de cuentas vuelve", "HTTP 200 con la misma sesión", f"HTTP {r.status_code}",
            r.status_code == 200)

sys.exit(v.guardar(extra={"fecha_prueba": datetime.now(timezone.utc).isoformat(timespec="seconds")}))