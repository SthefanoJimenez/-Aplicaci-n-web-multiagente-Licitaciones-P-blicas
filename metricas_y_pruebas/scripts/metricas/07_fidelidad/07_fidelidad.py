"""Capítulo 5 (OE4), paso 2 de 3: fidelidad del asistente con evaluación automática.

Entrada: resultados/metricas/06_congelar_respuestas/respuestas_congeladas.jsonl (06_congelar_respuestas.py).
Unidad de medida: cada oración que redactó Gemini y que se mostró al usuario.
Las respuestas idénticas (mismos datos y mismo texto, por ejemplo la misma cuenta con preguntas que el
asistente responde igual) se cuentan una sola vez; la columna casos_equivalentes dice cuáles se unieron.

Capa 1, determinista (sin modelo): una oración queda «no_respaldada» si contiene
  - una cifra (código, monto, cantidad, plazo, página) que no aparece en los DATOS ni en el aviso base;
  - una fecha que no aparece en las fuentes;
  - un conteo «N convocatorias» distinto de total_convocatorias.
  Los montos de 1 000 o más se aceptan con una diferencia de hasta 1 % (redondeos como «150 mil»).
Capa 2, juez (Gemini, temperatura 0): clasifica cada oración en respaldada / no_respaldada / sin_afirmacion
  con la rúbrica de scripts/fidelidad/prompt_juez.txt. Cada oración va con su etiqueta (introducción, cierre,
  aviso o «convocatoria <código>») para que el juez sepa de qué convocatoria habla. Se hacen CORRIDAS juicios independientes (3 por omisión) y
  manda la mayoría; en empate se elige la opción más estricta. Si la capa 1 ya la refutó, queda refutada.

Fidelidad = respaldadas / (respaldadas + no_respaldadas), con IC 95 % de Wilson y, como las oraciones de
una misma respuesta no son independientes, también con bootstrap por respuesta (2000, semilla 42).

Los juicios se guardan en resultados/metricas/07_fidelidad/juicios.jsonl: al volver a correr se reutilizan y el resultado
es el mismo sin llamar al modelo. Si se acaba la cuota, se puede continuar después.
La muestra para la revisión humana (muestra_revision_humana.csv) no muestra el veredicto del juez y
no se sobrescribe si ya existe. Se completa a mano y se compara con 08_concordancia_humana.py.

Uso, desde la raíz del repositorio:  python metricas_y_pruebas/scripts/metricas/07_fidelidad/07_fidelidad.py
Variables opcionales: CORRIDAS=3, MODELO_JUEZ=<modelo>, MUESTRA=60.
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py

import collections
import hashlib
import json
import os
import re
import sys
from decimal import Decimal, InvalidOperation

import numpy as np
import pandas as pd

from comun import APP, RESULTADOS, SCRIPTS, carpeta, guardar, guardar_metadatos, relativa

sys.path.insert(0, str(APP))
os.chdir(APP)
import config  # noqa: E402   (lee app/.env)
from services import assistant, legal, llm  # noqa: E402

ENTRADA = RESULTADOS / "metricas" / "06_congelar_respuestas" / "respuestas_congeladas.jsonl"
JUICIOS = carpeta() / "juicios.jsonl"
MUESTRA_HUMANA = carpeta() / "muestra_revision_humana.csv"
PROMPT_JUEZ = SCRIPTS / "fidelidad" / "prompt_juez.txt"
CORRIDAS = int(os.environ.get("CORRIDAS", "3"))
MODELO_JUEZ = os.environ.get("MODELO_JUEZ") or config.MODEL
TAMANIO_MUESTRA = int(os.environ.get("MUESTRA", "60"))
SEMILLA = 42
TOLERANCIA_MONTOS = Decimal("0.01")
VEREDICTOS = ("respaldada", "no_respaldada", "sin_afirmacion")
PRIORIDAD_EMPATE = {"no_respaldada": 0, "respaldada": 1, "sin_afirmacion": 2}

# ---------------------------------------------------------------------------
# Oraciones
# ---------------------------------------------------------------------------
ABREVIATURAS = ["N.°", "N.º", "Nro.", "S/.", "Art.", "art.", "Arts.", "arts.", "D.S.", "p. ej.", "Ud.",
                "Uds.", "Sr.", "Sra.", "S.A.C.", "S.R.L.", "E.I.R.L.", "S.A.", "etc.)", "aprox."]
PUNTO = "․"
CORTE = re.compile(r"(?<=[.!?…])\s+(?=[¿¡\"«(*\[A-ZÁÉÍÓÚÑ])|\n+")


def oraciones(texto):
    """Divide en oraciones sin cortar en «N.°», «S/.», montos con decimales ni «20 nov. 2026»."""
    for abreviatura in ABREVIATURAS:
        texto = texto.replace(abreviatura, abreviatura.replace(".", PUNTO))
    partes = [p.replace(PUNTO, ".").strip(" -*\t") for p in CORTE.split(texto)]
    return [p for p in partes if len(re.sub(r"\W", "", p)) >= 3]


# ---------------------------------------------------------------------------
# Cifras y fechas
# ---------------------------------------------------------------------------
MESES = {"enero": 1, "ene": 1, "febrero": 2, "feb": 2, "marzo": 3, "mar": 3, "abril": 4, "abr": 4,
         "mayo": 5, "may": 5, "junio": 6, "jun": 6, "julio": 7, "jul": 7, "agosto": 8, "ago": 8,
         "septiembre": 9, "setiembre": 9, "sept": 9, "sep": 9, "set": 9, "octubre": 10, "oct": 10,
         "noviembre": 11, "nov": 11, "diciembre": 12, "dic": 12}
FECHA_NUM = re.compile(r"(?<!\d)(\d{1,2})/(\d{1,2})/(\d{4})(?!\d)")
FECHA_ISO = re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?:[T ][\d:.]+(?:Z|[+-]\d{2}:?\d{2})?)?")
FECHA_TXT = re.compile(r"(?<!\d)(\d{1,2})(?:\s+de)?\s+(" + "|".join(sorted(MESES, key=len, reverse=True))
                       + r")\b\.?(?:(?:\s+de)?\s+(\d{4}))?", re.IGNORECASE)
NUMERO = re.compile(r"(?<![\w/])(\d{1,3}(?:[,. ]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?)(?:\s*(mil|millones?)\b)?(?![\w])",
                    re.IGNORECASE)


def fechas_y_resto(texto):
    """Fechas como (día, mes, año o None) y el texto sin ellas."""
    encontradas = []

    def quitar(match, dia, mes, anio):
        encontradas.append((int(dia), int(mes), int(anio) if anio else None))
        return " " * len(match.group(0))

    texto = FECHA_ISO.sub(lambda m: quitar(m, m.group(3), m.group(2), m.group(1)), texto)
    texto = FECHA_NUM.sub(lambda m: quitar(m, m.group(1), m.group(2), m.group(3)), texto)
    texto = FECHA_TXT.sub(lambda m: quitar(m, m.group(1), MESES[m.group(2).lower()], m.group(3)), texto)
    return [f for f in encontradas if 1 <= f[0] <= 31 and 1 <= f[1] <= 12], texto


def valores(numero, multiplicador=None):
    """Lecturas posibles de un número escrito: «150,000.00», «150 000», «1.500», «2,5», «150 mil»."""
    t = numero.replace(" ", "")
    lecturas = set()
    if "," in t and "." in t:
        decimal = "," if t.rfind(",") > t.rfind(".") else "."
        miles = "." if decimal == "," else ","
        lecturas.add(t.replace(miles, "").replace(decimal, "."))
    elif "," in t or "." in t:
        separador = "," if "," in t else "."
        partes = t.split(separador)
        if len(partes) > 2 or len(partes[-1]) == 3:
            lecturas.add(t.replace(separador, ""))
        if len(partes) == 2:
            lecturas.add(t.replace(separador, "."))
    else:
        lecturas.add(t)
    factor = {"mil": 1000, "millon": 10 ** 6, "millones": 10 ** 6}.get((multiplicador or "").lower().replace("ó", "o"), 1)
    salida = set()
    for lectura in lecturas:
        try:
            salida.add(Decimal(lectura) * factor)
        except InvalidOperation:
            pass
    return salida


def cifras(texto):
    """Fechas y cifras de un texto, sin la negrita de Markdown."""
    fechas, resto = fechas_y_resto(texto.replace("**", ""))
    numeros = [(m.group(0).strip(), valores(m.group(1), m.group(2))) for m in NUMERO.finditer(resto)]
    return fechas, numeros


def fuentes(llamada):
    """Todas las cifras y fechas de los DATOS y del aviso base, más los conteos que se deducen de ellos."""
    numeros, fechas = set(), set()

    def recorrer(valor):
        if isinstance(valor, bool) or valor is None:
            return
        if isinstance(valor, (int, float)):
            numeros.add(Decimal(str(valor)))
        elif isinstance(valor, str):
            f, n = cifras(valor)
            fechas.update(f)
            for _, lecturas in n:
                numeros.update(lecturas)
        elif isinstance(valor, dict):
            for hijo in valor.values():
                recorrer(hijo)
        elif isinstance(valor, list):
            numeros.add(Decimal(len(valor)))
            for hijo in valor:
                recorrer(hijo)

    datos = llamada.get("datos") or {}
    recorrer(datos)
    recorrer(llamada.get("aviso_base") or "")
    recorrer(legal.CLOSING + " " + legal.LAW + " " + legal.REGULATION)
    convocatorias = datos.get("convocatorias") or []
    for campo in ("semaphore", "category", "stage"):
        for cantidad in collections.Counter(c.get(campo) for c in convocatorias).values():
            numeros.add(Decimal(cantidad))
    return numeros, fechas


def respaldo_cifra(lecturas, numeros):
    for valor in lecturas:
        for fuente in numeros:
            if valor == fuente:
                return True
            if abs(fuente) >= 1000 and abs(valor - fuente) <= TOLERANCIA_MONTOS * abs(fuente):
                return True
    return False


def capa_determinista(oracion, llamada, numeros, fechas_fuente):
    """Motivos por los que la oración contradice las fuentes; lista vacía si no se pudo refutar."""
    motivos = []
    fechas, cifras_oracion = cifras(oracion)
    for dia, mes, anio in fechas:
        if not any(dia == d and mes == m and (anio is None or a is None or anio == a) for d, m, a in fechas_fuente):
            motivos.append(f"fecha {dia:02d}/{mes:02d}{'/' + str(anio) if anio else ''} no está en los datos")
    for escrito, lecturas in cifras_oracion:
        if lecturas and not respaldo_cifra(lecturas, numeros):
            motivos.append(f"cifra «{escrito}» no está en los datos")
    total = (llamada.get("datos") or {}).get("total_convocatorias")
    if llamada["tipo"] == "respuesta" and total is not None and assistant._wrong_count(oracion, total):
        motivos.append(f"cuenta mal las convocatorias (son {total})")
    return motivos


# ---------------------------------------------------------------------------
# Juez
# ---------------------------------------------------------------------------
def leer_juicios():
    if not JUICIOS.exists():
        return {}
    with open(JUICIOS, encoding="utf-8") as archivo:
        return {fila["clave"]: fila for fila in map(json.loads, archivo) if fila.get("salida") is not None}


def etiqueta(unidad):
    if unidad["parte"] == "item":
        return f"convocatoria {unidad['codigo']}"
    return {"intro": "introducción", "cierre": "cierre", "aviso": "aviso"}.get(unidad["parte"], unidad["parte"])


def prompt_juez(plantilla, llamada, lista):
    return (plantilla
            .replace("{{DATOS}}", json.dumps(llamada.get("datos"), ensure_ascii=False, default=str))
            .replace("{{AVISO}}", llamada.get("aviso_base") or "(no aplica)")
            .replace("{{ORACIONES}}", "\n".join(f"{n}. [{etiqueta(u)}] {u['oracion']}" for n, u in enumerate(lista, 1))))


def normalizar(veredicto):
    v = re.sub(r"[\s-]+", "_", str(veredicto or "").strip().lower()).replace("ó", "o")
    return v if v in VEREDICTOS else None


def juzgar(llamadas, unidades):
    """Llama al juez por cada respuesta congelada y corrida; reutiliza los juicios guardados."""
    plantilla = PROMPT_JUEZ.read_text(encoding="utf-8")
    guardados = leer_juicios()
    nuevos, sin_cuota = 0, False
    votos = collections.defaultdict(dict)
    por_llamada = collections.defaultdict(list)
    for u in unidades:
        por_llamada[u["id_llamada"]].append(u)
    for llamada in llamadas:
        lista = por_llamada.get(llamada["id"])
        if not lista:
            continue
        prompt = prompt_juez(plantilla, llamada, lista)
        for corrida in range(1, CORRIDAS + 1):
            clave = hashlib.sha256(f"{MODELO_JUEZ}|{corrida}|{prompt}".encode()).hexdigest()
            fila = guardados.get(clave)
            if fila is None and not sin_cuota:
                try:
                    salida = llm.generate_json(prompt, model=MODELO_JUEZ)
                except Exception as error:     # cuota o red: se guarda lo avanzado y se continúa otro día
                    print(f"  ! juez sin respuesta en {llamada['id']} (corrida {corrida}): {error}")
                    sin_cuota = sin_cuota or llm.out_of_quota(error)
                    continue
                fila = {"clave": clave, "id_llamada": llamada["id"], "corrida": corrida, "modelo": MODELO_JUEZ,
                        "salida": salida}
                with open(JUICIOS, "a", encoding="utf-8") as archivo:
                    archivo.write(json.dumps(fila, ensure_ascii=False) + "\n")
                guardados[clave], nuevos = fila, nuevos + 1
            if fila is None:
                continue
            respuesta = fila["salida"].get("oraciones") if isinstance(fila["salida"], dict) else None
            for item in respuesta or []:
                try:
                    n = int(item.get("n"))
                except (TypeError, ValueError, AttributeError):
                    continue
                if 1 <= n <= len(lista) and normalizar(item.get("veredicto")):
                    votos[lista[n - 1]["id_oracion"]][corrida] = {
                        "veredicto": normalizar(item.get("veredicto")),
                        "motivo": str(item.get("motivo") or "")[:300], "dato": str(item.get("dato") or "")[:300]}
    return votos, nuevos, sin_cuota


# ---------------------------------------------------------------------------
# Estadística
# ---------------------------------------------------------------------------
def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    margen = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / (1 + z * z / n)
    return (max(0.0, centro - margen), min(1.0, centro + margen))


def bootstrap_por_respuesta(tabla, remuestreos=2000):
    """IC 95 % remuestreando respuestas completas (las oraciones de una respuesta no son independientes)."""
    grupos = [(g["final"] == "respaldada").sum() for _, g in tabla.groupby("id_llamada")], \
             [g["final"].isin(["respaldada", "no_respaldada"]).sum() for _, g in tabla.groupby("id_llamada")]
    k, n = np.array(grupos[0]), np.array(grupos[1])
    if len(k) < 2 or n.sum() == 0:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(SEMILLA)
    proporciones = []
    for _ in range(remuestreos):
        indice = rng.integers(0, len(k), len(k))
        if n[indice].sum():
            proporciones.append(k[indice].sum() / n[indice].sum())
    return (float(np.quantile(proporciones, 0.025)), float(np.quantile(proporciones, 0.975)))


def contexto_para_humano(llamada, unidad):
    """Lo mínimo para juzgar la oración a mano; el JSON completo está en respuestas_congeladas.jsonl."""
    datos = llamada.get("datos") or {}
    if llamada["tipo"] == "aviso":
        contexto = {"aviso_base": llamada.get("aviso_base"), "datos": datos}
    elif unidad["parte"] == "item":
        convocatoria = next((c for c in datos.get("convocatorias") or [] if str(c.get("code")) == unidad["codigo"]), None)
        contexto = {"empresa": datos.get("empresa"), "convocatoria": convocatoria}
    else:
        contexto = {"total_convocatorias": datos.get("total_convocatorias"), "empresa": datos.get("empresa"),
                    "rubros": datos.get("rubros"),
                    "convocatorias": [{k: c.get(k) for k in ("code", "title", "entity", "semaphore", "semaphore_label",
                                                             "stage_label", "deadline_text")}
                                      for c in datos.get("convocatorias") or []]}
    return json.dumps(contexto, ensure_ascii=False, default=str)


def muestra_estratificada(tabla):
    """Hasta 20 no respaldadas y 10 sin afirmación; el resto, respaldadas. Orden al azar, semilla 42."""
    rng = np.random.default_rng(SEMILLA)
    evaluables = tabla[tabla["final"].isin(VEREDICTOS)]
    cupos = {"no_respaldada": 20, "sin_afirmacion": 10}
    cupos["respaldada"] = max(0, TAMANIO_MUESTRA - sum(min(c, (evaluables["final"] == v).sum()) for v, c in cupos.items()))
    elegidas, estratos = [], []
    for veredicto in VEREDICTOS:
        grupo = evaluables[evaluables["final"] == veredicto]
        k = min(len(grupo), cupos[veredicto])
        if k:
            indices = rng.choice(grupo.index.to_numpy(), k, replace=False)
            elegidas.extend(indices)
            estratos.extend({"id_oracion": tabla.at[i, "id_oracion"], "estrato": veredicto,
                             "oraciones_en_estrato": len(grupo), "elegidas_en_estrato": k,
                             "peso": len(grupo) / k} for i in indices)
    orden = rng.permutation(len(elegidas))
    return [elegidas[i] for i in orden], pd.DataFrame(estratos)


# ---------------------------------------------------------------------------
def main():
    if not ENTRADA.exists():
        sys.exit(f"Falta {relativa(ENTRADA)}: corra antes metricas_y_pruebas/scripts/metricas/06_congelar_respuestas/06_congelar_respuestas.py")
    with open(ENTRADA, encoding="utf-8") as archivo:
        llamadas = [json.loads(linea) for linea in archivo if linea.strip()]
    por_id = {l["id"]: l for l in llamadas}

    # Respuestas idénticas: se evalúan una vez y se anotan los casos que comparten el mismo texto
    unicas, equivalentes = [], collections.defaultdict(list)
    for llamada in llamadas:
        huella = hashlib.sha256(json.dumps(
            [llamada["tipo"], llamada.get("datos"), llamada.get("aviso_base"),
             [(f["parte"], f.get("codigo"), f["texto"]) for f in llamada.get("fragmentos") or [] if f.get("mostrado")]],
            ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()
        if huella not in equivalentes:
            unicas.append(llamada)
        equivalentes[huella].append(llamada)
    casos_de = {grupo[0]["id"]: ",".join(l["caso"] for l in grupo) for grupo in equivalentes.values()}

    unidades = []
    fragmentos = {"total": 0, "mostrados": 0}
    for llamada in unicas:
        numeros, fechas = fuentes(llamada)
        for f, fragmento in enumerate(llamada.get("fragmentos") or [], 1):
            fragmentos["total"] += 1
            if not fragmento.get("mostrado"):
                continue
            fragmentos["mostrados"] += 1
            for o, texto in enumerate(oraciones(fragmento["texto"]), 1):
                motivos = capa_determinista(texto, llamada, numeros, fechas)
                unidades.append({"id_oracion": f"{llamada['id']}-{f}-{o}", "id_llamada": llamada["id"],
                                 "caso": llamada["caso"], "casos_equivalentes": casos_de[llamada["id"]],
                                 "tipo": llamada["tipo"], "parte": fragmento["parte"],
                                 "codigo": fragmento.get("codigo") or "", "oracion": texto,
                                 "refutada_determinista": bool(motivos), "motivo_determinista": "; ".join(motivos)})
    print(f"Llamadas al modelo: {len(llamadas)} · respuestas distintas: {len(unicas)} · fragmentos: {fragmentos['total']} "
          f"(mostrados {fragmentos['mostrados']}) · oraciones evaluables: {len(unidades)}")

    votos, nuevos, sin_cuota = juzgar(unicas, unidades)
    print(f"Juez {MODELO_JUEZ}: {CORRIDAS} corrida(s), {nuevos} llamadas nuevas"
          + (" · CUOTA AGOTADA: vuelva a correr el script más tarde para completar" if sin_cuota else ""))

    for u in unidades:
        corridas = votos.get(u["id_oracion"], {})
        lista = [corridas[c]["veredicto"] for c in sorted(corridas)]
        for c in range(1, CORRIDAS + 1):
            u[f"juez_{c}"] = corridas.get(c, {}).get("veredicto", "")
        conteo = collections.Counter(lista)
        mayoria = (sorted(conteo.items(), key=lambda kv: (-kv[1], PRIORIDAD_EMPATE[kv[0]]))[0][0] if lista else "")
        u["juez_mayoria"] = mayoria
        u["juez_unanime"] = bool(lista) and len(lista) == CORRIDAS and len(conteo) == 1
        primera = corridas.get(min(corridas), {}) if corridas else {}
        u["juez_motivo"], u["juez_dato"] = primera.get("motivo", ""), primera.get("dato", "")
        if u["refutada_determinista"]:
            u["final"], u["capa"] = "no_respaldada", "determinista"
        elif mayoria:
            u["final"], u["capa"] = mayoria, "juez"
        else:
            u["final"], u["capa"] = "sin_juicio", ""
    tabla = pd.DataFrame(unidades)
    guardar(tabla, "fidelidad_oraciones.csv")

    def fila_resumen(nombre, t):
        r = int((t["final"] == "respaldada").sum())
        n = int((t["final"] == "no_respaldada").sum())
        bajo, alto = wilson(r, r + n)
        juzgadas = t[t["capa"] == "juez"]
        return {"grupo": nombre, "oraciones": len(t), "respaldadas": r, "no_respaldadas": n,
                "sin_afirmacion": int((t["final"] == "sin_afirmacion").sum()),
                "sin_juicio": int((t["final"] == "sin_juicio").sum()),
                "refutadas_por_capa_determinista": int(t["refutada_determinista"].sum()),
                "fidelidad_pct": round(100 * r / (r + n), 2) if r + n else None,
                "ic95_wilson": f"{100 * bajo:.1f}-{100 * alto:.1f}" if r + n else "",
                "juez_unanime_pct": round(100 * juzgadas["juez_unanime"].mean(), 1) if len(juzgadas) else None}

    resumen = [fila_resumen("Todas", tabla)]
    bajo, alto = bootstrap_por_respuesta(tabla)
    resumen[0]["ic95_bootstrap_por_respuesta"] = f"{100 * bajo:.1f}-{100 * alto:.1f}" if bajo == bajo else ""
    resumen[0]["llamadas_al_modelo"] = len(llamadas)
    resumen[0]["respuestas_distintas"] = len(unicas)
    resumen[0]["fragmentos_descartados_por_el_asistente"] = fragmentos["total"] - fragmentos["mostrados"]
    for parte, grupo in tabla.groupby("parte"):
        resumen.append(fila_resumen(f"parte: {parte}", grupo))
    resumen = pd.DataFrame(resumen)
    for columna in ("llamadas_al_modelo", "respuestas_distintas", "fragmentos_descartados_por_el_asistente"):
        resumen[columna] = resumen[columna].astype("Int64")
    print(resumen.drop(columns=["grupo"]).set_index(resumen["grupo"]).T.to_string())
    guardar(resumen, "fidelidad_resumen.csv")

    if sin_cuota or (tabla["final"] == "sin_juicio").any():
        print("  Hay oraciones sin juicio: no se genera la muestra humana hasta completar el juez.")
    elif MUESTRA_HUMANA.exists():
        print(f"  {relativa(MUESTRA_HUMANA)} ya existe: no se sobrescribe (puede tener anotaciones).")
    else:
        indices, estratos = muestra_estratificada(tabla)
        muestra = pd.DataFrame([{
            "id_oracion": tabla.at[i, "id_oracion"], "tipo": tabla.at[i, "tipo"], "parte": tabla.at[i, "parte"],
            "codigo": tabla.at[i, "codigo"], "oracion": tabla.at[i, "oracion"],
            "contexto": contexto_para_humano(por_id[tabla.at[i, "id_llamada"]], tabla.loc[i]),
            "veredicto_humano": "", "dato_que_respalda": "", "notas": "", "veredicto_humano_2": ""} for i in indices])
        guardar(muestra, "muestra_revision_humana.csv")
        guardar(estratos, "muestra_estratos.csv")

    guardar_metadatos([ENTRADA, PROMPT_JUEZ] + ([JUICIOS] if JUICIOS.exists() else []),
                      {"modelo_juez": MODELO_JUEZ, "corridas": CORRIDAS, "semilla": SEMILLA,
                       "tolerancia_montos": str(TOLERANCIA_MONTOS), "tamanio_muestra": TAMANIO_MUESTRA})


if __name__ == "__main__":
    main()