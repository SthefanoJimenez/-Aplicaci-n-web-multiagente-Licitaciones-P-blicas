import os
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

SHOTS_DIR = r"C:\Users\Call\.gemini\antigravity\brain\4944667d-a86c-465d-bb4c-e5bbd65ab8f4\browser_sandbox\screenshots"
OUTPUT_PATH = r"c:\Users\Call\Documents\taller\-Aplicaci-n-web-multiagente-Licitaciones-P-blicas\docs\Anexos_Pruebas_LicitaFacil.docx"

SHOTS = {
    "landing": os.path.join(SHOTS_DIR, "step_12_shot_1.png"),
    "registro": os.path.join(SHOTS_DIR, "step_14_shot_1.png"),
    "registro_error": os.path.join(SHOTS_DIR, "step_16_shot_1.png"),
    "login": os.path.join(SHOTS_DIR, "step_18_shot_1.png"),
    "documentos": os.path.join(SHOTS_DIR, "step_24_shot_1.png"),
    "consorcio": os.path.join(SHOTS_DIR, "step_26_shot_1.png"),
    "evaluar": os.path.join(SHOTS_DIR, "step_28_shot_1.png"),
    "candidatos_503": os.path.join(SHOTS_DIR, "step_30_shot_1.png"),
    "candidatos_directo": os.path.join(SHOTS_DIR, "step_32_shot_1.png"),
    "mercado": os.path.join(SHOTS_DIR, "step_34_shot_1.png"),
    "panorama": os.path.join(SHOTS_DIR, "step_36_shot_1.png"),
    "convocatorias": os.path.join(SHOTS_DIR, "step_38_shot_1.png"),
    "perfil": os.path.join(SHOTS_DIR, "step_40_shot_1.png"),
    "asistente": os.path.join(SHOTS_DIR, "step_40_shot_2.png"),
}


