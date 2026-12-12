"""Pruebas de caja blanca de LicitaFácil.

Los casos se diseñan mirando el código: se identifica cada camino de las funciones de decisión (complejidad
ciclomática V(G) = decisiones + 1) y se ejecuta un caso por camino, incluidos los límites donde el camino cambia.
Al final se mide la cobertura de sentencias y ramas de toda la suite con pytest-cov.

Uso (desde la carpeta app/):
    python pruebas_tesis/caja_blanca.py
    python pruebas_tesis/caja_blanca.py --sin-cobertura     # omite la medición de cobertura (unos 2 minutos)

No llama a Gemini ni a ninguna base de datos (salvo la suite de pytest, que usa SQLite temporal).
Para la cobertura: pip install pytest pytest-cov
"""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import APP_DIR, REPO_DIR, Informe, NoDisponible  # noqa: E402


def cb01_reglas(informe):
    import rules
    with informe.caso("CB-01", "Tabla de reglas del veredicto (rules.py)", caso_uso="UC-11, UC-13", area="Mercado",
                      metodo="Cobertura de caminos (V(G) por función)",
                      modulos=["rules.py: dispersion_level, confidence_level, evidence_result, verdict"],
                      entorno="Llamada directa a las funciones, sin red ni base de datos.") as caso:
        caso.nota("V(G): dispersion_level = 3, confidence_level = 2 (con 3 niveles de dispersión en cada rama), "
                  "evidence_result = 3, verdict = 3.")
        for iqr, exp, camino in [(0.25, "low", "iqr ≤ 0.25 (límite)"), (0.26, "medium", "0.25 < iqr ≤ 0.50"),
                                 (0.50, "medium", "iqr = 0.50 (límite)"), (0.51, "high", "iqr > 0.50")]:
            got = rules.dispersion_level(iqr)
            caso.paso(f"dispersion_level · camino {camino} · iqr = {iqr}", exp, got, got == exp)
        for n, iqr, exp in [(30, .10, "high"), (30, .40, "medium"), (30, .80, "low"),
                            (29, .10, "medium"), (29, .40, "low"), (29, .80, "low")]:
            got = rules.confidence_level(n, iqr)
            rama = "n ≥ 30" if n >= 30 else "n < 30"
            caso.paso(f"confidence_level · rama {rama} · n = {n}, iqr = {iqr}", exp, got, got == exp)
        for n, exp in [(4, rules.NO_EVIDENCE), (5, rules.INSUFFICIENT_EVIDENCE), (9, rules.INSUFFICIENT_EVIDENCE),
                       (10, rules.WITH_VERDICT)]:
            got = rules.evidence_result(n)
            caso.paso(f"evidence_result · n = {n}", exp, got, got == exp)
        for cost, exp in [(9.99, rules.PARTICIPATE), (10, rules.PARTICIPATE_WITH_CAUTION),
                          (20, rules.PARTICIPATE_WITH_CAUTION), (20.01, rules.NOT_PROFITABLE)]:
            got = rules.verdict(cost, p25=10, p75=20)
            caso.paso(f"verdict · costo = {cost} con P25 = 10 y P75 = 20", exp, got, got == exp)


def cb02_validacion_codigos(informe):
    from agents import classifier
    from services import data
    with informe.caso("CB-02", "Validación de los códigos que propone el modelo (classifier.validate)",
                      caso_uso="UC-12", area="Mercado", metodo="Cobertura de caminos (V(G) = 5)",
                      modulos=["agents/classifier.py: validate"],
                      entorno="Lista de códigos simulada; el catálogo CUBSO real del repositorio.") as caso:
        valid_codes = sorted(data.VALID_CODES)[:4]
        a, b, c, d = valid_codes
        casos = [
            ("Camino 1: el código no es un número («texto»)", ["texto"], [], ["texto"]),
            ("Camino 2: el código no existe en el catálogo (1)", [1], [], [1]),
            ("Camino 3: código válido repetido", [a, a], [a], []),
            ("Camino 4: código válido", [a], [a], []),
            ("Camino 5: más de 3 válidos (se recortan a 3)", [a, b, c, d], [a, b, c], []),
        ]
        for camino, entrada, exp_valid, exp_disc in casos:
            valid, disc = classifier.validate(entrada)
            caso.paso(f"{camino} · entrada {entrada}", f"válidos {exp_valid} · descartados {exp_disc}",
                      f"válidos {valid} · descartados {disc}", valid == exp_valid and disc == exp_disc)


def cb03_aristas(informe):
    import orchestrator
    import rules
    with informe.caso("CB-03", "Aristas condicionales del orquestador (LangGraph)", caso_uso="UC-11", area="Mercado",
                      metodo="Cobertura de decisiones (cada arista del grafo)",
                      modulos=["orchestrator.py: has_candidates, evidence_level"],
                      entorno="Estados del grafo simulados.") as caso:
        for state, exp in [({"candidates": [1]}, "with_candidates"), ({"candidates": []}, "without_candidates")]:
            got = orchestrator.has_candidates(state)
            caso.paso(f"has_candidates · {state}", exp, got, got == exp)
        for ev, exp in [(rules.WITH_VERDICT, "sufficient"), (rules.INSUFFICIENT_EVIDENCE, "insufficient"),
                        (rules.NO_EVIDENCE, "no_evidence")]:
            got = orchestrator.evidence_level({"market": {"evidence": ev}})
            caso.paso(f"evidence_level · evidencia «{ev}»", exp, got, got == exp)


