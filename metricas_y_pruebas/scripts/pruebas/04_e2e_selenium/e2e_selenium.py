"""Prueba end-to-end automatizada con Selenium (Chrome): recorrido completo de LicitaFácil.

Recorre la aplicación en el navegador, como un usuario, módulo por módulo:
  1. Visitante: portada, recorrido guiado, panorama del mercado y ficha de un bien, cómo se preparan los
     datos, catálogo de rubros y convocatorias vigentes.
  2. Cuentas: registro con contraseña débil, con correo repetido y válido; cierre de sesión; ingreso con
     credenciales inválidas y válidas.
  3. Perfil de la empresa: datos de la empresa, experiencia, personal clave y documentos (subir, editar
     y borrar).
  4. Evaluar mi producto: clasificación sin IA (el modelo no responde), mercado, costo inválido, veredicto y
     producto recordado.
  5. Convocatorias con sesión: «solo para mí», ficha con elegibilidad y solicitud de un rubro.
  6. Consorcio entre dos empresas: la líder crea el consorcio e invita; la segunda empresa se registra y acepta.
  7. Asistente de postulación y cierre de sesión.

Determinismo: el script levanta la aplicación real (rutas, plantillas, agentes y servicios) en este equipo,
con cuentas y convocatorias en SQLite temporales y los mismos datos de mercado del repositorio
(rnf_comun.py), más dos rubros de catálogo propios de esta prueba. Sin clave de Gemini, sin internet y
sin tocar producción: misma entrada, mismo recorrido y mismos resultados.

Para grabar: antes de empezar, Chrome muestra una cuenta regresiva (CUENTA_REGRESIVA segundos, 15 por
omisión) para dar tiempo a iniciar la grabación de pantalla. Durante el recorrido, un rótulo abajo a la
izquierda indica el caso y el paso; al final, una pantalla muestra el resumen.

Evidencia, en resultados/pruebas/04_e2e_selenium/:
  - casos_prueba.csv: un caso por fila (ISO/IEC/IEEE 29119-3): id, módulo, objetivo, trazabilidad,
    precondición, datos, pasos, resultado esperado, resultado obtenido, estado y duración.
  - junit.xml: el mismo resultado en formato JUnit.
  - capturas/: una captura por paso, con el rótulo del caso y el paso.
  - e2e_ejecucion.mp4: video armado con esas capturas (2 s por paso).
  - metadatos.json: fecha, commit, equipo y versiones de Chrome y Selenium.

Requisitos: Google Chrome instalado y  pip install selenium imageio imageio-ffmpeg
Uso, desde la raíz del repositorio:
    python metricas_y_pruebas/scripts/pruebas/04_e2e_selenium/e2e_selenium.py
Variables opcionales: CUENTA_REGRESIVA=15 (0 = sin espera)  PAUSA_SEGUNDOS=0.8 (ritmo del recorrido)
                     HEADLESS=1 (sin ventana)  CHROMEDRIVER=<ruta> (si no se usa el que descarga Selenium)
"""
import sys  # noqa: E402
from pathlib import Path  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # scripts/: comun.py y rnf_comun.py

import json
import logging
import os
import re
import shutil
import sys
import threading
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

import pandas as pd

import rnf_comun as rc
from comun import carpeta, guardar, guardar_metadatos, relativa

config = rc.preparar()
from PIL import Image  # noqa: E402
from selenium import webdriver  # noqa: E402
from selenium.common.exceptions import StaleElementReferenceException  # noqa: E402
from selenium.webdriver.common.by import By  # noqa: E402
from selenium.webdriver.support import expected_conditions as EC  # noqa: E402
from selenium.webdriver.support.ui import Select, WebDriverWait  # noqa: E402
from werkzeug.serving import make_server  # noqa: E402

logging.getLogger("werkzeug").setLevel(logging.ERROR)     # sin el registro de cada petición en la consola
HEADLESS = os.environ.get("HEADLESS", "0") == "1"
CUENTA_REGRESIVA = int(os.environ.get("CUENTA_REGRESIVA", "0" if HEADLESS else "15"))
PAUSA = float(os.environ.get("PAUSA_SEGUNDOS", "0.8"))
SALIDA = carpeta()
CAPTURAS = SALIDA / "capturas"

LIDER = {"email": "lider.e2e@licitafacil.test", "empresa": "Ferretería E2E SAC"}
SOCIA = {"email": "socia.e2e@licitafacil.test", "empresa": "Constructora Socia E2E SAC"}
RUC = "20609999994"                                   # ficticio, con dígito verificador válido
DESCRIPCION = "cemento portland tipo I en bolsa de 42.5 kg"


class Fallo(AssertionError):
    pass


class Caso:
    def __init__(self, ident, modulo, objetivo, requisito, precondicion, datos, esperado):
        self.ident, self.modulo, self.objetivo, self.requisito = ident, modulo, objetivo, requisito
        self.precondicion, self.datos, self.esperado = precondicion, datos, esperado
        self.pasos, self.obtenido, self.estado, self.duracion = [], "", "", 0.0


