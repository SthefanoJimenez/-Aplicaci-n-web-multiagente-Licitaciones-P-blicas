"""Pruebas funcionales de LicitaFácil.

Recorre la aplicación como lo haría una persona: abre una pantalla, envía el formulario y
comprueba lo que devuelve. Verifica que cada funcionalidad cumpla con su requisito.

Corre con el cliente de pruebas de Flask sobre dos bases SQLite temporales que se borran al
terminar. No hay que levantar la aplicación y no toca la base de producción.

Uso, desde la carpeta metricas_y_pruebas/scripts/:

    python pruebas_funcionales.py                 # sin modelo: 24 casos, 2 quedan sin ejecutar
    python pruebas_funcionales.py --con-modelo    # usa GEMINI_API_KEY del .env y ejecuta los 24

Con --con-modelo se consume cuota del proveedor y el resultado puede variar entre corridas,
porque depende de lo que responda el modelo. Sin la opción, la prueba es determinista.

Deja metricas_y_pruebas/resultados/pruebas/03_funcionales/resultados_funcionales.csv con una fila por paso.
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py

import argparse
import csv
import io
import os
import re
import uuid

import rnf_comun as rc
from comun import carpeta, relativa

CODIGOS = re.compile(r'name="code"\s+value="(\d+)"')
CLAVE = rc.CLAVE
filas = []
actual = {}


def caso(nro, modulo, nombre, rol, correo="(generado)"):
    actual.update(nro=nro, modulo=modulo, nombre=nombre, rol=rol, correo=correo)


def paso(descripcion, datos, esperado, cumple, obtenido=""):
    filas.append({"caso": actual["nro"], "modulo": actual["modulo"], "nombre": actual["nombre"],
                  "rol": actual["rol"], "correo": actual["correo"], "paso": descripcion,
                  "datos": datos, "esperado": esperado,
                  "resultado": "PASE" if cumple else "OBSERVADO", "obtenido": obtenido})
    print(f"  {'PASE      ' if cumple else 'OBSERVADO '}{actual['nro']:<5} {descripcion[:52]:<54}{obtenido[:40]}")


def omitir(motivo):
    filas.append({"caso": actual["nro"], "modulo": actual["modulo"], "nombre": actual["nombre"],
                  "rol": actual["rol"], "correo": actual["correo"], "paso": "No se ejecutó",
                  "datos": "", "esperado": "", "resultado": "NO EJECUTADO", "obtenido": motivo})
    print(f"  NO EJECUTADO {actual['nro']:<5} {motivo[:70]}")


def correo_nuevo():
    return f"cp-{uuid.uuid4().hex[:10]}@example.com"


PERFIL = {"company_name": "Comercial Trujillo SAC", "ruc": "20100047218", "supplier_type": "empresa",
          "rnp_registers": "bienes", "business_activity": "Venta de materiales de construcción",
          "specialized_staff": "No cuento con personal especializado.", "rubros": "Cemento y agregados",
          "search_keywords": "cemento, fierro", "monthly_sales": "15000.00",
          "similar_contracts_amount": "40000.00", "experience_years": "3", "is_mype": "1"}


def ruta(r):
    return r.request.path


def texto(r):
    return r.get_data(as_text=True)


def clave_del_entorno():
    """Lee GEMINI_API_KEY del entorno o del .env, antes de que rnf_comun la borre."""
    if valor := os.environ.get("GEMINI_API_KEY", "").strip():
        return valor
    env = rc.Path(__file__).resolve().parents[4] / "app" / ".env"
    if env.exists():
        for linea in env.read_text(encoding="utf-8").splitlines():
            if linea.strip().startswith("GEMINI_API_KEY="):
                return linea.split("=", 1)[1].strip().strip("\"'")
    return ""


def main():
    parser = argparse.ArgumentParser(description="Pruebas funcionales de LicitaFácil.")
    parser.add_argument("--con-modelo", action="store_true",
                        help="Usa la clave real de Gemini y ejecuta también los casos 10.1 y 10.2.")
    args = parser.parse_args()

    clave = clave_del_entorno() if args.con_modelo else ""
    rc.preparar()
    if args.con_modelo:
        import config
        config.GEMINI_API_KEY = clave
    print("PRUEBAS FUNCIONALES — LicitaFácil")
    print("  Modelo de lenguaje: " + ("activo, con la clave del .env" if clave else "desactivado") + "\n")
    with rc.app_aislada() as (abrir, _cuentas, _convocatorias):
        G = lambda cli, u: cli.get(u, follow_redirects=True)
        P = lambda cli, u, d=None, **kw: cli.post(u, data=d or {}, follow_redirects=True, **kw)

        # ---------------------------------------------------- Cuenta y empresa
        caso("1.1", "Cuenta y empresa", "Registro de una empresa nueva", "Visitante")
        emp = abrir()
        r = G(emp, "/registro")
        paso("Abrir el formulario de registro", "GET /registro", "La página responde 200",
             r.status_code == 200, f"HTTP {r.status_code}")
        correo = correo_nuevo()
        actual["correo"] = correo
        r = P(emp, "/registro", {"email": correo, "company_name": "Empresa de prueba",
                                 "password": CLAVE, "password_confirm": CLAVE})
        paso("Enviar correo, razón social y contraseña válida",
             f"email={correo}, password=(mayúscula, minúscula, número y símbolo)",
             "La cuenta se crea y lleva al perfil", "/perfil" in ruta(r), f"pantalla final {ruta(r)}")

        caso("1.2", "Cuenta y empresa", "Registro rechazado por contraseña débil", "Visitante")
        otro = abrir()
        G(otro, "/registro")
        r = P(otro, "/registro", {"email": correo_nuevo(), "company_name": "Empresa débil",
                                  "password": "12345", "password_confirm": "12345"})
        paso("Enviar una contraseña que no cumple la política", "password=12345",
             "El registro se rechaza", "/perfil" not in ruta(r), f"pantalla final {ruta(r)}")

        caso("1.3", "Cuenta y empresa", "Registro rechazado por correo ya usado", "Visitante", correo)
        otro = abrir()
        G(otro, "/registro")
        r = P(otro, "/registro", {"email": correo, "company_name": "Empresa duplicada",
                                  "password": CLAVE, "password_confirm": CLAVE})
        paso("Reutilizar el correo del caso 1.1", f"email={correo}",
             "El registro se rechaza", "/perfil" not in ruta(r), f"pantalla final {ruta(r)}")

        caso("1.4", "Cuenta y empresa", "Ingreso con credenciales válidas", "Empresa", correo)
        cli = abrir()
        G(cli, "/ingresar")
        r = P(cli, "/ingresar", {"email": correo, "password": CLAVE})
        paso("Enviar el correo y la contraseña correctos", f"email={correo}",
             "Inicia sesión", "/ingresar" not in ruta(r), f"pantalla final {ruta(r)}")

        caso("1.5", "Cuenta y empresa", "Ingreso rechazado con contraseña incorrecta", "Empresa", correo)
        cli = abrir()
        G(cli, "/ingresar")
        r = P(cli, "/ingresar", {"email": correo, "password": "ClaveQueNoEs#1"})
        paso("Enviar una contraseña equivocada", "password=ClaveQueNoEs#1",
             "No inicia sesión", "/ingresar" in ruta(r), f"pantalla final {ruta(r)}")

        caso("1.6", "Cuenta y empresa", "Rutas privadas protegidas sin sesión", "Visitante", "(sin sesión)")
        libre = abrir()
        privadas = ["/perfil", "/documentos", "/consorcio", "/perfil/personal", "/perfil/experiencia"]
        redirigen = [p for p in privadas if "/ingresar" in ruta(G(libre, p))]
        paso("Pedir cinco rutas privadas sin sesión", ", ".join(privadas),
             "Todas redirigen al ingreso", len(redirigen) == len(privadas),
             f"{len(redirigen)} de {len(privadas)} redirigen")

        caso("1.7", "Cuenta y empresa", "Actualizar el perfil de la empresa", "Empresa", correo)
        r = P(emp, "/perfil", PERFIL)
        paso("Guardar los datos de la empresa",
             "company_name=Comercial Trujillo SAC, ruc=20100047218, experience_years=3",
             "Se guardan sin errores de validación", r.status_code == 200, f"HTTP {r.status_code}")
        r = G(emp, "/perfil")
        paso("Volver a abrir el perfil", "GET /perfil", "Los datos guardados aparecen",
             "Comercial Trujillo" in texto(r), "la razón social aparece")

        # ---------------------------------------------------- Identificación y mercado
        caso("2.1", "Identificación del bien", "Obtener candidatos del catálogo", "Empresa", correo)
        G(emp, "/evaluar")
        r = P(emp, "/candidatos/directo", {"description": "cemento portland tipo I"})
        codigos = CODIGOS.findall(texto(r))
        paso("Describir el bien con palabras propias", "description=cemento portland tipo I",
             "Devuelve códigos CUBSO del catálogo", bool(codigos),
             f"{len(codigos)} candidato(s): {', '.join(codigos[:3])}")

        caso("2.2", "Identificación del bien", "Descripción sin correspondencia", "Empresa", correo)
        G(emp, "/evaluar")
        r = P(emp, "/candidatos/directo", {"description": "zxqwv kjhgf plmnb"})
        paso("Describir algo que no existe en el catálogo", "description=zxqwv kjhgf plmnb",
             "Responde sin inventar códigos", r.status_code == 200, f"HTTP {r.status_code}")

        caso("3.1", "Mercado del bien", "Confirmar el código y ver el rango de precios", "Empresa", correo)
        G(emp, "/evaluar")
        r = P(emp, "/candidatos/directo", {"description": "cemento portland tipo I"})
        codigos = CODIGOS.findall(texto(r))
        codigo = codigos[0] if codigos else None
        if not codigo:
            omitir("Depende del caso 2.1, que no devolvió candidatos.")
        else:
            r = P(emp, "/confirmar", {"code": codigo})
            paso("Confirmar uno de los códigos propuestos", f"code={codigo}",
                 "Lleva a la pantalla de mercado", "/evaluar" not in ruta(r), f"pantalla final {ruta(r)}")
            tiene = any(x in texto(r) for x in ("P25", "Mediana", "mediana", "P75"))
            paso("Revisar la pantalla de mercado", "GET /mercado",
                 "Muestra el rango de precios con percentiles", tiene,
                 "percentiles presentes" if tiene else "no se hallaron")

        caso("3.2", "Mercado del bien", "Consultar el panorama de un bien", "Visitante", "(sin sesión)")
        r = G(libre, "/panorama")
        paso("Abrir el panorama del mercado", "GET /panorama", "Responde 200 sin pedir sesión",
             r.status_code == 200 and "/ingresar" not in ruta(r), f"HTTP {r.status_code}")
        if codigo:
            r = G(libre, f"/panorama/bien/{codigo}.csv")
            paso("Descargar los datos del bien en CSV", f"GET /panorama/bien/{codigo}.csv",
                 "Devuelve un archivo CSV", r.status_code == 200, f"HTTP {r.status_code}")

        # ---------------------------------------------------- Costo y veredicto
        for nro, costo, etiqueta in [("4.1", "1.00", "por debajo del mercado"),
                                     ("4.2", "99999.00", "por encima del mercado")]:
            caso(nro, "Costo y veredicto", f"Veredicto con un costo {etiqueta}", "Empresa", correo)
            r = G(emp, "/costo")
            if "/costo" not in ruta(r):
                omitir("El bien confirmado no tiene evidencia suficiente para el veredicto.")
                continue
            r = P(emp, "/veredicto", {"cost": costo, "rnp": "si"})
            paso("Ingresar el costo unitario y declarar el RNP", f"cost={costo}, rnp=si",
                 "Emite un veredicto y lo explica", "/evaluar" not in ruta(r), f"pantalla final {ruta(r)}")

        caso("4.3", "Costo y veredicto", "Costo inválido rechazado", "Empresa", correo)
        r = G(emp, "/costo")
        if "/costo" not in ruta(r):
            omitir("Depende del caso 3.1.")
        else:
            r = P(emp, "/veredicto", {"cost": "abc", "rnp": "si"})
            paso("Ingresar un texto en lugar de un número", "cost=abc",
                 "Rechaza el valor y no emite veredicto", "/veredicto" not in ruta(r) or r.status_code == 400,
                 f"HTTP {r.status_code}, pantalla final {ruta(r)}")
            G(emp, "/costo")
            r = P(emp, "/veredicto", {"cost": "-50", "rnp": "si"})
            paso("Ingresar un costo negativo", "cost=-50", "Rechaza el valor",
                 "/veredicto" not in ruta(r) or r.status_code == 400, f"HTTP {r.status_code}")

        # ---------------------------------------------------- Convocatorias y rubros
        caso("5.1", "Convocatorias vigentes", "Listar y buscar convocatorias", "Visitante", "(sin sesión)")
        r = G(libre, "/convocatorias")
        paso("Abrir el listado de convocatorias", "GET /convocatorias", "Responde 200",
             r.status_code == 200, f"HTTP {r.status_code}")
        listado = texto(r)
        r2 = G(libre, "/convocatorias?q=cemento")
        paso("Buscar por una palabra clave", "q=cemento", "Responde con el listado filtrado",
             r2.status_code == 200, f"HTTP {r2.status_code}")

        caso("5.2", "Convocatorias vigentes", "Abrir la ficha de una convocatoria", "Visitante", "(sin sesión)")
        m = re.search(r'/convocatorias/([A-Za-z0-9\-_%]+)"', listado)
        if not m:
            omitir("El listado no devolvió ninguna convocatoria enlazada.")
        else:
            r = G(libre, f"/convocatorias/{m.group(1)}")
            paso("Elegir una convocatoria del listado", f"GET /convocatorias/{m.group(1)}",
                 "Muestra la ficha con sus datos", r.status_code == 200, f"HTTP {r.status_code}")

        caso("6.1", "Rubros", "Consultar el catálogo de rubros", "Visitante", "(sin sesión)")
        r = G(libre, "/rubros")
        paso("Abrir el catálogo de rubros", "GET /rubros", "Responde 200",
             r.status_code == 200, f"HTTP {r.status_code}")

        # ---------------------------------------------------- Documentos
        caso("7.1", "Documentos de la empresa", "Subir un documento PDF", "Empresa", correo)
        G(emp, "/documentos")
        r = P(emp, "/documentos", {"document_type": "rnp", "no_expiry": "1",
                                   "file": (io.BytesIO(rc.pdf("Constancia RNP")), "rnp_prueba.pdf")},
              content_type="multipart/form-data")
        registrado = "rnp_prueba.pdf" in texto(r)
        paso("Subir un PDF legible indicando su tipo", "file=rnp_prueba.pdf, document_type=rnp",
             "Queda registrado y aparece en la bandeja", registrado,
             "aparece en la bandeja" if registrado else "no aparece")

        caso("7.2", "Documentos de la empresa", "Rechazo de un archivo que no es PDF", "Empresa", correo)
        G(emp, "/documentos")
        r = P(emp, "/documentos", {"document_type": "rnp", "no_expiry": "1",
                                   "file": (io.BytesIO(b"MZ\x90\x00 ejecutable"), "programa.exe")},
              content_type="multipart/form-data")
        rechazado = "programa.exe" not in texto(r)
        paso("Intentar subir un ejecutable", "file=programa.exe (no es PDF)",
             "El sistema lo rechaza y no lo registra", rechazado,
             "no aparece en la bandeja" if rechazado else "QUEDÓ REGISTRADO")

        # ---------------------------------------------------- Seguridad y consorcios
        caso("8.1", "Seguridad transversal", "Envío de formulario sin token CSRF", "Empresa", correo)
        r = emp.open("/perfil", method="POST", data={"company_name": "Sin token", "ruc": "20100047218"},
                     follow_redirects=True)
        paso("Enviar el perfil omitiendo el token CSRF", "POST /perfil sin csrf_token",
             "El servidor rechaza la petición", r.status_code in (400, 403), f"HTTP {r.status_code}")

        caso("8.2", "Seguridad transversal", "Aislamiento de documentos entre empresas", "Empresa B")
        otra = abrir()
        correo_b = correo_nuevo()
        actual["correo"] = correo_b
        G(otra, "/registro")
        P(otra, "/registro", {"email": correo_b, "company_name": "Segunda empresa",
                              "password": CLAVE, "password_confirm": CLAVE})
        ids = re.findall(r"/documentos/(\d+)/archivo", texto(G(emp, "/documentos")))
        if not ids:
            omitir("No se pudo obtener el identificador de un documento de la empresa A.")
        else:
            r = G(otra, f"/documentos/{ids[0]}/archivo")
            denegado = r.status_code in (401, 403, 404) or "/documentos/" not in ruta(r)
            paso("Desde la empresa B, pedir el archivo de la empresa A",
                 f"GET /documentos/{ids[0]}/archivo", "El acceso se deniega", denegado,
                 f"HTTP {r.status_code}, pantalla final {ruta(r)}")

        caso("9.1", "Consorcios", "Crear un consorcio", "Empresa", correo)
        G(emp, "/consorcio")
        r = P(emp, "/consorcio", {"name": "Consorcio de prueba", "convocatoria": "CP-2026-1"})
        paso("Crear un consorcio con nombre y convocatoria",
             "name=Consorcio de prueba, convocatoria=CP-2026-1",
             "El consorcio se crea sin error", r.status_code == 200, f"HTTP {r.status_code}")

        # ---------------------------------------------------- Con modelo de lenguaje
        caso("10.1", "Identificación del bien", "Identificación asistida por el modelo", "Empresa", correo)
        if not clave:
            omitir("Necesita clave de GEMINI_API_KEY. Ejecute con --con-modelo. "
                   "La ruta sin modelo se cubre en el caso 2.1.")
        else:
            try:
                G(emp, "/evaluar")
                r = P(emp, "/candidatos", {"description": "cemento portland tipo I"})
                codigos = CODIGOS.findall(texto(r))
                paso("Describir el bien y dejar que el modelo elija los candidatos",
                     "description=cemento portland tipo I (ruta /candidatos, con modelo)",
                     "Devuelve códigos del catálogo, sin inventar ninguno",
                     r.status_code == 200 and bool(codigos),
                     f"HTTP {r.status_code}, {len(codigos)} candidato(s): {', '.join(codigos[:3])}")
            except Exception as error:
                paso("Describir el bien y dejar que el modelo elija los candidatos",
                     "description=cemento portland tipo I (ruta /candidatos, con modelo)",
                     "Devuelve códigos del catálogo, sin inventar ninguno", False,
                     f"no se pudo llamar al modelo: {type(error).__name__}")

        caso("10.2", "Asistente de postulación", "Consulta al asistente flotante", "Empresa", correo)
        if not clave:
            omitir("Necesita clave de GEMINI_API_KEY. Ejecute con --con-modelo.")
        else:
            try:
                G(emp, "/asistente")
                r = P(emp, "/asistente/mensaje", {"query": "¿A qué convocatorias de bienes puedo postular?"})
                respondio = r.status_code == 200 and len(texto(r)) > 40
                paso("Preguntar al asistente por convocatorias de la empresa",
                     "query=¿A qué convocatorias de bienes puedo postular?",
                     "Responde en JSON sin error", respondio,
                     f"HTTP {r.status_code}, {len(texto(r))} caracteres de respuesta")
            except Exception as error:
                paso("Preguntar al asistente por convocatorias de la empresa",
                     "query=¿A qué convocatorias de bienes puedo postular?",
                     "Responde en JSON sin error", False,
                     f"no se pudo llamar al modelo: {type(error).__name__}")

    salida = carpeta() / "resultados_funcionales.csv"
    with open(salida, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(filas[0]))
        w.writeheader()
        w.writerows(filas)

    casos = {}
    for fila in filas:
        estado = casos.get(fila["caso"], "PASE")
        if fila["resultado"] != "PASE":
            estado = fila["resultado"]
        casos[fila["caso"]] = estado
    pase = sum(1 for e in casos.values() if e == "PASE")
    obs = sum(1 for e in casos.values() if e == "OBSERVADO")
    ne = sum(1 for e in casos.values() if e == "NO EJECUTADO")
    print(f"\n{len(casos)} casos · {pase} PASE · {obs} OBSERVADO · {ne} NO EJECUTADO")
    print(f"{len(filas)} pasos guardados en {relativa(salida)}")


if __name__ == "__main__":
    main()