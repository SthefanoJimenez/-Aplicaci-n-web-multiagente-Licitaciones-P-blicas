"""Capítulo 5 (OE4), paso 1 de 3: congelar respuestas reales del asistente para medir su fidelidad.

Corre el asistente real (app/services/assistant.py, con Gemini y la base configurada en .env) sobre los
casos de fidelidad/casos.csv y guarda, por cada llamada al modelo:
- el tipo: «respuesta» (prompt assistant_answer.txt) o «aviso» (prompt assistant_note.txt);
- los DATOS VERIFICADOS exactos que recibió el modelo (y el aviso base, si es un aviso);
- la salida cruda del modelo;
- cada fragmento redactado por el modelo (intro, texto por convocatoria, cierre o aviso reescrito) y si
  llegó a mostrarse al usuario. El asistente descarta las redacciones que inventan códigos o cuentan mal
  las convocatorias; esos fragmentos quedan con mostrado = false y no se evalúan.

La fidelidad solo se mide sobre lo que escribió Gemini: el resto de la respuesta (semáforo, motivos,
etapa, plazos) lo arma el código a partir de los mismos datos.

Después de congelar, la evaluación (07_fidelidad.py) trabaja siempre sobre este archivo: aunque las
convocatorias cambien cada día, la medición se puede repetir con la misma entrada.

Requiere GEMINI_API_KEY y DATABASE_URL (o ACCOUNTS_DATABASE_URL) en .env, y que los correos de
casos.csv existan como cuentas con su perfil cargado. Usen cuentas de prueba: los DATOS incluyen la razón
social, el RUC y las ventas declaradas, y el archivo de salida va al repositorio.

Uso, desde la raíz del repositorio:  python metricas_y_pruebas/scripts/metricas/06_congelar_respuestas/06_congelar_respuestas.py
Salida: resultados/metricas/06_congelar_respuestas/respuestas_congeladas.jsonl (si ya existe, se detiene para no pisarlo).
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py

import csv
import datetime
import json
import os
import sys
import time

from comun import APP, SCRIPTS, carpeta, guardar_metadatos, relativa

sys.path.insert(0, str(APP))
os.chdir(APP)
import config  # noqa: E402   (lee app/.env)
from app import app  # noqa: E402
import auth  # noqa: E402
from services import accounts, assistant, llm  # noqa: E402
from sqlalchemy import select  # noqa: E402

CASOS = SCRIPTS / "fidelidad" / "casos.csv"
SALIDA = carpeta() / "respuestas_congeladas.jsonl"
PAUSA_SEGUNDOS = float(os.environ.get("PAUSA_SEGUNDOS", "4"))   # respeta el límite por minuto del plan gratuito

PREFIJO_RESPUESTA = assistant.PROMPT_ANSWER.split("{{DATOS}}")[0]
PREFIJO_AVISO, RESTO_AVISO = assistant.PROMPT_NOTE.split("{{DATOS}}")
SEPARADOR_AVISO = RESTO_AVISO.split("{{AVISO}}")[0]


def separar_prompt(prompt):
    """Tipo de llamada, DATOS (dict) y aviso base, leídos del prompt que se envió."""
    if prompt.startswith(PREFIJO_RESPUESTA):
        return "respuesta", json.loads(prompt[len(PREFIJO_RESPUESTA):]), None
    if prompt.startswith(PREFIJO_AVISO):
        cuerpo = prompt[len(PREFIJO_AVISO):]
        corte = cuerpo.index(SEPARADOR_AVISO)
        return "aviso", json.loads(cuerpo[:corte]), cuerpo[corte + len(SEPARADOR_AVISO):]
    return "otro", None, None


def fragmentos(tipo, salida):
    """Textos redactados por el modelo, recortados igual que en assistant._valid_payload."""
    if not isinstance(salida, dict):
        return []
    if tipo == "aviso":
        texto = str(salida.get("respuesta") or "").strip()
        return [{"parte": "aviso", "codigo": None, "texto": texto}] if texto else []
    partes = []
    intro = str(salida.get("intro") or "").strip()[:1200]
    if intro:
        partes.append({"parte": "intro", "codigo": None, "texto": intro})
    for item in salida.get("items") or []:
        if isinstance(item, dict):
            texto = str(item.get("texto") or item.get("text") or "").strip()[:900]
            codigo = str(item.get("codigo") or item.get("code") or "").strip()
            if texto:
                partes.append({"parte": "item", "codigo": codigo, "texto": texto})
    cierre = str(salida.get("cierre") or "").strip()[:600]
    if cierre:
        partes.append({"parte": "cierre", "codigo": None, "texto": cierre})
    return partes


def main():
    if SALIDA.exists() and not os.environ.get("SOBRESCRIBIR"):
        sys.exit(f"{relativa(SALIDA)} ya existe: es el corpus congelado. "
                 "Para generarlo de nuevo, bórrelo o use SOBRESCRIBIR=1.")
    if not config.GEMINI_API_KEY:
        sys.exit("Falta GEMINI_API_KEY: las respuestas deben ser reales.")
    with open(CASOS, encoding="utf-8-sig", newline="") as archivo:
        casos = [fila for fila in csv.DictReader(archivo) if (fila.get("consulta") or "").strip()]
    print(f"Casos: {len(casos)} · modelo: {config.MODEL}")

    filas = []
    with app.app_context():
        factory = auth.store()
        for caso in casos:
            with factory() as db:
                usuario = db.scalar(select(accounts.User).where(accounts.User.email == caso["email"].strip()))
            if usuario is None:
                print(f"  {caso['caso']}: no existe la cuenta {caso['email']}; se omite")
                continue
            llamadas = []

            def modelo(prompt, _llamadas=llamadas):
                registro = {"prompt": prompt, "salida": None, "error": None}
                _llamadas.append(registro)
                try:
                    registro["salida"] = llm.generate_json(prompt)
                except Exception as error:            # el asistente usa su texto determinista
                    registro["error"] = f"{type(error).__name__}: {error}"
                    raise
                return registro["salida"]

            resultado = assistant.ask_assistant(caso["consulta"], usuario.id, factory, email=usuario.email,
                                                call_model=modelo)
            respuesta = resultado.get("response") or ""
            for n, llamada in enumerate(llamadas, 1):
                tipo, datos, aviso = separar_prompt(llamada["prompt"])
                partes = fragmentos(tipo, llamada["salida"])
                for parte in partes:
                    parte["mostrado"] = parte["texto"] in respuesta
                filas.append({
                    "id": f"{caso['caso']}-{n}", "caso": caso["caso"], "consulta": caso["consulta"],
                    "fecha": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                    "modelo": config.MODEL, "tipo": tipo, "estado_asistente": resultado.get("status"),
                    "datos": datos, "aviso_base": aviso, "salida_modelo": llamada["salida"], "error": llamada["error"],
                    "fragmentos": partes, "respuesta_mostrada": respuesta})
            mostrados = sum(p["mostrado"] for f in filas if f["caso"] == caso["caso"] for p in f["fragmentos"])
            print(f"  {caso['caso']}: {resultado.get('status'):14s} llamadas={len(llamadas)} "
                  f"fragmentos mostrados={mostrados}", flush=True)
            time.sleep(PAUSA_SEGUNDOS)

    SALIDA.parent.mkdir(parents=True, exist_ok=True)
    with open(SALIDA, "w", encoding="utf-8") as archivo:
        for fila in filas:
            archivo.write(json.dumps(fila, ensure_ascii=False, default=str) + "\n")
    print(f"  -> Guardado en {relativa(SALIDA)} ({len(filas)} llamadas al modelo)")
    guardar_metadatos([CASOS, SALIDA],
                      {"modelo": config.MODEL, "casos": len(casos), "llamadas": len(filas)})


if __name__ == "__main__":
    main()