def cb04_requisitos(informe):
    from services import requirements
    with informe.caso("CB-04", "Estado de los requisitos de una convocatoria (requirements.from_chunks)",
                      caso_uso="UC-03", area="Convocatorias", metodo="Cobertura de caminos (V(G) = 4)",
                      modulos=["services/requirements.py: from_chunks"],
                      entorno="Fragmentos de bases simulados.") as caso:
        chunk = SimpleNamespace(page=3, text="REQUISITOS DE CALIFICACIÓN\nExperiencia del postor: S/ 150,000.00",
                                source="pdf", file_name="bases.pdf")
        casos = [
            ("Sin fragmentos y la entidad no publicó bases", [], "pendiente", False, ("sin_bases", False)),
            ("Lectura terminada con fragmentos", [chunk], "extraido", True, ("extraido", True)),
            ("Marcada como leída pero sin fragmentos", [], "extraido", True, ("no_legible", False)),
            ("Bases publicadas y aún no leídas", [], "pendiente", True, ("pendiente", False)),
            ("Sección no encontrada", [], "seccion_no_encontrada", True, ("seccion_no_encontrada", False)),
        ]
        for camino, chunks, status, has_bases, (exp_status, exp_avail) in casos:
            r = requirements.from_chunks(chunks, status, has_bases)
            caso.paso(f"{camino} · estado «{status}», publica bases: {has_bases}",
                      f"estado «{exp_status}», disponible: {exp_avail}",
                      f"estado «{r.status}», disponible: {r.available}",
                      r.status == exp_status and r.available == exp_avail)


def cb05_motivo_gris(informe):
    from services import eligibility
    with informe.caso("CB-05", "Motivo del semáforo gris (eligibility._bases_reason)", caso_uso="UC-14",
                      area="Elegibilidad y asistente", metodo="Cobertura de caminos (V(G) = 5)",
                      modulos=["services/eligibility.py: _bases_reason"],
                      entorno="Convocatorias simuladas en cada estado de lectura de bases.") as caso:
        casos = [
            ("Sin enlace de bases", {"bases_url": None}, "todavía no publica las bases"),
            ("Bases pendientes de lectura", {"bases_url": "x", "requirements_status": "pendiente"}, "próxima actualización"),
            ("Error de descarga", {"bases_url": "x", "requirements_status": "error"}, "No se pudieron descargar"),
            ("Bases ilegibles", {"bases_url": "x", "requirements_status": "no_legible"}, "no tienen texto"),
            ("Sección no encontrada", {"bases_url": "x", "requirements_status": "seccion_no_encontrada"},
             "no encontramos la sección"),
        ]
        for camino, tender, frase in casos:
            got = eligibility._bases_reason(tender)
            caso.paso(f"{camino} · {tender}", f"El motivo dice «…{frase}…»", got[:110] + "…", frase in got)


def cb06_redaccion_modelo(informe):
    from services import assistant
    with informe.caso("CB-06", "Validación de la redacción del modelo (assistant._valid_payload)", caso_uso="UC-15",
                      area="Elegibilidad y asistente", metodo="Cobertura de caminos (V(G) = 6)",
                      modulos=["services/assistant.py: _valid_payload, _wrong_count, _allowed_numbers"],
                      entorno="Respuestas de Gemini simuladas; dos convocatorias evaluadas (2001 y 2002).") as caso:
        facts = {"convocatorias": [{"code": "2001"}, {"code": "2002"}],
                 "empresa": {"monto_facturado_similar": 300000, "ventas_mensuales": 150000}}
        codes = {"2001", "2002"}
        item = {"codigo": "2001", "texto": "Puede postular."}
        casos = [
            ("La respuesta no es un objeto JSON", "texto suelto", "rechazada"),
            ("Cita solo una convocatoria que no se evaluó (9999)", {"items": [{"codigo": "9999", "texto": "x"}]}, "rechazada"),
            ("Escribe un número de 7 cifras que no está en los datos", {"items": [dict(item, texto="Monto 1234567.")]},
             "rechazada"),
            ("Dice «5 convocatorias» cuando se muestran 2", {"intro": "Encontré 5 convocatorias.", "items": [item]},
             "aceptada sin la introducción"),
            ("Respuesta correcta", {"intro": "Encontré 2 convocatorias.", "items": [item]}, "aceptada"),
        ]
        for camino, payload, exp in casos:
            r = assistant._valid_payload(payload, codes, facts)
            got = "rechazada" if r is None else ("aceptada sin la introducción" if not r["intro"] else "aceptada")
            caso.paso(camino, exp, got, got == exp)