class E2E:
    def __init__(self, base):
        self.base, self.casos, self.n, self.caso = base, [], 0, None
        self.clave = rc.CLAVE
        opciones = webdriver.ChromeOptions()
        if HEADLESS:
            opciones.add_argument("--headless=new")
        for arg in ("--window-size=1366,900", "--lang=es-PE", "--no-sandbox", "--disable-dev-shm-usage",
                    "--disable-search-engine-choice-screen", "--no-first-run", "--disable-features=PasswordLeakDetection"):
            opciones.add_argument(arg)
        opciones.add_experimental_option("prefs", {"credentials_enable_service": False,
                                                   "profile.password_manager_enabled": False})
        # Selenium Manager descarga el chromedriver que corresponde a su Chrome; CHROMEDRIVER fuerza uno propio.
        servicio = webdriver.ChromeService(os.environ["CHROMEDRIVER"]) if os.environ.get("CHROMEDRIVER") else None
        self.driver = webdriver.Chrome(options=opciones, service=servicio)
        self.driver.set_window_size(1366, 900)
        # La página cambia mientras se espera (navegación): un elemento viejo no es un fallo, se vuelve a buscar
        self.espera = WebDriverWait(self.driver, 15, ignored_exceptions=[StaleElementReferenceException])

    # ------------------------------------------------------------------ pantallas de inicio y fin
    def pantalla(self, titulo, detalle, segundos=0):
        """Pantalla propia (para la grabación): título, detalle y, si se pide, cuenta regresiva."""
        html = f"""<html><head><meta charset="utf-8"><title>LicitaFácil · prueba E2E</title></head>
<body style="margin:0;height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;
font-family:system-ui,-apple-system,Segoe UI,sans-serif;background:#18212f;color:#fff;text-align:center">
<div style="font-size:20px;letter-spacing:.08em;text-transform:uppercase;opacity:.7">LicitaFácil · prueba end-to-end con Selenium</div>
<h1 style="font-size:46px;margin:18px 0 8px">{titulo}</h1><p style="font-size:22px;opacity:.85;max-width:900px">{detalle}</p>
<div id="n" style="font-size:150px;font-weight:700;margin-top:10px">{segundos or ''}</div>
<script>let s={segundos};const n=document.getElementById('n');
if(s>0){{const t=setInterval(()=>{{s--;n.textContent=s>0?s:'¡Comienza!';if(s<=0)clearInterval(t);}},1000);}}</script>
</body></html>"""
        self.driver.get("data:text/html;charset=utf-8," + _quote(html))
        for restante in range(segundos, 0, -1):
            print(f"  Comienza en {restante} s…", end="\r", flush=True)
            time.sleep(1)
        if segundos:
            print(" " * 30, end="\r")
            time.sleep(1)

    # ------------------------------------------------------------------ utilidades
    def ir(self, ruta):
        self.driver.get(self.base + ruta)
        self._sin_recorrido_guiado()

    def _sin_recorrido_guiado(self):
        """Evita que el recorrido guiado se abra solo (se prueba aparte, en CP-E2E-02)."""
        self.driver.execute_script(
            "try { Object.keys(localStorage).forEach(k => { if (/tour/i.test(k)) localStorage.setItem(k, '1'); }); } catch (e) {}")

    def rotulo(self, texto):
        """Rótulo fijo en la página con el caso y el paso; no intercepta clics."""
        self.driver.execute_script("""
            let r = document.getElementById('e2e-rotulo');
            if (!r) { r = document.createElement('div'); r.id = 'e2e-rotulo'; document.body.appendChild(r); }
            r.style.cssText = 'position:fixed;left:16px;bottom:16px;z-index:2147483647;max-width:780px;padding:10px 16px;' +
              'background:rgba(24,33,47,.92);color:#fff;font:600 15px/1.35 system-ui,sans-serif;border-radius:10px;' +
              'pointer-events:none;box-shadow:0 4px 18px rgba(0,0,0,.25)';
            r.textContent = arguments[0];""", texto)

    def escribir(self, selector, texto, por=By.NAME):
        campo = self.espera.until(EC.element_to_be_clickable((por, selector)))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", campo)
        campo.clear()
        campo.send_keys(texto)

    def valor(self, selector, texto):
        """Fija el valor de un campo de fecha u otro control que no se escribe igual en todos los sistemas."""
        campo = self.espera.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
        self.driver.execute_script("arguments[0].value = arguments[1];"
                                   "arguments[0].dispatchEvent(new Event('input', {bubbles: true}));"
                                   "arguments[0].dispatchEvent(new Event('change', {bubbles: true}));", campo, texto)

    def elegir(self, selector, valor):
        Select(self.espera.until(EC.element_to_be_clickable((By.CSS_SELECTOR, selector)))).select_by_value(valor)

    def marcar(self, selector):
        casilla = self.espera.until(EC.presence_of_element_located((By.CSS_SELECTOR, selector)))
        if not casilla.is_selected():
            self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'}); arguments[0].click();", casilla)

    def clic(self, selector, por=By.CSS_SELECTOR):
        boton = self.espera.until(EC.element_to_be_clickable((por, selector)))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", boton)
        boton.click()
        self._sin_recorrido_guiado()

    def clic_texto(self, texto, etiqueta="*", dentro=""):
        self.clic(f"{dentro}//{etiqueta}[normalize-space(.)='{texto}' or starts-with(normalize-space(.), '{texto}')]", By.XPATH)

    def texto_pagina(self):
        return self.driver.find_element(By.TAG_NAME, "body").text

    def esperar_texto(self, texto):
        self.espera.until(lambda d: texto in d.find_element(By.TAG_NAME, "body").text)

    def aviso(self):
        """Mensajes de estado que muestra la página (los «flash» de la app)."""
        return " ".join(" ".join(e.text.split()) for e in self.driver.find_elements(By.CSS_SELECTOR, "main .notice") if e.text.strip())

    def con_sesion(self):
        """El menú «Mi cuenta» incluye el formulario de cierre de sesión solo si hay una sesión iniciada."""
        return bool(self.driver.find_elements(By.CSS_SELECTOR, "form.nav-session"))

    def paso(self, descripcion):
        """Registra el paso, actualiza el rótulo y guarda la captura."""
        self.caso.pasos.append(descripcion)
        self.rotulo(f"{self.caso.ident} · {self.caso.objetivo} — paso {len(self.caso.pasos)}: {descripcion}")
        time.sleep(PAUSA)
        self.n += 1
        self.driver.save_screenshot(str(CAPTURAS / f"{self.n:03d}_{self.caso.ident}.png"))

    def comprobar(self, condicion, obtenido):
        self.caso.obtenido = obtenido
        if not condicion:
            raise Fallo(obtenido)

    def correr(self, caso, funcion):
        self.caso, inicio = caso, time.perf_counter()
        print(f"{caso.ident} {caso.objetivo}")
        try:
            funcion()
            caso.estado = "Aprobado"
        except Exception as e:                       # el caso falla, la suite sigue
            caso.estado = "Fallido"
            if not isinstance(e, Fallo):
                caso.obtenido = ("Tiempo de espera agotado" if type(e).__name__ == "TimeoutException"
                                 else f"{type(e).__name__}: {str(e).splitlines()[0][:200]}")
            try:
                self.paso("estado al fallar")
            except Exception:
                pass
        caso.duracion = round(time.perf_counter() - inicio, 2)
        self.casos.append(caso)
        print(f"  -> {caso.estado}: {caso.obtenido}")

    # ------------------------------------------------------------------ acciones compuestas
    def registrar(self, cuenta, clave):
        self.ir("/registro")
        self.escribir("email", cuenta["email"])
        self.escribir("company_name", cuenta["empresa"])
        self.escribir("password", clave)
        self.escribir("password_confirm", clave)

    def ingresar(self, email, clave):
        self.ir("/ingresar")
        self.escribir("email", email)
        self.escribir("password", clave)

    def salir(self):
        self.clic("summary.nav-account-trigger")
        self.clic_texto("Cerrar sesión", "button")
        self.espera.until(lambda d: not self.con_sesion())