def add_page_number_to_footer(section):
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p.add_run()
    run.font.name = "Arial"
    run.font.size = Pt(10)
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls("w"))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls("w"))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls("w"))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls("w"))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def set_cell_shading(cell, color_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_p(doc, text="", bold=False, indent=0.0, space_after=6, line_spacing=1.5, align=WD_ALIGN_PARAGRAPH.LEFT, size=11):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.left_indent = Inches(indent)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    if text:
        r = p.add_run(text)
        r.bold = bold
        r.font.name = "Arial"
        r.font.size = Pt(size)
    return p


def add_bullet(doc, text, indent=0.5, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.left_indent = Inches(indent)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.5
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold = True
        rb.font.name = "Arial"
        rb.font.size = Pt(11)
    r = p.add_run(text)
    r.font.name = "Arial"
    r.font.size = Pt(11)
    return p


def add_numbered(doc, items, indent=0.5):
    for idx, item in enumerate(items, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(indent)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.5
        r = p.add_run(f"{idx}. {item}")
        r.font.name = "Arial"
        r.font.size = Pt(11)


def add_image_block(doc, caption, image_keys, width=5.4):
    add_p(doc, f"Ilustración: {caption}", bold=False, indent=0.5, space_after=4)
    for k in image_keys:
        path = SHOTS.get(k)
        if path and os.path.exists(path):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(4)
            run = p.add_run()
            run.add_picture(path, width=Inches(width))
    add_p(doc, "Fuente: LicitaFácil", bold=False, indent=0.0, space_after=8, align=WD_ALIGN_PARAGRAPH.CENTER)


def add_placeholder_box(doc, title, description):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F5F5F5")
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(24)
    p.paragraph_format.space_after = Pt(24)
    r1 = p.add_run(f"[ESPACIO RESERVADO PARA EVIDENCIA: {title}]\n\n")
    r1.bold = True
    r1.font.name = "Arial"
    r1.font.size = Pt(11)
    r1.font.color.rgb = RGBColor(0x44, 0x44, 0x44)
    r2 = p.add_run(description)
    r2.font.name = "Arial"
    r2.font.size = Pt(10)
    r2.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    add_p(doc, "", space_after=6)


def add_scenario(doc, num, data):
    add_p(doc, f"Escenario {num}:", bold=True, indent=0.0, space_after=6)
    add_p(doc, "Datos de Entrada:", bold=True, indent=0.25, space_after=4)
    add_p(doc, data["entrada"], indent=0.5, space_after=6)

    add_p(doc, "Entorno:", bold=True, indent=0.5, space_after=4)
    add_p(doc, data["entorno"], indent=0.75, space_after=6)

    add_p(doc, "Parámetros:", bold=True, indent=0.5, space_after=4)
    for param in data["parametros"]:
        add_bullet(doc, param, indent=0.75)

    add_p(doc, "Respuesta de otros módulos:", bold=True, indent=0.5, space_after=4)
    add_p(doc, data["respuesta_modulos"], indent=0.75, space_after=6)

    add_p(doc, "Condiciones iniciales:", bold=True, indent=0.5, space_after=4)
    add_numbered(doc, data["condiciones"], indent=0.75)

    add_p(doc, "Datos de Salida:", bold=True, indent=0.25, space_after=4)
    add_p(doc, "Resultados entregados:", bold=True, indent=0.25, space_after=4)
    for res in data["resultados"]:
        add_p(doc, res, indent=0.75, space_after=4)

    add_p(doc, "Estado final de las variables:", bold=True, indent=0.25, space_after=4)
    add_p(doc, "Se adjunta screens de las pruebas:", indent=0.5, space_after=4)
    add_image_block(doc, data["ilustracion"], data["imagenes"])

    add_p(doc, "Requisitos de configuración para hacer la prueba:", bold=True, indent=0.25, space_after=4)
    add_p(doc, "Método de Prueba:", bold=True, indent=0.25, space_after=4)
    add_p(doc, data["metodo"], indent=0.75, space_after=6)

    add_p(doc, "Módulos:", bold=True, indent=0.25, space_after=4)
    add_p(doc, data["modulos"], indent=0.75, space_after=6)

    add_p(doc, "Hardware y Software:", bold=True, indent=0.25, space_after=4)
    for hw in data["hardware"]:
        add_p(doc, hw, indent=0.75, space_after=3)

    add_p(doc, "Procedimientos o herramientas necesarios:", bold=True, indent=0.25, space_after=4)
    add_p(doc, data["procedimientos"], indent=0.5, space_after=6)

    add_p(doc, "Dependencias o relación con otros casos de prueba:", bold=True, indent=0.25, space_after=4)
    for dep in data["dependencias"]:
        add_p(doc, dep, indent=0.5, space_after=3)
    add_p(doc, "", space_after=8)


def build_document():
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        add_page_number_to_footer(section)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Arial"
    normal_style.font.size = Pt(11)

    # =========================================================================
    # ANEXO 9: DOCUMENTO DE PRUEBAS DE CAJA NEGRA
    # =========================================================================
    add_p(doc, "Anexo 9: Documento de Pruebas de Caja Negra", bold=True, space_after=6)
    add_p(doc, "Descripción del Caso de Prueba:", bold=True, space_after=6)
    add_p(doc, "Tipo de prueba a realizar:", bold=True, indent=0.25, space_after=4)
    add_p(doc, "Pruebas de Caja Negra", bold=True, indent=0.5, space_after=6)
    add_p(doc, "Descripción:", bold=True, indent=0.25, space_after=4)
    add_p(doc, "Se debe anotar lo que se probará (funcionalidad), se deben describir lo siguiente:", indent=0.5, space_after=4)
    for item in [
        "Todo lo que está fuera de los módulos.",
        "Interfaces",
        "Respuesta a las entradas",
        "Integridad de archivos",
        "Evaluar diferentes escenarios",
        "Respuestas de la aplicación",
        "Secuencia de mensajes",
    ]:
        add_bullet(doc, item, indent=0.75)

    hw_web = [
        "Para la realización de la prueba, se usó una computadora con navegador web moderno (Google Chrome / Edge) y conexión local al servidor Flask.",
        "Sistema operativo mínimo requerido: Windows 10 / macOS 12 / Linux con Python 3.11+.",
        "Navegador mínimo requerido: Chrome 110+, Firefox 110+ o Edge 110+ con JavaScript habilitado.",
    ]

    scenarios = [
        {
            "entrada": "Registro de nueva empresa usuaria en la aplicación web LicitaFácil (/registro)",
            "entorno": "Para el registro de una nueva empresa, se tiene el módulo de registro (/registro), donde se contemplaron los campos que almacenarán el nombre de la empresa, correo electrónico, contraseña y confirmación de contraseña.",
            "parametros": [
                "Campo Nombre de la empresa",
                "Campo Correo electrónico",
                "Campo Contraseña",
                "Campo Repita la contraseña",
            ],
            "respuesta_modulos": "Se llama al módulo de autenticación y registro de usuarios (app/auth.py) mediante la ruta POST /registro.",
            "condiciones": [
                "Se dejó vacío (nulo) el campo Nombre de la empresa.",
                "Se ingresaron caracteres inválidos o formato incorrecto en el campo Correo electrónico.",
                "Se dejó vacío el campo Contraseña.",
                "Se ingresaron menos de 8 caracteres en el campo Contraseña, sin mayúsculas ni símbolos.",
                "Se ingresó una contraseña válida pero no coincidió con el campo Repita la contraseña.",
                "Se ingresaron todos los campos válidos: 'Empresa Prueba SAC', 'test@licitafacil.pe' y contraseña segura coincidente.",
            ],
            "resultados": [
                "Para los casos 1, 2, 3, 4 y 5, la aplicación mantiene deshabilitado el botón 'Crear mi cuenta' y muestra mensajes de validación en línea debajo de cada campo.",
                "Para el caso 6, al cumplir todas las reglas de validación, el botón se habilita, la aplicación registra la cuenta en la base de datos local y redirige al perfil de la empresa.",
            ],
            "ilustracion": "Ventana de Registro de Empresa en LicitaFácil (formulario y validación de datos erróneos)",
            "imagenes": ["registro", "registro_error"],
            "metodo": "Se usó la partición de equivalencia para la realización de esta primera prueba, donde se insertaron diferentes tipos de cadenas y formatos en los campos del formulario, contemplando las respuestas de validación en tiempo real de la aplicación web.",
            "modulos": "Para esta prueba se usó el módulo app/auth.py para la gestión de cuentas y contraseñas, junto con la plantilla Jinja2 de registro y las validaciones JavaScript del lado del cliente.",
            "hardware": hw_web,
            "procedimientos": "Para la ejecución de esta prueba, se ingresó a la ruta /registro de LicitaFácil, donde se insertaron datos nulos, inválidos y válidos en los cuatro campos, observando la respuesta visual de los mensajes de error y el estado del botón de envío.",
            "dependencias": [
                "Se debe situar en la sección /registro de la aplicación web.",
                "Se debe completar los campos requeridos para habilitar el botón 'Crear mi cuenta'.",
                "Dependiendo de la validez de los datos, se registrará la empresa o se mostrará la alerta correspondiente.",
            ],
        },
        {
            "entrada": "Inicio de sesión de una empresa registrada en LicitaFácil (/ingresar)",
            "entorno": "Para el inicio de sesión de un usuario, se tiene el módulo /ingresar, donde se contemplaron los campos que recibirán como parámetro el correo electrónico y la contraseña de la empresa.",
            "parametros": [
                "Campo Correo electrónico",
                "Campo Contraseña",
            ],
            "respuesta_modulos": "Se llama al módulo de inicio de sesión en app/auth.py y se inicializa la sesión Flask del usuario.",
            "condiciones": [
                "Se dejaron vacíos los campos de correo electrónico y contraseña.",
                "Se ingresó un correo electrónico no registrado en el sistema.",
                "Se ingresó un correo válido con una contraseña incorrecta.",
                "Se ingresó el correo 'test@licitafacil.pe' con su contraseña válida.",
            ],
            "resultados": [
                "Para los 3 primeros casos, la aplicación no permite el acceso y muestra un mensaje de error de credenciales inválidas o campos requeridos.",
                "Para el caso 4, la aplicación autentica al usuario, crea la sesión y redirige al panel principal de LicitaFácil.",
            ],
            "ilustracion": "Ventana de Inicio de Sesión en LicitaFácil (/ingresar)",
            "imagenes": ["login"],
            "metodo": "Se usó la partición de equivalencia para evaluar entradas válidas, vacías e incorrectas en el formulario de autenticación.",
            "modulos": "Se utilizó app/auth.py, app/app.py (ruta /ingresar) y el manejo de sesiones de Flask.",
            "hardware": hw_web,
            "procedimientos": "Se accedió a /ingresar, se probaron combinaciones de credenciales vacías, erróneas y válidas, verificando la redirección y persistencia de la sesión.",
            "dependencias": [
                "Se debe contar con una cuenta previamente creada en el Escenario 1.",
                "Se debe presionar el botón 'Ingresar' luego de llenar los campos.",
            ],
        },
        {
            "entrada": "Identificación de bien y clasificación CUBSO con fallback sin IA (/evaluar/mi-producto y /candidatos/directo)",
            "entorno": "Para que el empresario evalúe si su producto es rentable para vender al Estado, ingresa una descripción coloquial en /evaluar/mi-producto. El sistema intenta clasificar mediante Gemini (Tramo 1) o, si no hay API Key configurada, ofrece búsqueda directa por similitud TF-IDF sobre catalog.csv.",
            "parametros": [
                "Campo de descripción del bien (ej. 'cemento portland en bolsa de 42.5 kg')",
                "Botón 'Buscar en el catálogo'",
                "Botón de respaldo 'Buscar en catálogo (sin IA)'",
            ],
            "respuesta_modulos": "Se llama al Agente Clasificador (app/agents/classifier.py) y al grafo de LangGraph en app/orchestrator.py, utilizando la matriz TF-IDF sobre los 2,023 bienes de catalog.csv.",
            "condiciones": [
                "Se envió una descripción con GEMINI_API_KEY sin configurar en el entorno local.",
                "Se seleccionó la opción de respaldo 'Buscar en catálogo (sin IA)'.",
                "Se seleccionó uno de los códigos CUBSO candidatos (ej. CUBSO 12771).",
            ],
            "resultados": [
                "Para el primer caso, la aplicación responde de forma controlada con un aviso HTTP 503 indicando que el servicio de IA no está disponible y ofrece el botón de búsqueda directa.",
                "Para el segundo caso, muestra hasta 3 códigos CUBSO ordenados por relevancia con su cantidad de compras estatales.",
                "Para el tercer caso, al confirmar el código, redirige al análisis de mercado (/mercado).",
            ],
            "ilustracion": "Flujo de evaluación de producto, aviso de respaldo sin IA y candidatos CUBSO",
            "imagenes": ["evaluar", "candidatos_503", "candidatos_directo"],
            "metodo": "Se usó la técnica de decisiones para verificar el comportamiento del sistema ante disponibilidad o ausencia de la API de Gemini y la selección de candidatos CUBSO.",
            "modulos": "app/agents/classifier.py, app/orchestrator.py, app/services/data.py y app/services/llm.py.",
            "hardware": hw_web,
            "procedimientos": "Se ingresó a /evaluar/mi-producto, se escribió 'cemento portland en bolsa de 42.5 kg', se verificó el fallback y se ejecutó la búsqueda directa en /candidatos/directo.",
            "dependencias": [
                "Se requiere tener sesión iniciada o acceder desde la barra superior a 'Evaluar mi producto'.",
                "Se requiere seleccionar un código CUBSO para pasar al Tramo 2 (Análisis de Mercado).",
            ],
        },
        {
            "entrada": "Análisis de Mercado y Competencia histórico OECE (/mercado)",
            "entorno": "Una vez seleccionado el código CUBSO, el Agente Analista de Mercado procesa las 43,464 adjudicaciones de awards.csv de forma determinista y muestra percentiles de precio, dispersión, mediana de postores y presencia en La Libertad.",
            "parametros": [
                "Código CUBSO seleccionado (ej. CUBSO 12771 - CEMENTO PORTLAND TIPO I X 42.50 kg)",
                "Campo opcional de costo unitario del empresario para calcular el veredicto",
            ],
            "respuesta_modulos": "Se llama al Agente Analista de Mercado (app/agents/market_analyst.py) y a las reglas de negocio en app/rules.py.",
            "condiciones": [
                "Se consultó un bien con alta evidencia histórica (n >= 10 adjudicaciones, ej. CUBSO 12771 con 1,669 compras).",
                "Se verificaron los cuartiles P25 (S/ 29.00), Mediana (S/ 31.10) y P75 (S/ 33.90).",
            ],
            "resultados": [
                "La aplicación muestra el detalle completo de precios unitarios, nivel de competencia (mediana de 5 postores por proceso), distribución por departamentos y formulario para ingresar el costo propio.",
            ],
            "ilustracion": "Ventana de Análisis de Mercado para CUBSO 12771 en LicitaFácil",
            "imagenes": ["mercado"],
            "metodo": "Se usó la técnica de decisiones y verificación determinista de métricas estadísticas calculadas sobre awards.csv.",
            "modulos": "app/agents/market_analyst.py, app/rules.py y app/services/data.py.",
            "hardware": hw_web,
            "procedimientos": "Desde /candidatos/directo se hizo clic en 'Confirmar y ver el mercado' para CUBSO 12771 y se validaron los indicadores mostrados.",
            "dependencias": [
                "Depende de la selección previa de un código CUBSO en el Escenario 3.",
            ],
        },
        {
            "entrada": "Exploración del Panorama del Mercado y Convocatorias Vigentes (/panorama y /convocatorias)",
            "entorno": "El usuario puede explorar el panorama general de compras públicas en el Perú con filtros dinámicos (/panorama) y revisar convocatorias vigentes (/convocatorias).",
            "parametros": [
                "Filtros de Panorama: Bien o especialidad, Año, Mes, Lugar de entrega, Tipo de proceso, Tamaño de compra, Tipo de entidad.",
                "Filtros de Convocatorias: Palabras clave, Objeto, Rubro, Departamento, Tipo de procedimiento.",
            ],
            "respuesta_modulos": "Se llaman las rutas /panorama y /convocatorias en app/app.py junto con los datos agregados de OECE y el mapa de departamentos del Perú.",
            "condiciones": [
                "Se accedió a /panorama sin filtros aplicados.",
                "Se accedió a /convocatorias sin base de datos de convocatorias en vivo configurada.",
            ],
            "resultados": [
                "En /panorama se renderizan los KPIs globales (72,063 compras), gráficos de evolución y mapa regional del Perú.",
                "En /convocatorias la aplicación informa de forma transparente que la base de convocatorias vigentes aún no está configurada y ofrece enlaces directos al análisis histórico.",
            ],
            "ilustracion": "Ventanas de Panorama del Mercado (/panorama) y Convocatorias Vigentes (/convocatorias)",
            "imagenes": ["panorama", "convocatorias"],
            "metodo": "Se usó la técnica de decisiones para comprobar el renderizado de gráficos interactivos y el manejo de estado vacío en convocatorias.",
            "modulos": "app/app.py, app/data/peru_departamentos.json y plantillas de visualización.",
            "hardware": hw_web,
            "procedimientos": "Se navegó desde la barra superior a 'Panorama del mercado' y 'Convocatorias vigentes', verificando filtros y mensajes.",
            "dependencias": [
                "Accesible tanto para usuarios autenticados como visitantes desde la barra de navegación.",
            ],
        },
        {
            "entrada": "Gestión del Perfil de Empresa (/perfil)",
            "entorno": "El empresario autenticado puede configurar los datos de su empresa en /perfil: modalidad de postulación, rubros que ofrece al Estado, registros RNP vigentes, condición MYPE, RUC, razón social y experiencia.",
            "parametros": [
                "Selector ¿Cómo postula? y ¿Qué ofrece al Estado?",
                "Checkboxes de registros vigentes en el RNP y condición MYPE",
                "Campos RUC, Razón social, palabras clave y ventas",
            ],
            "respuesta_modulos": "Se llama al módulo de perfil en app/app.py y app/experience_views.py para persistir los datos de la empresa.",
            "condiciones": [
                "Se accedió a /perfil con la sesión de 'Empresa Prueba SAC'.",
                "Se verificaron los enlaces internos hacia experiencia, documentos, personal clave y consorcios.",
            ],
            "resultados": [
                "La aplicación muestra el formulario completo con los datos actuales de la empresa y permite navegar sin errores a los submódulos de gestión.",
            ],
            "ilustracion": "Ventana de Perfil de Empresa (/perfil) en LicitaFácil",
            "imagenes": ["perfil"],
            "metodo": "Se usó la partición de equivalencia para verificar la carga y estructura de los campos del perfil empresarial.",
            "modulos": "app/app.py, app/experience_views.py y app/staff_views.py.",
            "hardware": hw_web,
            "procedimientos": "Se ingresó a /perfil desde el menú de usuario autenticado y se revisaron todos los bloques de información.",
            "dependencias": [
                "Requiere haber iniciado sesión previamente (Escenario 2).",
            ],
        },
        {
            "entrada": "Bóveda de Documentos de la Empresa y Gestión de Consorcios (/documentos y /consorcio)",
            "entorno": "La empresa puede subir y controlar la vigencia de sus documentos PDF (RNP, Ficha RUC, escritura pública, vigencia de poder, licencias) en /documentos, así como crear consorcios e invitar empresas socias en /consorcio.",
            "parametros": [
                "Archivo PDF, tipo de documento y fecha de vigencia (/documentos)",
                "Nombre del consorcio y RUC/correo de empresa socia (/consorcio)",
            ],
            "respuesta_modulos": "Se llaman los módulos app/documents.py y app/consortium.py.",
            "condiciones": [
                "Se accedió a /documentos con cuota inicial en 0 de 80 documentos (0.0 de 50 MB).",
                "Se accedió a /consorcio sin consorcios registrados previamente.",
            ],
            "resultados": [
                "En /documentos se muestra la cuota disponible y el formulario de carga.",
                "En /consorcio se muestra el estado vacío controlado y el formulario 'Crear un consorcio'.",
            ],
            "ilustracion": "Ventanas de Documentos (/documentos) y Consorcios (/consorcio) en LicitaFácil",
            "imagenes": ["documentos", "consorcio"],
            "metodo": "Se usó la técnica de decisiones para validar los estados iniciales vacíos y la disponibilidad de los formularios de carga y creación.",
            "modulos": "app/documents.py y app/consortium.py.",
            "hardware": hw_web,
            "procedimientos": "Se navegó a /documentos y /consorcio desde los enlaces del perfil empresarial.",
            "dependencias": [
                "Requiere sesión iniciada y acceso desde /perfil.",
            ],
        },
        {
            "entrada": "Asistente de Postulación flotante HU-014 (Widget en todas las pantallas)",
            "entorno": "Con la sesión iniciada, todas las pantallas muestran en la esquina inferior derecha el lanzador del Asistente de Postulación ('¿A qué puedo postular?'), el cual despliega un chat conectado al grafo LangGraph (app/services/assistant.py).",
            "parametros": [
                "Botón flotante '¿A qué puedo postular?'",
                "Chips de consulta rápida ('Nunca vendí al Estado', 'Vendo combustibles', 'Mis documentos', 'Plazos próximos')",
                "Campo de texto para consulta libre",
            ],
            "respuesta_modulos": "Se llama a app/services/assistant.py y al script app/static/js/assistant-widget.js.",
            "condiciones": [
                "Se hizo clic en el botón flotante desde la vista /perfil.",
                "Se verificó la visualización de los chips de ayuda y el campo de entrada.",
            ],
            "resultados": [
                "El widget se despliega correctamente sin bloquear la navegación, mostrando el mensaje de bienvenida, las opciones rápidas y el campo de consulta.",
            ],
            "ilustracion": "Widget flotante del Asistente de Postulación (HU-014) desplegado",
            "imagenes": ["asistente"],
            "metodo": "Se usó la técnica de decisiones para verificar la visibilidad del widget con sesión activa y su despliegue interactivo.",
            "modulos": "app/services/assistant.py, app/templates/_assistant_widget.html y app/static/js/assistant-widget.js.",
            "hardware": hw_web,
            "procedimientos": "Con sesión iniciada en /perfil, se hizo clic en el botón inferior derecho '¿A qué puedo postular?' para abrir el panel del asistente.",
            "dependencias": [
                "Requiere sesión iniciada (Escenario 2).",
            ],
        },
    ]

    for idx, sc in enumerate(scenarios, 1):
        add_scenario(doc, idx, sc)

    # Listado técnico
    add_p(doc, "Listado técnico:", bold=True, space_after=6)
    add_p(doc, "Archivos Involucrados:", bold=True, indent=0.25, space_after=4)
    add_p(
        doc,
        "Se usaron los módulos principales del proyecto: app/app.py, app/auth.py, app/config.py, app/orchestrator.py, app/rules.py, app/documents.py, app/consortium.py, app/experience_views.py, app/staff_views.py, los agentes en app/agents/ (classifier.py, market_analyst.py, evaluator.py, writer.py), los servicios en app/services/ (data.py, llm.py, assistant.py), las plantillas Jinja2 en app/templates/ y los scripts en app/static/.",
        indent=0.25,
        space_after=6,
    )
    add_p(doc, "Sistemas y Bibliotecas:", bold=True, indent=0.25, space_after=4)
    add_p(doc, "Entre las librerías y servicios externos podemos listar los siguientes:", indent=0.25, space_after=4)
    for lib in [
        "Flask (servidor web, rutas y sesiones)",
        "LangGraph (StateGraph para orquestación multiagente)",
        "Google GenAI (gemini-3.1-flash-lite)",
        "LangSmith (@traceable para observabilidad)",
        "Pandas y scikit-learn (TF-IDF char_wb 3-5 y análisis estadístico)",
        "Gunicorn (despliegue en producción con --preload)",
        "Jinja2 (renderizado de vistas HTML)",
    ]:
        add_bullet(doc, lib, indent=0.5)

    add_p(doc, "Errores:", bold=True, indent=0.25, space_after=4)
    for err in [
        "→ Cuando no se encuentra configurada la variable GEMINI_API_KEY en el entorno local, la ruta /candidatos devuelve HTTP 503; aunque existe un botón de respaldo hacia /candidatos/directo, el usuario debe hacer un clic adicional para obtener resultados.",
        "→ En la vista /convocatorias, al no contar con una base de datos de convocatorias vigentes conectada en entorno local, la tabla de resultados aparece vacía con un aviso informativo.",
        "→ En el formulario de registro (/registro), el botón de envío permanece deshabilitado hasta completar los 4 campos correctamente, lo cual es seguro, pero algunos usuarios podrían no notar de inmediato qué regla de contraseña falta si no leen el texto auxiliar.",
    ]:
        add_p(doc, err, indent=0.5, space_after=4)

    add_p(doc, "Notas:", bold=True, indent=0.25, space_after=4)
    for nota in [
        "→ En el módulo de registro (/registro) e inicio de sesión (/ingresar), se podría agregar un botón de 'mostrar/ocultar contraseña' para facilitar la verificación visual al usuario.",
        "→ En /evaluar/mi-producto, cuando el servicio de IA no esté disponible, se podría redirigir automáticamente al buscador directo TF-IDF mostrando una notificación discreta.",
        "→ En /convocatorias, se recomienda habilitar una carga de convocatorias de demostración en entorno local para facilitar las pruebas de postulación.",
    ]:
        add_p(doc, nota, indent=0.5, space_after=4)

    doc.add_page_break()

    # =========================================================================
    # ANEXO 10: DOCUMENTOS DE HEURÍSTICAS DE NIELSEN
    # =========================================================================
    add_p(doc, "Anexo 10: Documentos de Heurísticas de Nielsen", bold=True, space_after=6)
    add_p(doc, "1.  Metodología", bold=True, space_after=6)
    add_p(doc, "1.1  Comparación entre Usabilidad y Experiencia del usuario", bold=True, indent=0.25, space_after=4)
    add_p(
        doc,
        "Cuando hablamos de Usabilidad, podemos referenciar al grado en que un producto puede ser usado para conseguir metas específicas con efectividad y eficiencia; es por eso que, como objetivo, la Usabilidad busca conseguir que la aplicación web LicitaFácil sea fácil de utilizar.",
        indent=0.5,
        space_after=6,
    )
    add_p(
        doc,
        "Por otro lado, al referirnos a experiencia de usuario nos enfocamos en la satisfacción conseguida en el empresario o representante MYPE durante su interacción con la herramienta web.",
        indent=0.5,
        space_after=6,
    )

    add_p(doc, "1.2  Métodos de evaluación de usabilidad", bold=True, indent=0.25, space_after=4)
    add_p(
        doc,
        "El método para la evaluación de usabilidad es un procedimiento sistemático para grabar datos relacionados con la interacción del usuario final con un producto software o sistema. Los datos recolectados son analizados y evaluados para determinar la usabilidad del producto.",
        indent=0.5,
        space_after=6,
    )

    add_p(doc, "1.2.1  Pruebas de usabilidad", bold=True, indent=0.5, space_after=4)
    add_p(
        doc,
        "Según IDF (Interaction Design Foundation), las pruebas de usabilidad se definen como la práctica de probar lo fácil que un diseño es de usar en un grupo de usuarios representativos. Por lo general, implica observar a los usuarios cuando intentan completar las tareas y se realizan de manera constante desde el desarrollo inicial hasta la liberación del producto.",
        indent=0.75,
        space_after=6,
    )
    add_p(doc, "Podemos mencionar los diferentes métodos, tales como:", indent=0.75, space_after=4)
    for m_title, m_desc in [
        ("Ordenamiento de Tarjetas: ", "Nos centramos en el agrupamiento y ordenamiento de tarjetas que poseen conceptos generales y específicos del sistema, con el objetivo de encontrar los patrones necesarios para determinar la forma de las acciones o contenido que el usuario espera ver en la interfaz."),
        ("Pensamiento en voz alta: ", "En este tipo de prueba se le solicita al usuario que exprese en voz alta sus pensamientos, emociones, sensaciones y opiniones de cada acción que realiza."),
        ("Co-descubrimiento: ", "Participan dos usuarios en la prueba de usabilidad, los cuales deben realizar ciertas acciones diseñadas por los expertos, con el objetivo de encontrar y comentar problemas en voz alta de un sistema dado."),
        ("Pruebas en Papel: ", "Consiste en evaluar una interfaz de usuario mediante modelos mostrados en papel para determinar si cumple o no las necesidades reales del usuario del sistema."),
    ]:
        add_bullet(doc, m_desc, indent=1.0, bold_prefix=m_title)

    add_p(doc, "1.2.2  Evaluación Heurística", bold=True, indent=0.5, space_after=4)
    add_p(
        doc,
        "La evaluación Heurística es la ciencia del descubrimiento y el conjunto de principios que sigue un experto para realizar una investigación. En el ámbito de Ciencias de la Computación, las evaluaciones heurísticas consisten en un análisis técnico que busca identificar los errores de usabilidad y mostrar oportunidades de optimización.",
        indent=0.75,
        space_after=6,
    )
    add_p(
        doc,
        "Estas pruebas son una forma eficiente y accesible de asegurar la usabilidad de una interfaz, permitiendo encontrar hasta un 80% de los errores más frecuentes por medio de una serie de verificaciones y consecuciones de objetivos.",
        indent=0.75,
        space_after=6,
    )
    add_p(doc, "Gracias a estas pruebas podemos medir:", indent=0.75, space_after=4)
    for med in ["El éxito de las tareas", "Tiempo de las tareas", "Errores", "Satisfacción subjetiva"]:
        add_bullet(doc, med, indent=1.0)

    add_p(doc, "A continuación, se presenta la escala de frecuencia y severidad:", indent=0.75, space_after=6)
    t_scale = doc.add_table(rows=6, cols=2)
    t_scale.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_scale.style = "Table Grid"
    scale_rows = [
        ("Frecuencia", "Severidad"),
        ("(4) >90%", "(4) Catastrófico"),
        ("(3) 51-90%", "(3) Mayor"),
        ("(2) 11-50%", "(2) Menor"),
        ("(1) 1-10%", "(1) Cosmético"),
        ("(0) 0%", "(0) No es un problema"),
    ]
    for r_idx, (c1, c2) in enumerate(scale_rows):
        row = t_scale.rows[r_idx]
        row.cells[0].text = c1
        row.cells[1].text = c2
        if r_idx == 0:
            for cell in row.cells:
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.bold = True
    add_p(doc, "", space_after=6)

    add_p(doc, "1.2.2.1  Interpretación de las escalas de Frecuencia y Severidad", bold=True, indent=0.5, space_after=4)
    add_p(doc, "De esta tabla, podemos sacar lo siguiente:", indent=0.75, space_after=4)
    add_p(doc, "Severidad: Siendo esta el nivel de gravedad del problema identificado. Gracias a la severidad podemos identificar problemas más peligrosos, que comprometen la usabilidad del sistema.", indent=0.75, space_after=4)
    add_p(doc, "Frecuencia: Se refiere al grado de ocurrencia del problema identificado. Con esto, es posible saber qué tan habitual o repetido es el problema dentro del sistema.", indent=0.75, space_after=4)
    add_p(doc, "Criticidad: Es la suma de la severidad más la frecuencia. Con esto, es posible determinar qué problemas son más críticos o cruciales, que ameritan una solución más rápida.", indent=0.75, space_after=6)

    add_p(doc, "1.2.2.2  Principios Heurísticos", bold=True, indent=0.5, space_after=4)
    add_p(doc, "A continuación, se mencionan los principios Heurísticos de Nielsen:", indent=0.75, space_after=4)
    heuristics = [
        ("Visibilidad del estado del sistema: ", "¿El usuario sabe qué está pasando? El sistema SIEMPRE debe informar al usuario de lo que está haciendo, es decir, proveer feedback en un tiempo razonable."),
        ("Conexión entre el sistema y mundo real: ", "El sistema y el usuario tienen que hablar en el mismo idioma, siguiendo las convenciones del entorno del usuario."),
        ("Uso y control de usuario: ", "Tener sensación de control y no tener miedo de efectuar acciones y probar cosas nuevas es de vital importancia para que la persona interactúe y aprenda por sí misma."),
        ("Consistencia y estándares: ", "Es muy importante tener consistencia a lo largo de todo el sistema y no ir variando los elementos y su funcionamiento en cada pantalla."),
        ("Prevención de errores: ", "Lo ideal es que nunca haya errores, con instrucciones claras de qué se debe hacer en cada pantalla y validación en línea de formularios."),
        ("Reconocer mejor que recordar: ", "El usuario dispone de poca memoria a corto plazo, por lo que minimiza el uso de su memoria colocando las opciones a la vista o de fácil acceso."),
        ("Uso eficiente y flexibilidad: ", "El diseño debe servir tanto para usuarios inexpertos como expertos."),
        ("Diseño práctico y minimalista: ", "No todas las acciones pueden estar a la vista; manejar correctamente las jerarquías visuales y el espacio en blanco."),
        ("Ayuda, diagnóstico y recuperación de errores: ", "En el caso de que haya una situación de error, el sistema debe indicar al usuario qué ha pasado y cómo resolverlo."),
        ("Ayuda y documentación: ", "Es importante verificar que el sistema ofrezca ayuda relevante al contexto del usuario, cajas de búsqueda, etc."),
        ("Habilidades: ", "El sistema debería anticipar las habilidades y conocimientos del usuario para ofrecer información adaptada."),
        ("Interacción con el usuario placentera y respetuosa: ", "Las interacciones de los usuarios con el sistema deben favorecer la calidad de su trabajo."),
        ("Privacidad: ", "El sistema debe ayudar a proteger la privacidad de los datos empresariales del usuario."),
    ]
    for idx, (ht, hd) in enumerate(heuristics, 1):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.75)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.5
        r1 = p.add_run(f"{idx}. {ht}")
        r1.bold = True
        r1.font.name = "Arial"
        r1.font.size = Pt(11)
        r2 = p.add_run(hd)
        r2.font.name = "Arial"
        r2.font.size = Pt(11)

    # 2. Preparación
    add_p(doc, "2.  Preparación", bold=True, space_after=6)
    add_p(doc, "2.1  Sector", bold=True, indent=0.25, space_after=4)
    add_p(
        doc,
        "La aplicación web LicitaFácil está enfocada en el sector de 'Contrataciones Públicas y MYPES del Perú' (con foco especial en la región La Libertad), por lo que se debe cuidar la privacidad de los documentos empresariales y datos financieros compartidos.",
        indent=0.5,
        space_after=4,
    )
    add_p(
        doc,
        "La aplicación está dirigida a empresarios, gerentes y encargados de licitaciones de MYPES, por lo que se requiere de interfaces limpias, jerarquías visuales claras, terminología comprensible (traduciendo códigos CUBSO y métricas OECE) y uso estratégico de alertas.",
        indent=0.5,
        space_after=6,
    )

    add_p(doc, "2.2  Elección de principios heurísticos", bold=True, indent=0.25, space_after=4)
    add_p(doc, "Dentro de los principios heurísticos establecidos anteriormente, se procede a la selección de los principios que se adaptan a esta evaluación de las interfaces de LicitaFácil:", indent=0.5, space_after=4)
    for sel_h in [
        "Visibilidad del estado del sistema.",
        "Uso y control de usuario.",
        "Consistencia y estándares.",
        "Prevención de errores.",
        "Reconocer mejor que recordar.",
        "Uso eficiente y flexibilidad.",
        "Diseño práctico y minimalista.",
        "Interacción con el usuario placentera y respetuosa.",
        "Privacidad.",
    ]:
        add_bullet(doc, sel_h, indent=0.75)

    add_p(doc, "2.3  Herramienta de evaluación:", bold=True, indent=0.25, space_after=4)
    add_p(doc, "Se presenta la siguiente tabla de evaluación donde se contempla lo siguiente:", indent=0.5, space_after=4)
    for col_d in [
        ("Interfaz: ", "Nombre de la interfaz a evaluar."),
        ("Frecuencia: ", "Descripción de la frecuencia del problema encontrado."),
        ("Impacto: ", "Nivel de impacto del problema relacionado a los usuarios."),
        ("Persistencia: ", "El problema se resuelve con una serie de pasos o reiteradamente aparece."),
    ]:
        add_bullet(doc, col_d[1], indent=0.75, bold_prefix=col_d[0])

    add_p(doc, "2.4  Herramienta de recolección, selección y clasificación", bold=True, indent=0.25, space_after=4)
    add_p(doc, "Se presenta la matriz donde tenemos lo siguiente:", indent=0.5, space_after=4)
    for col_d in [
        ("Pantalla: ", "El nombre de la interfaz a evaluar."),
        ("Problema: ", "Problema encontrado, especificado y explicado detalladamente."),
        ("Recomendación: ", "Recomendaciones que el evaluador enfatiza para las correcciones necesarias."),
        ("Prioridad: ", "Escala de prioridades, según Nielsen, explicadas en la tabla de Frecuencia y Severidad."),
    ]:
        add_bullet(doc, col_d[1], indent=0.75, bold_prefix=col_d[0])

    add_p(doc, "2.5  Herramienta de contrastación entre las heurísticas seleccionadas y las interfaces de la aplicación", bold=True, indent=0.25, space_after=4)
    for col_d in [
        ("Interfaz: ", "Nombre de la interfaz de la aplicación a evaluar."),
        ("Heurística Seleccionada: ", "Heurística seleccionada que será el indicador a evaluar con respecto a la interfaz."),
        ("Comentario: ", "Comentario del experto que evaluó la interfaz."),
    ]:
        add_bullet(doc, col_d[1], indent=0.75, bold_prefix=col_d[0])

    add_p(doc, "2.6  Selección de evaluadores", bold=True, indent=0.25, space_after=4)
    add_p(doc, "Para las evaluaciones dadas, se convocará a un grupo de expertos en usabilidad y contrataciones públicas, a quienes se les entregará la herramienta detallada anteriormente para la evaluación de las interfaces de LicitaFácil.", indent=0.5, space_after=6)

    # 3. Ejecución
    add_p(doc, "3.  Ejecución", bold=True, space_after=6)
    add_p(doc, "3.1  Distribución de datos en tabla de evaluación:", bold=True, indent=0.25, space_after=4)
    add_p(doc, "Se procede a tabular los datos en la tabla de evaluación, descrita anteriormente.", indent=0.5, space_after=6)

    t_eval = doc.add_table(rows=10, cols=4)
    t_eval.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_eval.style = "Table Grid"
    eval_data = [
        ("PANTALLA", "FRECUENCIA", "IMPACTO", "PERSISTENCIA"),
        ("Registro de empresa (Ver anexo 1)", "Comúnmente, cada vez que una empresa nueva se registraba", "3", "Se resuelve con tareas que tiene que desarrollar el programador"),
        ("Inicio de sesión (Ver anexo 2)", "Comúnmente, cada vez que un usuario iniciaba sesión", "3", "Se resuelve con tareas que tiene que desarrollar el programador"),
        ("Evaluar mi producto y Candidatos CUBSO (Ver anexo 3)", "Ocasionalmente, cuando no hay clave de API Gemini configurada", "4", "Se resuelve con fallback automático al buscador TF-IDF"),
        ("Análisis de mercado CUBSO (Ver anexo 4)", "Rara vez, cuando el bien tiene menos de 5 adjudicaciones", "2", "Depende de los datos históricos del OECE"),
        ("Panorama del mercado (Ver anexo 5)", "Rara vez, al aplicar múltiples filtros combinados", "2", "Se resuelve optimizando la respuesta de filtros"),
        ("Convocatorias vigentes (Ver anexo 6)", "Comúnmente en entorno local sin base de datos en vivo", "3", "Depende de la configuración de la ingesta diaria"),
        ("Perfil de empresa y Documentos (Ver anexo 7)", "Rara vez, al gestionar documentos PDF sin fecha de vigencia", "3", "Se resuelve con validaciones en el formulario"),
        ("Consorcios (Ver anexo 8)", "Rara vez, al intentar invitar socios sin RUC válido", "2", "Se resuelve con validación de RUC en línea"),
        ("Asistente de postulación HU-014 (Ver anexo 9)", "Rara vez, al consultar sin perfil empresarial completo", "3", "Se resuelve guiando al usuario a completar su perfil"),
    ]
    for r_idx, row_vals in enumerate(eval_data):
        row = t_eval.rows[r_idx]
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.text = val
            if r_idx == 0:
                set_cell_shading(cell, "FFF200")
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.bold = True
                        r.font.size = Pt(9)
            else:
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(9)
    add_p(doc, "", space_after=8)

    add_p(doc, "3.2  Distribución de datos en herramienta seleccionada:", bold=True, indent=0.25, space_after=4)
    add_p(doc, "Se procede a distribuir los datos en la herramienta establecida, descrita anteriormente:", indent=0.5, space_after=6)

    t_prob = doc.add_table(rows=10, cols=4)
    t_prob.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_prob.style = "Table Grid"
    prob_data = [
        ("PANTALLA", "PROBLEMA", "RECOMENDACIÓN", "PRIORIDAD"),
        ("Registro de empresa (Ver anexo 1)", "El botón 'Crear mi cuenta' permanece deshabilitado sin opción de ver la contraseña escrita.", "Agregar un botón de mostrar/ocultar contraseña en los campos de clave.", "3"),
        ("Inicio de sesión (Ver anexo 2)", "No cuenta con opción visible de recuperación rápida de contraseña en entorno local.", "Agregar enlace de recuperación o soporte visible.", "3"),
        ("Evaluar mi producto y Candidatos CUBSO (Ver anexo 3)", "Si falla la API de Gemini (HTTP 503), el usuario debe hacer clic manual en el botón de respaldo.", "Redirigir automáticamente al catálogo TF-IDF con un aviso informativo.", "4"),
        ("Análisis de mercado CUBSO (Ver anexo 4)", "Abundancia de términos estadísticos (P25, P75, dispersión) para usuarios no técnicos.", "Mantener tooltips explicativos breves junto a cada cuartil.", "2"),
        ("Panorama del mercado (Ver anexo 5)", "Muchos filtros disponibles simultáneamente pueden abrumar en pantallas pequeñas.", "Agrupar filtros avanzados en un panel colapsable.", "2"),
        ("Convocatorias vigentes (Ver anexo 6)", "En entorno local sin BD en vivo muestra estado vacío.", "Incluir datos de muestra (seed) para pruebas locales.", "3"),
        ("Perfil de empresa y Documentos (Ver anexo 7)", "El usuario debe recordar subir sus PDFs vigentes manualmente.", "Mostrar recordatorio de documentos próximos a vencer.", "3"),
        ("Consorcios (Ver anexo 8)", "El estado vacío no muestra un ejemplo de cómo funciona un consorcio.", "Agregar breve guía de 3 pasos sobre consorcios.", "2"),
        ("Asistente de postulación HU-014 (Ver anexo 9)", "Requiere perfil completo para dar recomendaciones precisas.", "Mostrar porcentaje de completitud del perfil dentro del widget.", "3"),
    ]
    for r_idx, row_vals in enumerate(prob_data):
        row = t_prob.rows[r_idx]
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.text = val
            if r_idx == 0:
                set_cell_shading(cell, "FFF200")
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.bold = True
                        r.font.size = Pt(9)
            else:
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(9)
    add_p(doc, "", space_after=8)

    add_p(doc, "3.3  Distribución de datos con las heurísticas seleccionadas:", bold=True, indent=0.25, space_after=4)
    add_p(doc, "Se procede a hacer una contrastación entre las interfaces con respecto a las heurísticas seleccionadas:", indent=0.5, space_after=6)

    t_heur = doc.add_table(rows=10, cols=4)
    t_heur.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_heur.style = "Table Grid"
    heur_data = [
        ("Número", "Interfaz", "Heurística Seleccionada", "Comentario"),
        ("1", "Registro de empresa (Ver anexo 1)", "Prevención de errores. Visibilidad del estado del sistema.", "Las validaciones en línea previenen envíos erróneos; se recomienda añadir botón para ver la contraseña."),
        ("2", "Inicio de sesión (Ver anexo 2)", "Uso y control de usuario. Consistencia y estándares.", "Interfaz limpia y consistente con el resto del portal web."),
        ("3", "Evaluar mi producto y Candidatos CUBSO (Ver anexo 3)", "Ayuda, diagnóstico y recuperación de errores.", "El fallback sin IA evita bloqueos, pero debería activarse con menor fricción."),
        ("4", "Análisis de mercado CUBSO (Ver anexo 4)", "Conexión entre el sistema y mundo real.", "Traduce datos complejos del OECE a rangos de precios claros en soles (S/)."),
        ("5", "Panorama del mercado (Ver anexo 5)", "Diseño práctico y minimalista. Uso eficiente y flexibilidad.", "Gráficos y mapa del Perú bien organizados; filtros avanzados podrían colapsarse."),
        ("6", "Convocatorias vigentes (Ver anexo 6)", "Visibilidad del estado del sistema.", "Informa con claridad cuando la base de convocatorias en vivo no está configurada."),
        ("7", "Perfil de empresa y Documentos (Ver anexo 7)", "Privacidad. Reconocer mejor que recordar.", "Bóveda privada con indicador claro de cuota (0 de 80 documentos / 50 MB)."),
        ("8", "Consorcios (Ver anexo 8)", "Ayuda y documentación.", "Formulario claro para crear consorcios e invitar socios."),
        ("9", "Asistente de postulación HU-014 (Ver anexo 9)", "Uso eficiente y flexibilidad. Interacción placentera.", "Los chips de consulta rápida facilitan el uso tanto a usuarios nuevos como expertos."),
    ]
    for r_idx, row_vals in enumerate(heur_data):
        row = t_heur.rows[r_idx]
        for c_idx, val in enumerate(row_vals):
            cell = row.cells[c_idx]
            cell.text = val
            if r_idx == 0:
                set_cell_shading(cell, "D9D9D9")
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.bold = True
                        r.font.size = Pt(9)
            else:
                for p in cell.paragraphs:
                    for r in p.runs:
                        r.font.size = Pt(9)
    add_p(doc, "", space_after=8)

    # 4. Conclusiones
    add_p(doc, "4.  Conclusiones", bold=True, space_after=6)
    add_p(doc, "Se han encontrado los problemas señalados anteriormente, en su mayoría problemas de validación, retroalimentación ante fallos de API externa y guía para usuarios nuevos, los cuales han sido identificados, localizados y priorizados.", indent=0.25, space_after=6)
    add_p(doc, "Los problemas críticos han sido documentados para su atención por el equipo de desarrollo, sirviendo este documento para visualizar oportunidades de mejora en el flujo de evaluación de licitaciones públicas para MYPES del Perú.", indent=0.25, space_after=6)
    add_p(doc, "Esta prueba heurística ha permitido encontrar detalles específicos, como la fricción en el respaldo sin IA y la necesidad de datos de demostración en convocatorias vigentes.", indent=0.25, space_after=8)

    # 5. Gráficos
    add_p(doc, "5.  Gráficos", bold=True, space_after=6)
    anexos_graficos = [
        ("5.1  Anexo 1:", "Ventana de Registro de Empresa (datos erróneos)", ["registro_error"]),
        ("5.2  Anexo 2:", "Ventana de Inicio de Sesión de la empresa", ["login"]),
        ("5.3  Anexo 3:", "Ventana de Evaluación de Producto y Candidatos CUBSO", ["evaluar"]),
        ("5.4  Anexo 4:", "Ventana de Análisis de Mercado CUBSO", ["mercado"]),
        ("5.5  Anexo 5:", "Ventana de Panorama del Mercado OECE", ["panorama"]),
        ("5.6  Anexo 6:", "Ventana de Convocatorias Vigentes", ["convocatorias"]),
        ("5.7  Anexo 7:", "Ventana de Perfil de Empresa y Documentos", ["perfil"]),
        ("5.8  Anexo 8:", "Ventana de Gestión de Consorcios", ["consorcio"]),
        ("5.9  Anexo 9:", "Ventana del Asistente de Postulación (HU-014)", ["asistente"]),
    ]
    for title, cap, imgs in anexos_graficos:
        add_p(doc, title, bold=True, indent=0.25, space_after=4)
        add_image_block(doc, cap, imgs)

    # 5.9.1 - 5.9.6 Estado final de las variables
    estados_finales = [
        ("5.9.1  Estado final de las variables:", "Ventana de Inicio / Landing Page de LicitaFácil", ["landing"]),
        ("5.9.2  Estado final de las variables:", "Ventana de Respaldo sin IA y Búsqueda Directa CUBSO", ["candidatos_503", "candidatos_directo"]),
        ("5.9.3  Estado final de las variables:", "Ventana de Bóveda de Documentos de la Empresa", ["documentos"]),
        ("5.9.4  Estado final de las variables:", "Ventana de Perfil de Empresa (/perfil)", ["perfil"]),
        ("5.9.5  Estado final de las variables:", "Ventana de Análisis de Mercado (/mercado)", ["mercado"]),
        ("5.9.6  Estado final de las variables:", "Ventana del Asistente de Postulación (/perfil + widget)", ["asistente"]),
    ]
    for title, cap, imgs in estados_finales:
        add_p(doc, title, bold=True, indent=0.25, space_after=4)
        add_p(doc, "Se adjunta screens de las pruebas:", indent=0.5, space_after=4)
        add_image_block(doc, cap, imgs)

    doc.add_page_break()

    # =========================================================================
    # ANEXO 11: ENCUESTA REALIZADA A EMPRESARIOS MYPES POST LICITAFÁCIL
    # =========================================================================
    add_p(doc, "Anexo 11: Encuesta realizada a empresarios MYPES post LicitaFácil", bold=True, space_after=6)
    add_p(doc, "Cuestionario de Evaluación de Satisfacción de LicitaFácil", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=4, size=12)
    add_p(doc, "Dirigido a empresarios y representantes de MYPES del Perú (región La Libertad) que evaluaron vender bienes al Estado peruano.", align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8, size=10)

    preguntas = [
        ("1. ¿Los datos históricos de precios y competencia mostrados en la aplicación son suficientes para usted? *", ["Sí, son suficientes", "Me gustaría que muestre datos más específicos"]),
        ("2. ¿La aplicación le motiva a evaluar nuevas oportunidades de venta al Estado peruano? *", ["Sí, para ampliar mis ventas", "No"]),
        ("3. ¿La aplicación le ayuda a identificar si su precio es competitivo frente al mercado público? *", ["Sí, los rangos de precios son claros", "Sí, pero necesito más detalle", "No"]),
        ("4. ¿Está conforme con el uso de la aplicación web? *", ["Sí, es muy fácil de usar", "No, los botones no me señalan claramente a dónde debo ir", "No, hay muchas pantallas para hacer una sola evaluación"]),
        ("5. ¿Recomendaría a otros empresarios MYPES usar la aplicación? *", ["Sí", "No"]),
        ("6. ¿Le gusta el diseño de nuestra aplicación web? *", ["Sí, es agradable a la vista e intuitivo", "No, falta más contraste y textos grandes", "No, está muy recargado"]),
        ("7. ¿Ha tenido problemas al usar la aplicación? *", ["No, ha trabajado con normalidad", "Sí, se ha demorado en cargar los resultados", "Sí, mostró un error al clasificar mi producto"]),
        ("8. ¿Qué tan útil le es la sección del Asistente de Postulación (HU-014) y análisis de mercado? *", ["Escala del 1 al 10 (1 = Nada útil, 10 = Muy útil)"]),
    ]
    for q_text, opts in preguntas:
        add_p(doc, q_text, bold=True, indent=0.25, space_after=3)
        for opt in opts:
            add_p(doc, f"○  {opt}", indent=0.5, space_after=2)
        add_p(doc, "Si su respuesta requiere detalle: ___________________________________________", indent=0.5, space_after=6, size=10)

    doc.add_page_break()

    # =========================================================================
    # ANEXO 12: ENTREVISTA REALIZADA A EMPRESARIOS MYPES
    # =========================================================================
    add_p(doc, "Anexo 12: Entrevista realizada a empresarios MYPES después del uso de LicitaFácil", bold=True, space_after=6)
    add_p(doc, "a. Entrevista a empresarios:", bold=True, indent=0.25, space_after=4)
    add_p(doc, "[INSERTAR AQUÍ EL ENLACE AL VIDEO DE LA ENTREVISTA, EJ. https://www.youtube.com/watch?v=...]", indent=0.5, space_after=8)
    add_p(doc, "b. Fotos de la entrevista realizada:", bold=True, indent=0.25, space_after=6)
    add_placeholder_box(doc, "FOTOS DE ENTREVISTA A EMPRESARIOS MYPES", "Pegar aquí las fotografías de la entrevista realizada a los empresarios o representantes de MYPES.")

    # =========================================================================
    # ANEXO 13: CORREO DE VALIDACIÓN DEL ESPECIALISTA
    # =========================================================================
    add_p(doc, "Anexo 13: Correo de validación del especialista en contrataciones públicas", bold=True, space_after=6)
    add_placeholder_box(doc, "CORREO DE VALIDACIÓN DEL ESPECIALISTA", "Pegar aquí la captura de pantalla del correo electrónico de validación emitido por el especialista en contrataciones públicas / OECE.")

    # =========================================================================
    # ANEXO 14: EVIDENCIA DE DESPLIEGUE EN RENDER
    # =========================================================================
    add_p(doc, "Anexo 14: Evidencia de Despliegue y Aprobación en Render", bold=True, space_after=6)
    add_placeholder_box(doc, "CAPTURA DE DESPLIEGUE EN RENDER / PRODUCCIÓN", "Pegar aquí la captura de pantalla del dashboard de Render o correo de confirmación de despliegue exitoso de LicitaFácil.")

    # =========================================================================
    # SECCIONES FINALES (2, 3 y 4 del PDF)
    # =========================================================================
    add_p(doc, "2.  Evidencias de la ejecución de la propuesta (diseños de sesiones, talleres, fotos, etc.)", bold=True, space_after=6)
    add_placeholder_box(doc, "EVIDENCIAS DE EJECUCIÓN DE LA PROPUESTA", "Pegar aquí las fotografías de sesiones de prueba, talleres con empresarios MYPES y evidencias de ejecución.")

    add_p(doc, "3.  R.D. que aprueba el proyecto de investigación", bold=True, space_after=6)
    add_placeholder_box(doc, "RESOLUCIÓN DIRECTORAL (R.D.)", "Pegar aquí la imagen o documento escaneado de la Resolución Directoral que aprueba el proyecto de investigación.")

    add_p(doc, "4.  Constancia de la Institución y/o organización donde se ha desarrollado la propuesta de investigación.", bold=True, space_after=6)
    add_placeholder_box(doc, "CONSTANCIA DE LA INSTITUCIÓN / ORGANIZACIÓN", "Pegar aquí la carta o constancia firmada por la institución u organización donde se desarrolló la propuesta.")

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    doc.save(OUTPUT_PATH)
    print("Documento generado en:", OUTPUT_PATH)


if __name__ == "__main__":
    build_document()
