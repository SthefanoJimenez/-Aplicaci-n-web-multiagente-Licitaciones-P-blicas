"""Pruebas unitarias de LicitaFácil.

Cada caso llama a una sola función con datos preparados y compara su resultado con el esperado, sin red, sin
base de datos y sin Gemini. Al final ejecuta con pytest los archivos de pruebas unitarias del repositorio y
registra cuántas pasan.

Uso (desde la carpeta app/):
    python pruebas_tesis/unitarias.py
    python pruebas_tesis/unitarias.py --sin-pytest     # solo los casos de este script
"""
import argparse
import re
import subprocess
import sys
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import REPO_DIR, Informe, NoDisponible, pdf  # noqa: E402

LOCAL = "Llamada directa a la función con datos preparados; sin red, base de datos ni modelo de lenguaje."


def pu01_costo(informe):
    from agents import evaluator
    with informe.caso("PU-01", "Lectura del costo unitario (evaluator.parse_cost)", caso_uso="UC-11", area="Mercado",
                      metodo="Prueba unitaria con datos tabulados", modulos=["agents/evaluator.py"], entorno=LOCAL) as caso:
        for texto, esperado in [("30.5", 30.5), ("30,50", 30.5), ("12,503", 12.503), ("1,234.50", 1234.5),
                                ("S/ 28.10", 28.1), (" 7 ", 7.0)]:
            got = evaluator.parse_cost(texto)
            caso.paso(f"«{texto}»", esperado, got, abs(got - esperado) < 1e-9)
        for texto in ["", "abc", "0", "-5", "1e12", "12..5"]:
            try:
                got = f"devolvió {evaluator.parse_cost(texto)}"
                ok = False
            except evaluator.InvalidCost as e:
                got, ok = f"InvalidCost: {e}", True
            caso.paso(f"«{texto}»", "Lanza InvalidCost con un mensaje para el usuario", got, ok)


def pu02_validar_codigos(informe):
    from agents import classifier
    from services import data
    with informe.caso("PU-02", "Validación de códigos CUBSO (classifier.validate)", caso_uso="UC-12", area="Mercado",
                      metodo="Prueba unitaria", modulos=["agents/classifier.py"], entorno=LOCAL) as caso:
        cemento = 12771 if 12771 in data.VALID_CODES else sorted(data.VALID_CODES)[0]
        valid, disc = classifier.validate([cemento, 99999999, cemento, "texto"])
        caso.paso(f"[{cemento}, 99999999, {cemento}, «texto»]", f"válidos [{cemento}] · descartados [99999999, 'texto']",
                  f"válidos {valid} · descartados {disc}", valid == [cemento] and disc == [99999999, "texto"])