def _quote(texto):
    from urllib.parse import quote
    return quote(texto)


# ====================================================================== casos
def plan(t):
    c = []

    def caso(ident, modulo, objetivo, requisito, precondicion, datos, esperado):
        def registrar(funcion):
            c.append((Caso(ident, modulo, objetivo, requisito, precondicion, datos, esperado), funcion))
            return funcion
        return registrar

    # ------------------------------------------------------------ 1. Visitante
    @caso("CP-E2E-01", "Visitante", "Recorrer la portada", "—", "Sin sesión", "—",
          "La portada muestra los pasos del servicio y el carrusel avanza")
    def _():
        t.ir("/")
        t.paso("abrir la portada")
        antes = t.driver.execute_script("return [...document.querySelectorAll('[role=tab]')].findIndex(b => b.getAttribute('aria-selected') === 'true')")
        t.clic("button.carousel-btn[data-dir='1']")
        t.paso("avanzar el carrusel de pasos")
        despues = t.driver.execute_script("return [...document.querySelectorAll('[role=tab]')].findIndex(b => b.getAttribute('aria-selected') === 'true')")
        t.comprobar(despues != antes, f"El carrusel pasó del paso {antes + 1} al {despues + 1}")

    @caso("CP-E2E-02", "Visitante", "Usar el recorrido guiado", "—", "Sin sesión", "—",
          "El recorrido se abre en el primer paso y se puede cerrar")
    def _():
        t.ir("/")
        t.clic("button.tour-start[data-tour-start]")
        tarjeta = t.espera.until(EC.visibility_of_element_located((By.CSS_SELECTOR, ".tour-card")))
        cuenta = tarjeta.find_element(By.CSS_SELECTOR, ".tour-count").text
        titulo = tarjeta.find_element(By.TAG_NAME, "strong").text
        t.paso("abrir el recorrido guiado")
        t.clic("button.tour-skip")
        t.espera.until(EC.invisibility_of_element_located((By.CSS_SELECTOR, ".tour-card")))
        t.paso("salir del recorrido")
        t.comprobar(bool(cuenta) and bool(titulo), f"Muestra el paso {cuenta} «{titulo}» y se cierra con «Salir del recorrido»")

    @caso("CP-E2E-03", "Visitante", "Consultar el panorama del mercado con filtros", "DO-002, EN-003", "Sin sesión",
          "Año 2024; departamento LA LIBERTAD", "El panorama se actualiza con los filtros elegidos")
    def _():
        t.clic_texto("Panorama del mercado", "a")
        t.esperar_texto("Panorama")
        t.paso("abrir el panorama del mercado")
        t.elegir("#f-year", "2024")
        t.elegir("#f-place", "LA LIBERTAD")
        t.paso("elegir año y departamento")
        t.clic_texto("Aplicar", "button")
        t.espera.until(lambda d: "anio=2024" in d.current_url)
        t.paso("aplicar los filtros")
        t.comprobar("lugar=LA+LIBERTAD" in t.driver.current_url or "lugar=LA%20LIBERTAD" in t.driver.current_url,
                    "El panorama muestra 2024 en LA LIBERTAD")

    @caso("CP-E2E-04", "Visitante", "Ver la ficha de un bien en el panorama", "DO-002, EN-003", "Sin sesión",
          "CUBSO 12771", "La ficha muestra el bien, sus precios y la descarga de datos")
    def _():
        t.ir("/panorama/bien/12771")
        t.paso("abrir la ficha del bien 12771")
        texto = t.texto_pagina()
        csv = bool(t.driver.find_elements(By.CSS_SELECTOR, "a[href$='12771.csv']"))
        t.comprobar("12771" in texto and re.search(r"S/\s?\d", texto) and csv,
                    f"Muestra el bien 12771 con precios; descarga CSV {'disponible' if csv else 'ausente'}")

    @caso("CP-E2E-05", "Visitante", "Leer cómo se preparan los datos", "EN-003", "Sin sesión", "—",
          "La página explica las fuentes y el tratamiento de los datos")
    def _():
        t.clic_texto("Cómo preparamos los datos", "a")
        t.espera.until(lambda d: "/datos" in d.current_url)
        t.paso("abrir «Cómo preparamos los datos»")
        t.driver.execute_script("window.scrollBy(0, 700)")
        t.paso("leer el detalle")
        t.comprobar("OECE" in t.texto_pagina(), "Explica las fuentes del OECE y el tratamiento de los datos")

    @caso("CP-E2E-06", "Visitante", "Buscar en el catálogo de rubros", "HU-013", "Sin sesión", "Búsqueda «cemento»",
          "Lista los rubros que coinciden")
    def _():
        t.ir("/rubros")
        t.paso("abrir el catálogo de rubros")
        t.escribir("f-q", "cemento", By.ID)
        t.clic_texto("Buscar", "button")
        t.espera.until(lambda d: "q=cemento" in d.current_url)
        t.paso("buscar «cemento»")
        filas = len(t.driver.find_elements(By.CSS_SELECTOR, "table tbody tr"))
        t.comprobar(filas > 0, f"{filas} rubro(s) encontrados")

    @caso("CP-E2E-07", "Visitante", "Filtrar convocatorias y abrir una ficha", "HU-007",
          "Sin sesión; 3 convocatorias vigentes de ejemplo", "Búsqueda «petróleo»",
          "La búsqueda deja solo la convocatoria 900002 y su ficha ofrece las bases")
    def _():
        t.clic_texto("Convocatorias vigentes", "a")
        t.esperar_texto("900001")
        t.paso("abrir las convocatorias vigentes")
        antes = sum(x in t.texto_pagina() for x in ("900001", "900002", "900003"))
        t.escribir("f-q", "petróleo", By.ID)
        t.clic_texto("Aplicar", "button")
        t.espera.until(lambda d: "q=" in d.current_url)
        t.paso("buscar «petróleo»")
        quedan = [x for x in ("900001", "900002", "900003") if x in t.texto_pagina()]
        t.ir("/convocatorias/900002")
        t.paso("abrir la ficha de la convocatoria")
        ficha = "Descargar bases" in t.texto_pagina()
        t.comprobar(antes == 3 and quedan == ["900002"] and ficha,
                    f"Lista {antes}; la búsqueda deja {', '.join(quedan) or 'ninguna'}; ficha con bases: {'sí' if ficha else 'no'}")

    # ------------------------------------------------------------ 2. Cuentas
    @caso("CP-E2E-08", "Cuentas", "Rechazar un registro con contraseña débil", "HU-008; RNF-07", "Sin sesión",
          "Correo nuevo; contraseña «corta»", "Aviso sobre la contraseña; no crea la cuenta")
    def _():
        t.registrar(LIDER, "corta")
        t.paso("escribir una contraseña que no cumple la política")
        t.clic_texto("Crear mi cuenta", "button")
        t.paso("intentar crear la cuenta")
        aviso = t.driver.execute_script("""
            return Array.from(document.querySelectorAll('[data-registration-form] p, [data-registration-form] span'))
              .filter(e => !e.hidden && e.offsetParent !== null && /^Falta|contraseña debe/i.test(e.textContent.trim()))
              .map(e => e.textContent.trim()).join(' ');""")
        t.comprobar("/registro" in t.driver.current_url and not t.con_sesion() and bool(aviso),
                    f"Sigue en el registro, sin sesión, con el aviso «{aviso}»")

    @caso("CP-E2E-09", "Cuentas", "Registrar la empresa líder", "HU-008", "Sin sesión",
          f"{LIDER['email']}; {LIDER['empresa']}; contraseña válida", "Crea la cuenta e inicia sesión")
    def _():
        t.registrar(LIDER, t.clave)
        t.paso("completar el registro con datos válidos")
        t.clic_texto("Crear mi cuenta", "button")
        t.espera.until(lambda d: t.con_sesion())
        t.paso("crear la cuenta")
        t.comprobar("Su cuenta está lista" in t.aviso(), f"Sesión iniciada; aviso «{t.aviso()}»")

    @caso("CP-E2E-10", "Cuentas", "Cerrar sesión y proteger las páginas privadas", "HU-008; RNF-07",
          "Sesión iniciada", "—", "Cierra la sesión; el perfil redirige al ingreso")
    def _():
        t.clic("summary.nav-account-trigger")
        t.paso("abrir el menú «Mi cuenta»")
        t.clic_texto("Cerrar sesión", "button")
        t.espera.until(lambda d: not t.con_sesion())
        t.paso("cerrar sesión")
        t.ir("/perfil")
        t.paso("intentar abrir el perfil sin sesión")
        t.comprobar("/ingresar" in t.driver.current_url, "El perfil redirige al ingreso")

    @caso("CP-E2E-11", "Cuentas", "Rechazar un correo ya registrado", "HU-008", "Cuenta existente, sin sesión",
          f"{LIDER['email']} otra vez", "Aviso de correo registrado; no crea otra cuenta")
    def _():
        t.registrar(LIDER, t.clave)
        t.paso("registrar otra vez el mismo correo")
        t.clic_texto("Crear mi cuenta", "button")
        t.espera.until(EC.presence_of_element_located((By.CSS_SELECTOR, "main")))
        t.paso("enviar el formulario")
        error = " ".join(e.text for e in t.driver.find_elements(By.CSS_SELECTOR, "main .error") if e.text.strip())
        t.comprobar(not t.con_sesion() and bool(error), f"Sin sesión; aviso «{error}»")

    @caso("CP-E2E-12", "Cuentas", "Rechazar credenciales inválidas", "HU-008; RNF-06", "Cuenta existente, sin sesión",
          f"{LIDER['email']}; contraseña incorrecta", "Aviso «El correo o la contraseña no son correctos»; sin sesión")
    def _():
        t.ingresar(LIDER["email"], "ClaveIncorrecta#1")
        t.paso("escribir una contraseña incorrecta")
        t.clic_texto("Ingresar", "button")
        t.esperar_texto("no son correctos")
        t.paso("enviar el formulario")
        t.comprobar(not t.con_sesion(), "Muestra «El correo o la contraseña no son correctos» y no inicia sesión")

    @caso("CP-E2E-13", "Cuentas", "Ingresar con credenciales válidas", "HU-008", "Cuenta existente, sin sesión",
          f"{LIDER['email']}; contraseña correcta", "Inicia sesión")
    def _():
        t.ingresar(LIDER["email"], t.clave)
        t.paso("escribir las credenciales correctas")
        t.clic_texto("Ingresar", "button")
        t.espera.until(lambda d: t.con_sesion())
        t.paso("ingresar")
        t.comprobar(t.con_sesion(), "Sesión iniciada")

    # ------------------------------------------------------------ 3. Perfil de la empresa
    @caso("CP-E2E-14", "Perfil", "Completar el perfil de la empresa", "HU-008",
          "Sesión iniciada", f"RUC {RUC}; bienes; RNP de bienes; MYPE; rubro Combustibles; ventas, años y montos",
          "Guarda el perfil y lo muestra al volver")
    def _():
        t.clic("summary.nav-account-trigger")
        t.clic_texto("Mi empresa", "a")
        t.esperar_texto("Mi empresa")
        t.paso("abrir «Mi empresa»")
        t.marcar("input[name='supplier_type'][value='empresa']")
        t.marcar("input[name='categories'][value='bienes']")
        t.marcar("input[name='rnp_registers'][value='bienes']")
        t.marcar("input[name='is_mype']")
        t.paso("marcar tipo de proveedor, categoría, registro RNP y MYPE")
        t.escribir("ruc", RUC)
        t.escribir("business_activity", "Venta de materiales de construcción y combustibles")
        t.escribir("rubros", "Combustibles")
        t.escribir("monthly_sales", "50000")
        t.escribir("experience_years", "5")
        t.escribir("similar_contracts_amount", "120000")
        t.escribir("specialized_staff", "Un ingeniero civil colegiado")
        t.paso("completar actividad, rubro, ventas, experiencia y personal")
        t.clic("form[data-company-profile] button[type='submit']")
        t.esperar_texto("Perfil guardado")
        t.paso("guardar el perfil")
        t.ir("/perfil")
        guardado = t.driver.find_element(By.NAME, "business_activity").get_attribute("value")
        t.paso("volver a abrir el perfil")
        t.comprobar("Venta de materiales" in guardado, f"«Perfil guardado»; al volver conserva «{guardado}»")

    @caso("CP-E2E-15", "Perfil", "Registrar un contrato en la experiencia", "HU-008, HU-010", "Sesión iniciada",
          "Suministro de cemento; Municipalidad de prueba; bienes; S/ 85,000; 15/03/2025; contrato",
          "El contrato aparece en «Mi experiencia»")
    def _():
        t.ir("/perfil/experiencia")
        t.paso("abrir «Mi experiencia»")
        t.escribir("description", "Suministro de cemento portland para obras municipales", By.ID)
        t.escribir("entity", "Municipalidad Provincial de Prueba")
        t.elegir("select[name='category']", "bienes")
        t.escribir("amount", "85000")
        t.valor("#contract_date", "2025-03-15")
        t.elegir("select[name='evidence_type']", "contrato")
        t.paso("completar el contrato")
        t.clic_texto("Agregar contrato", "button")
        t.esperar_texto("Contrato agregado")
        t.paso("agregar el contrato")
        t.comprobar("Suministro de cemento portland" in t.texto_pagina(), f"«{t.aviso()}»; el contrato aparece en la lista")

    @caso("CP-E2E-16", "Perfil", "Agregar una persona al personal clave", "HU-008, HU-010", "Sesión iniciada",
          "Ana Torres; Ingeniero civil; 6 años", "La persona aparece en «Personal clave»")
    def _():
        t.ir("/perfil/personal")
        t.paso("abrir «Personal clave»")
        t.escribir("name", "Ana Torres Prueba")
        t.escribir("profession", "Ingeniero civil")
        t.escribir("years", "6")
        t.paso("completar los datos de la persona")
        t.clic_texto("Agregar", "button")
        t.esperar_texto("Persona agregada")
        t.paso("agregar la persona")
        t.comprobar("Ana Torres Prueba" in t.texto_pagina(), f"«{t.aviso()[:70]}…»; la persona aparece en la lista")

    @caso("CP-E2E-17", "Perfil", "Subir, editar y borrar documentos", "HU-015; RNF-07", "Sesión iniciada",
          "Dos PDF de 1 página: RNP (vence 31/12/2027) y otro", "Guarda ambos, cambia la vigencia de uno y borra el otro")
    def _():
        t.ir("/documentos")
        t.paso("abrir «Mis documentos»")
        for nombre, tipo in (("constancia_rnp_e2e.pdf", "rnp"), ("documento_a_borrar.pdf", "otro")):
            ruta = SALIDA / nombre
            ruta.write_bytes(rc.pdf(f"Documento E2E {nombre}"))
            t.elegir("select[name='document_type']", tipo)
            time.sleep(0.4)                        # la página ajusta los campos según el tipo elegido
            if t.driver.find_elements(By.CSS_SELECTOR, "input[name='expires_on']"):
                t.valor("input[name='expires_on']", "2027-12-31")
            t.espera.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[type='file'][name='file']"))).send_keys(str(ruta))
            t.paso(f"elegir el archivo {nombre}")
            t.clic_texto("Guardar documento", "button")
            t.esperar_texto("Documento guardado")
            t.paso(f"guardar {nombre}")
            ruta.unlink(missing_ok=True)
        t.clic("a[aria-label^='Editar tipo y vigencia de constancia_rnp_e2e.pdf']")
        t.valor("input[name='expires_on']", "2028-06-30")
        t.paso("cambiar la vigencia de la constancia")
        t.clic_texto("Guardar cambios", "button")
        t.esperar_texto("Datos del documento actualizados")
        t.paso("guardar la nueva vigencia")
        t.clic("a[aria-label^='Borrar documento_a_borrar.pdf']")
        t.paso("pedir borrar el segundo documento")
        t.clic_texto("Sí, borrar documento", "button")
        t.esperar_texto("Documento eliminado")
        t.paso("confirmar el borrado")
        texto = t.texto_pagina()
        t.comprobar("constancia_rnp_e2e.pdf" in texto and "documento_a_borrar.pdf" not in texto,
                    "Guardó los dos, actualizó la vigencia de la constancia y borró el segundo")

    # ------------------------------------------------------------ 4. Evaluar mi producto
    @caso("CP-E2E-18", "Evaluar mi producto", "Clasificar el producto sin IA", "HU-001; RNF-05",
          "Sesión iniciada; modelo no disponible", DESCRIPCION,
          "Avisa que el modelo no está disponible, ofrece la búsqueda sin IA y lista candidatos")
    def _():
        t.ir("/evaluar")
        t.escribir("description", DESCRIPCION, By.ID)   # por nombre chocaría con <meta name="description">
        t.paso("describir el producto")
        t.clic_texto("Buscar en el catálogo", "button")
        t.esperar_texto("Buscar en catálogo (sin IA)")
        t.paso("buscar en el catálogo: el modelo no responde y se ofrece la búsqueda sin IA")
        t.clic_texto("Buscar en catálogo (sin IA)", "a")
        t.espera.until(EC.presence_of_element_located((By.CSS_SELECTOR, "input[name='code']")))
        t.paso("elegir la búsqueda sin IA")
        n = len(t.driver.find_elements(By.CSS_SELECTOR, "input[name='code']"))
        t.comprobar(n > 0, f"{n} candidatos del catálogo sin usar el modelo")

    @caso("CP-E2E-19", "Evaluar mi producto", "Confirmar el bien y ver su mercado", "HU-002, HU-003",
          "Candidatos en pantalla", "Primer candidato", "Muestra el mercado del bien con precios")
    def _():
        t.clic("input[name='code']")
        t.paso("elegir el primer candidato")
        t.clic_texto("Confirmar y ver el mercado", "button")
        t.esperar_texto("Ingresar mi costo")
        t.paso("confirmar y ver el mercado")
        t.driver.execute_script("window.scrollBy(0, 800)")
        t.paso("revisar precios, lugares y proveedores")
        t.comprobar(bool(re.search(r"S/\s?\d", t.texto_pagina())), "Muestra el mercado del bien confirmado con precios")

    @caso("CP-E2E-20", "Evaluar mi producto", "Rechazar un costo inválido", "HU-005", "Mercado del bien abierto",
          "Costo «abc»", "Aviso junto al campo; no muestra veredicto")
    def _():
        t.clic_texto("Ingresar mi costo", "a")
        t.escribir("cost", "abc")
        t.paso("escribir un costo no numérico")
        t.clic_texto("Ver mi veredicto", "button")
        aviso = t.espera.until(EC.visibility_of_element_located((By.ID, "cost-error"))).text.strip()
        t.paso("enviar el costo")
        t.comprobar(bool(aviso) and not t.driver.find_elements(By.ID, "verdict-title"), f"Rechaza el costo: «{aviso}»")

    @caso("CP-E2E-21", "Evaluar mi producto", "Obtener el veredicto", "HU-005, HU-006", "Formulario de costo abierto",
          "Costo S/ 28.50; RNP vigente", "Muestra el veredicto con su explicación")
    def _():
        t.escribir("cost", "28.50")
        t.driver.execute_script("var r = document.querySelector(\"input[name='rnp'][value='si']\"); if (r) r.click();")
        t.paso("escribir un costo válido")
        t.clic_texto("Ver mi veredicto", "button")
        titulo = t.espera.until(EC.visibility_of_element_located((By.ID, "verdict-title"))).text.strip()
        t.paso("pedir el veredicto")
        t.driver.execute_script("window.scrollBy(0, 700)")
        t.paso("leer la explicación y los siguientes pasos")
        t.comprobar(bool(titulo), f"Veredicto: «{titulo}»")

    @caso("CP-E2E-22", "Evaluar mi producto", "Volver a evaluar el producto recordado", "HU-008",
          "Producto confirmado antes", "—", "«Evaluar mi producto» abre directamente el mercado del producto confirmado")
    def _():
        t.ir("/")
        t.paso("volver a la portada")
        t.clic_texto("Evaluar mi producto", "a", "//nav")
        t.esperar_texto("Ingresar mi costo")
        t.paso("elegir «Evaluar mi producto»")
        t.comprobar("/mercado" in t.driver.current_url and "12771" in t.texto_pagina(),
                    "Abre el mercado del bien 12771 confirmado antes, sin describirlo de nuevo")

    # ------------------------------------------------------------ 5. Convocatorias con sesión
    @caso("CP-E2E-23", "Convocatorias", "Ver solo las convocatorias a las que puede postular", "HU-007",
          "Perfil con rubro Combustibles y categoría bienes", "Filtro «Solo para mí»",
          "Muestra solo las convocatorias que coinciden con lo que ofrece la empresa (menos que la lista completa)")
    def _():
        t.ir("/convocatorias")
        t.paso("abrir las convocatorias con sesión")
        todas = [x for x in ("900001", "900002", "900003") if x in t.texto_pagina()]
        t.ir("/convocatorias?para_mi=1")
        t.paso("filtrar «solo para mí»")
        mias = [x for x in ("900001", "900002", "900003") if x in t.texto_pagina()]
        t.comprobar(0 < len(mias) < len(todas),
                    f"De {len(todas)} convocatorias vigentes, muestra {len(mias)} para la empresa: {', '.join(mias) or 'ninguna'}")

    @caso("CP-E2E-24", "Convocatorias", "Revisar la elegibilidad en la ficha de una convocatoria", "HU-009, HU-010",
          "Sesión iniciada; documentos y experiencia registrados", "Convocatoria 900002",
          "La ficha muestra la evaluación de requisitos de la empresa")
    def _():
        t.ir("/convocatorias/900002")
        t.paso("abrir la ficha de la convocatoria")
        t.driver.execute_script("window.scrollBy(0, 900)")
        t.paso("revisar la evaluación de requisitos")
        texto = t.texto_pagina()
        t.comprobar("requisito" in texto.lower() or "elegib" in texto.lower() or "postular" in texto.lower(),
                    "La ficha muestra la sección de requisitos y elegibilidad de la empresa")

    @caso("CP-E2E-25", "Convocatorias", "Solicitar un rubro que aún no se consulta", "HU-013, EN-011",
          "Sesión iniciada", "Rubro 4321 (computadoras), sin convocatorias cargadas", "Registra la solicitud y el rubro queda como «Solicitado»")
    def _():
        t.ir("/rubros")
        t.paso("abrir el catálogo de rubros")
        t.clic("//tr[.//span[normalize-space(.)='4321']]//button[normalize-space(.)='Solicitar este rubro']", By.XPATH)
        t.espera.until(lambda d: "solicitud=ok" in d.current_url)
        t.paso("solicitar el rubro 4321")
        aviso = t.aviso()
        t.ir("/rubros")
        estado = t.driver.find_element(By.XPATH, "//tr[.//span[normalize-space(.)='4321']]").text
        t.paso("volver al catálogo de rubros")
        t.comprobar("Solicitado" in estado, f"«{aviso}»; el rubro 4321 queda como «Solicitado»" if aviso
                    else "El rubro 4321 queda como «Solicitado»")

    # ------------------------------------------------------------ 6. Consorcio entre dos empresas
    @caso("CP-E2E-26", "Consorcio", "Crear un consorcio e invitar a otra empresa", "HU-012",
          "Sesión de la empresa líder", f"Consorcio E2E; invitación a {SOCIA['email']} con 40 % de participación",
          "Crea el consorcio y registra la invitación")
    def _():
        t.clic("summary.nav-account-trigger")
        t.clic_texto("Consorcios", "a")
        t.esperar_texto("Crear consorcio")
        t.paso("abrir «Consorcios»")
        t.escribir("name", "Consorcio E2E Norte")
        t.clic_texto("Crear consorcio", "button")
        t.esperar_texto("Consorcio creado")
        t.paso("crear el consorcio")
        t.escribir("email", SOCIA["email"])
        if t.driver.find_elements(By.NAME, "share"):
            t.escribir("share", "40")
        t.paso("escribir el correo de la empresa invitada")
        t.clic_texto("Invitar", "button")
        t.esperar_texto("Invitación registrada")
        t.paso("enviar la invitación")
        t.comprobar(SOCIA["email"] in t.texto_pagina(), "«Invitación registrada»; la empresa invitada aparece como pendiente")

    @caso("CP-E2E-27", "Consorcio", "Aceptar la invitación desde la otra empresa", "HU-012",
          "Invitación pendiente", f"Registro de {SOCIA['email']}", "La segunda empresa ve la invitación y se integra al consorcio")
    def _():
        t.salir()
        t.paso("la empresa líder cierra sesión")
        t.registrar(SOCIA, rc.CLAVE)
        t.clic_texto("Crear mi cuenta", "button")
        t.espera.until(lambda d: t.con_sesion())
        t.paso("la empresa invitada crea su cuenta")
        t.ir("/consorcio")
        t.esperar_texto("Consorcio E2E Norte")
        t.paso("ver la invitación pendiente")
        for casilla in t.driver.find_elements(By.CSS_SELECTOR, "[data-invitation-terms] input[type='checkbox']"):
            t.driver.execute_script("if (!arguments[0].checked) arguments[0].click();", casilla)
        t.clic_texto("Aceptar e integrar el consorcio", "button")
        t.esperar_texto("ya integra el consorcio")
        t.paso("aceptar la invitación")
        t.comprobar(True, f"«{t.aviso()}»")

    # ------------------------------------------------------------ 7. Asistente y cierre
    @caso("CP-E2E-28", "Asistente", "Consultar al asistente de postulación", "HU-010, HU-014; RNF-05",
          "Sesión iniciada; modelo no disponible", "Acceso rápido «Mis documentos»; consulta escrita sobre plazos próximos",
          "Sin el modelo, «Mis documentos» responde con el estado de los documentos de la empresa y la consulta de plazos con convocatorias")
    def _():
        t.salir()
        t.ingresar(LIDER["email"], t.clave)
        t.clic_texto("Ingresar", "button")
        t.espera.until(lambda d: t.con_sesion())
        t.paso("la empresa líder vuelve a ingresar")
        t.clic("[data-chat-launcher]")
        t.espera.until(EC.visibility_of_element_located((By.CSS_SELECTOR, "[data-chat-panel]")))
        t.paso("abrir el asistente")
        respuestas = []

        def esperar_respuesta(antes):
            t.espera.until(lambda d: len(d.find_elements(By.CSS_SELECTOR, "[data-chat-log] > *")) >= antes + 2
                           and not d.find_elements(By.CSS_SELECTOR, "[data-chat-log] .lf-chat-typing"))
            time.sleep(0.5)
            respuestas.append(t.driver.find_elements(By.CSS_SELECTOR, "[data-chat-log] > *")[-1].text.strip())

        antes = len(t.driver.find_elements(By.CSS_SELECTOR, "[data-chat-log] > *"))
        t.clic_texto("Mis documentos", "button", "//*[@data-chat-chips]")
        esperar_respuesta(antes)
        t.paso("usar el acceso rápido «Mis documentos»")
        antes = len(t.driver.find_elements(By.CSS_SELECTOR, "[data-chat-log] > *"))
        t.escribir("[data-chat-input]", "¿Qué convocatorias tienen plazos próximos?", By.CSS_SELECTOR)
        t.clic("[data-chat-send]")
        esperar_respuesta(antes)
        t.paso("escribir una consulta sobre plazos próximos")
        docs = respuestas[0]
        sobre_docs = "RNP" in docs or "documentos de su empresa" in docs.lower()
        sobre_conv = "convocatoria" in respuestas[1].lower()
        t.comprobar(sobre_docs and sobre_conv,
                    ("«Mis documentos» responde con el estado de los documentos" if sobre_docs else
                     "«Mis documentos» responde con convocatorias, no con el estado de los documentos («"
                     + " ".join(docs.split())[:70] + "…»)")
                    + ("; la consulta de plazos responde con convocatorias" if sobre_conv else
                       "; la consulta de plazos no menciona convocatorias"))

    @caso("CP-E2E-29", "Cierre", "Cerrar la sesión al terminar", "HU-008", "Sesión iniciada", "—",
          "Cierra la sesión y vuelve a la vista de visitante")
    def _():
        t.driver.execute_script("var b = document.querySelector('[data-chat-close]'); if (b) b.click();")
        t.salir()
        t.paso("cerrar sesión")
        t.comprobar(not t.con_sesion(), "Sesión cerrada")

    return c