def cb07_cifras_bases(informe):
    from services import bases_facts
    with informe.caso("CB-07", "Verificación de cifras del análisis de bases (bases_facts.clean)", caso_uso="UC-17",
                      area="Actualización de convocatorias", metodo="Cobertura de decisiones por campo",
                      modulos=["services/bases_facts.py: clean, numbers_in"],
                      entorno="Texto de bases y respuesta del modelo simulados.") as caso:
        source = "REQUISITOS DE CALIFICACIÓN\nExperiencia del postor: monto facturado de S/ 150,000.00 en los últimos 8 años."
        casos = [
            ("Monto escrito en las bases (150000) y página existente (3)", {"monto_minimo": 150000, "anios": 8, "pagina": 3},
             (150000.0, 8, 3)),
            ("Monto que no aparece en las bases (999999)", {"monto_minimo": 999999, "anios": 8, "pagina": 3},
             (None, 8, 3)),
            ("Años que no aparecen (15) y página inexistente (99)", {"monto_minimo": 150000, "anios": 15, "pagina": 99},
             (150000.0, None, None)),
        ]
        for camino, item, (m, a, p) in casos:
            facts = bases_facts.clean({"requisitos": [dict(item, tipo="experiencia")]}, source, pages=[3])
            r = facts["requisitos"][0]
            caso.paso(camino, f"monto {m} · años {a} · página {p}",
                      f"monto {r['monto_minimo']} · años {r['anios']} · página {r['pagina']}",
                      (r["monto_minimo"], r["anios"], r["pagina"]) == (m, a, p))


MODULOS_CLAVE = ["agents/classifier.py", "agents/evaluator.py", "agents/market_analyst.py", "agents/writer.py",
                 "orchestrator.py", "rules.py", "services/assistant.py", "services/eligibility.py",
                 "services/experience.py", "services/bases_reader.py", "services/bases_facts.py",
                 "services/requirements.py", "services/ingest.py", "services/ocds_source.py"]


def cb08_cobertura(informe, medir):
    with informe.caso("CB-08", "Cobertura de sentencias y ramas de la suite de pruebas", area="Todo el sistema",
                      metodo="Cobertura de sentencias y de ramas (pytest-cov)",
                      modulos=["Toda la carpeta app/, sin contar las pruebas"],
                      entorno="python -m pytest --cov --cov-branch sobre app/tests (bases SQLite temporales, "
                              "Gemini simulado).") as caso:
        if not medir:
            raise NoDisponible("Omitido con --sin-cobertura.")
        try:
            import pytest_cov  # noqa: F401
        except ImportError:
            raise NoDisponible("Falta pytest-cov: instálelo con «pip install pytest-cov» y vuelva a ejecutar.")
        out = Path(tempfile.mkdtemp()) / "cobertura.json"
        print("   Ejecutando la suite con cobertura (1 a 3 minutos)…", flush=True)
        run = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"--cov={APP_DIR}",
                              "--cov-branch", f"--cov-report=json:{out}"], cwd=REPO_DIR, capture_output=True,
                             text=True, timeout=1800)
        resumen = (run.stdout.strip().splitlines() or ["(sin salida)"])[-1]
        caso.paso("Ejecutar toda la suite de pytest", "Todas las pruebas pasan", resumen,
                  run.returncode == 0 and "failed" not in resumen and "error" not in resumen.lower())
        files = json.loads(out.read_text())["files"]
        tot = {"s": 0, "cs": 0, "b": 0, "cb": 0}
        per = {}
        for name, info in files.items():
            rel = Path(name).resolve().relative_to(APP_DIR).as_posix() if Path(name).is_absolute() else name
            rel = rel.split("app/", 1)[-1] if rel.startswith("app/") else rel
            if rel.startswith("tests/") or rel.startswith("pruebas_tesis/"):
                continue
            s = info["summary"]
            tot["s"] += s["num_statements"]; tot["cs"] += s["covered_lines"]
            tot["b"] += s.get("num_branches", 0); tot["cb"] += s.get("covered_branches", 0)
            per[rel] = s["percent_covered"]
        total = 100 * (tot["cs"] + tot["cb"]) / max(tot["s"] + tot["b"], 1)
        caso.paso("Cobertura combinada (sentencias y ramas) de la aplicación", "Al menos 80 %",
                  f"{total:.1f} % · {tot['cs']}/{tot['s']} sentencias, {tot['cb']}/{tot['b']} ramas", total >= 80)
        for mod in MODULOS_CLAVE:
            if mod in per:
                caso.paso(f"Cobertura de {mod}", "Al menos 80 %", f"{per[mod]:.1f} %", per[mod] >= 80)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sin-cobertura", action="store_true", help="no mide la cobertura con pytest-cov")
    options = parser.parse_args()
    informe = Informe("caja_blanca", "Pruebas de caja blanca",
                      "Cobertura de caminos, de decisiones y de sentencias/ramas, con casos diseñados sobre el código.")
    cb01_reglas(informe)
    cb02_validacion_codigos(informe)
    cb03_aristas(informe)
    cb04_requisitos(informe)
    cb05_motivo_gris(informe)
    cb06_redaccion_modelo(informe)
    cb07_cifras_bases(informe)
    cb08_cobertura(informe, not options.sin_cobertura)
    return informe.guardar()


if __name__ == "__main__":
    sys.exit(main())