def pu03_formato_bases(informe):
    from services import bases_download
    with informe.caso("PU-03", "Formato real de las bases (bases_download.detect_kind)", caso_uso="UC-04",
                      area="Convocatorias", metodo="Prueba unitaria", modulos=["services/bases_download.py"],
                      entorno=LOCAL) as caso:
        casos = [("Primeros bytes de un PDF", pdf()[:8192], "pdf"),
                 ("ZIP con «word/» (DOCX)", b"PK\x03\x04" + b"\x00" * 30 + b"word/document.xml", "docx"),
                 ("ZIP con «xl/» (XLSX)", b"PK\x03\x04" + b"\x00" * 30 + b"xl/workbook.xml", "xlsx"),
                 ("ZIP común", b"PK\x03\x04" + b"\x00" * 100 + b"bases.pdf", "zip"),
                 ("RAR", b"Rar!\x1a\x07\x00" + b"\x00" * 20, "rar"),
                 ("Word 97-2003 (.doc)", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1" + b"\x00" * 20, "doc"),
                 ("Página HTML", b"<!DOCTYPE html><html>", None)]
        for entrada, contenido, esperado in casos:
            got = bases_download.detect_kind(contenido)
            caso.paso(entrada, esperado, got, got == esperado)


def pu04_raices(informe):
    from services import experience
    with informe.caso("PU-04", "Raíces de palabras de la experiencia (experience.stem)", caso_uso="UC-18",
                      area="Cuenta y empresa", metodo="Prueba unitaria", modulos=["services/experience.py"],
                      entorno=LOCAL) as caso:
        for palabra, esperado in [("monitoreo", "monitore"), ("monitores", "monitor"), ("cámaras", "cámar"),
                                  ("servidores", "servidor"), ("fotovoltaicos", "fotovoltaic")]:
            got = experience.stem(palabra)
            caso.paso(f"«{palabra}»", esperado, got, got == esperado)
        diferentes = experience.stem("monitoreo") != experience.stem("monitores")
        caso.paso("«monitoreo» frente a «monitores»", "Raíces distintas (no se confunden)",
                  "distintas" if diferentes else "iguales", diferentes)


def pu05_parecido(informe):
    from services import experience
    with informe.caso("PU-05", "Parecido entre un contrato y una convocatoria (experience.best_match)",
                      caso_uso="UC-14, UC-18", area="Elegibilidad y asistente", metodo="Prueba unitaria",
                      modulos=["services/experience.py"], entorno=LOCAL) as caso:
        terms = experience.search_terms("", [{"description": "SERVICIO DE MONITOREO DE VEHICULOS VIA GPS",
                                              "category": "servicios", "amount": Decimal("87000")}])
        for titulo, esperado in [("SERVICIO DE MONITOREO SATELITAL GPS DE UNIDADES", True),
                                 ("CONTRATACION DEL SERVICIO DE MONITOREO VEHICULAR", True),
                                 ("ADQUISICION DE MONITORES DE FUNCIONES VITALES", False),
                                 ("ADQUISICION DE COMBUSTIBLE DIESEL B5", False)]:
            got = bool(experience.best_match({"title": titulo}, terms))
            caso.paso(f"Contrato «monitoreo vehicular GPS» frente a «{titulo}»",
                      "se parece" if esperado else "no se parece", "se parece" if got else "no se parece",
                      got == esperado)


def pu06_union_fragmentos(informe):
    from services import requirements
    with informe.caso("PU-06", "Unión de fragmentos de las bases sin texto repetido (requirements.merge_chunks)",
                      caso_uso="UC-03", area="Convocatorias", metodo="Prueba unitaria",
                      modulos=["services/requirements.py"], entorno=LOCAL) as caso:
        a = "REQUISITOS DE CALIFICACIÓN\nA. Experiencia del postor en la especialidad: monto facturado acumulado equivalente"
        solape = " a S/ 150,000.00 por la venta de bienes iguales o similares al objeto de la convocatoria"
        b = solape + " durante los ocho años anteriores a la fecha de presentación de ofertas."
        blocks = requirements.merge_chunks([(3, a + solape), (3, b)])
        unido = "\n".join(x.text for x in blocks)
        veces = unido.count("S/ 150,000.00")
        caso.paso("Dos fragmentos que comparten ~90 caracteres", "La cifra S/ 150,000.00 aparece una sola vez",
                  f"aparece {veces} vez/veces", veces == 1)


def pu07_postulable(informe):
    from services import ocds_source
    with informe.caso("PU-07", "Procedimientos en los que se puede postular (ocds_source.is_postulable)",
                      caso_uso="UC-16", area="Actualización de convocatorias", metodo="Prueba unitaria",
                      modulos=["services/ocds_source.py"], entorno=LOCAL) as caso:
        for metodo, esperado in [("Licitación Pública", True), ("Concurso Público Abreviado", True),
                                 ("Subasta Inversa Electrónica", True), ("Contratación Directa", False),
                                 ("Comparación de Precios", False), ("Adjudicación Simplificada", False),
                                 ("Acuerdo Marco", False), (None, True)]:
            got = ocds_source.is_postulable(metodo)
            caso.paso(f"Procedimiento «{metodo}»", "postulable" if esperado else "no postulable",
                      "postulable" if got else "no postulable", got == esperado)


def pu08_ruc(informe):
    from services import accounts
    with informe.caso("PU-08", "Formato del RUC (accounts.valid_ruc)", caso_uso="UC-07", area="Cuenta y empresa",
                      metodo="Prueba unitaria", modulos=["services/accounts.py"], entorno=LOCAL) as caso:
        for ruc, esperado in [("20123456789", True), ("10456789012", True), ("2012345678", False),
                              ("201234567890", False), ("20-12345678", False), ("２０１２３４５６７８９", False)]:
            got = accounts.valid_ruc(ruc)
            caso.paso(f"«{ruc}»", "válido" if esperado else "inválido", "válido" if got else "inválido", got == esperado)


def pu09_numeros_bases(informe):
    from services import bases_facts
    with informe.caso("PU-09", "Cifras escritas en el texto de las bases (bases_facts.numbers_in)", caso_uso="UC-17",
                      area="Actualización de convocatorias", metodo="Prueba unitaria",
                      modulos=["services/bases_facts.py"], entorno=LOCAL) as caso:
        texto = "Monto facturado: S/ 1 250 000.00 en los últimos ocho años; personal: dos ingenieros; 1.250,50 soles."
        found = bases_facts.numbers_in(texto)
        for valor in [Decimal("1250000"), Decimal("2"), Decimal("1250.5")]:
            caso.paso(f"Buscar {valor} en «{texto}»", "Lo encuentra", "lo encuentra" if valor in found else "no",
                      valor in found)


def pu10_suite(informe, correr):
    with informe.caso("PU-10", "Pruebas automáticas del repositorio sobre estas funciones (pytest)", area="Todo el sistema",
                      metodo="Ejecución automática con pytest",
                      modulos=["app/tests/test_hu005_hu006.py", "test_hu001.py", "test_hu007.py", "test_requisitos.py",
                               "test_taller_s14.py", "test_caja_blanca_reglas.py (si existe)"],
                      entorno="python -m pytest sobre los archivos indicados.") as caso:
        if not correr:
            raise NoDisponible("Omitido con --sin-pytest.")
        tests = REPO_DIR / "app" / "tests"
        files = [f for f in ["test_hu005_hu006.py", "test_hu001.py", "test_hu007.py", "test_requisitos.py",
                             "test_taller_s14.py", "test_caja_blanca_reglas.py"] if (tests / f).exists()]
        for f in files:
            run = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"app/tests/{f}"],
                                 cwd=REPO_DIR, capture_output=True, text=True, timeout=900)
            last = (run.stdout.strip().splitlines() or ["(sin salida)"])[-1]
            last = re.sub(r"\s+in [\d.]+s.*$", "", last)
            caso.paso(f"pytest {f}", "Todas pasan", last, run.returncode == 0)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sin-pytest", action="store_true", help="no ejecuta los archivos de pytest")
    options = parser.parse_args()
    informe = Informe("unitarias", "Pruebas unitarias",
                      "Cada función se prueba aislada, con entradas preparadas y resultado esperado conocido.")
    for prueba in (pu01_costo, pu02_validar_codigos, pu03_formato_bases, pu04_raices, pu05_parecido,
                   pu06_union_fragmentos, pu07_postulable, pu08_ruc, pu09_numeros_bases):
        prueba(informe)
    pu10_suite(informe, not options.sin_pytest)
    return informe.guardar()


if __name__ == "__main__":
    sys.exit(main())