# ====================================================================== evidencia
def video(rutas, destino, segundos_por_paso=2):
    import imageio.v2 as imageio
    import numpy as np
    with imageio.get_writer(destino, fps=1, codec="libx264", quality=8, macro_block_size=8) as escritor:
        tam = None
        for ruta in rutas:
            imagen = Image.open(ruta).convert("RGB")
            if tam is None:
                tam = (imagen.width - imagen.width % 8, imagen.height - imagen.height % 8)
            cuadro = np.asarray(imagen.resize(tam))
            for _ in range(segundos_por_paso):
                escritor.append_data(cuadro)


def junit(casos_, destino):
    suite = ET.Element("testsuite", name="LicitaFacil E2E (Selenium)", tests=str(len(casos_)),
                       failures=str(sum(c.estado != "Aprobado" for c in casos_)),
                       time=str(round(sum(c.duracion for c in casos_), 2)))
    for c in casos_:
        caso = ET.SubElement(suite, "testcase", classname=f"e2e.{c.modulo}", name=f"{c.ident} {c.objetivo}", time=str(c.duracion))
        if c.estado != "Aprobado":
            ET.SubElement(caso, "failure", message=c.obtenido)
    ET.ElementTree(suite).write(destino, encoding="utf-8", xml_declaration=True)


def main():
    shutil.rmtree(CAPTURAS, ignore_errors=True)
    CAPTURAS.mkdir(parents=True)
    with rc.app_aislada() as (_cliente, _cuentas, fabrica_convocatorias):
        from services import db
        with fabrica_convocatorias() as sesion:
            sesion.add_all([db.RubroCatalog(code="3011", name="Cemento, cal y yeso", tenders_month=4),
                            db.RubroCatalog(code="4321", name="Computadoras y accesorios", tenders_month=12)])
            sesion.commit()
        from app import app
        servidor = make_server("127.0.0.1", 0, app, threaded=True)
        threading.Thread(target=servidor.serve_forever, daemon=True).start()
        base = f"http://127.0.0.1:{servidor.server_port}"
        print(f"Aplicación de prueba en {base}")
        t = E2E(base)
        try:
            casos = plan(t)
            t.pantalla("Recorrido completo del sistema", f"{len(casos)} casos de prueba automatizados: visitante, cuentas, "
                       "perfil, evaluación del producto, convocatorias, consorcio y asistente", CUENTA_REGRESIVA)
            for caso, funcion in casos:
                t.correr(caso, funcion)
            aprobados = sum(c.estado == "Aprobado" for c in t.casos)
            t.pantalla(f"{aprobados} de {len(t.casos)} casos aprobados",
                       "Fin de la prueba end-to-end. Resultados en metricas_y_pruebas/resultados/pruebas/04_e2e_selenium/")
            t.n += 1
            t.driver.save_screenshot(str(CAPTURAS / f"{t.n:03d}_resumen.png"))
            time.sleep(0 if HEADLESS else 4)
            version_chrome = t.driver.capabilities.get("browserVersion")
        finally:
            t.driver.quit()
            servidor.shutdown()

    filas = [{"id": c.ident, "modulo": c.modulo, "objetivo": c.objetivo, "trazabilidad": c.requisito,
              "precondicion": c.precondicion, "datos": c.datos, "pasos": " → ".join(c.pasos),
              "resultado_esperado": c.esperado, "resultado_obtenido": c.obtenido, "estado": c.estado,
              "duracion_s": c.duracion} for c in t.casos]
    guardar(pd.DataFrame(filas), "casos_prueba.csv")
    junit(t.casos, SALIDA / "junit.xml")
    capturas = sorted(CAPTURAS.glob("*.png"))
    video(capturas, SALIDA / "e2e_ejecucion.mp4")
    print(f"  -> Guardado en {relativa(SALIDA / 'junit.xml')}, {len(capturas)} capturas y {relativa(SALIDA / 'e2e_ejecucion.mp4')}")
    import selenium
    guardar_metadatos([], {"casos": len(t.casos), "aprobados": aprobados, "chrome": version_chrome,
                           "selenium": selenium.__version__, "headless": HEADLESS, "pausa_s": PAUSA,
                           "duracion_total_s": round(sum(c.duracion for c in t.casos), 1),
                           "momento_utc": datetime.now(timezone.utc).isoformat(timespec="seconds")})
    print(f"\nE2E: {aprobados} de {len(t.casos)} casos aprobados.")
    print(json.dumps({c.ident: c.estado for c in t.casos if c.estado != "Aprobado"}, ensure_ascii=False) if aprobados < len(t.casos) else "")
    return 0 if aprobados == len(t.casos) else 1


if __name__ == "__main__":
    sys.exit(main())