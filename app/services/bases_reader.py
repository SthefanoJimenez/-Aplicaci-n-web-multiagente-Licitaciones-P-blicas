import functools
import glob
import html
import io
import logging
import os
import re
import shutil
import subprocess
import tempfile
import threading
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

import config
from services import bases_download, schedule

# pypdf avisa por cada diccionario repetido de los PDF del SEACE; no afecta la lectura
logging.getLogger("pypdf").setLevel(logging.ERROR)

READABLE_SUFFIXES = (".pdf", ".docx", ".doc")
SCANNED_CHARS_PER_PAGE = 200      # menos en promedio = PDF escaneado (SP-005)
CHARS_PER_TOKEN = 4               # estimación del SP-005
SHORT_SECTION_TOKENS = 150        # menos suele ser una línea del índice (SP-006, 28/10)
MAX_SECTION_CHARS = 12000        # las secciones reales medidas llegan a ~7000; sin final claro se corta aquí
OCR_DPI = 150
OCR_MAX_PAGES = 160               # la base escaneada más larga del SP-005 tiene 137 páginas
GEMINI_MAX_PAGES = 400            # Gemini admite hasta 1000 páginas por PDF; más que esto no es una base
GEMINI_PAGES_PER_CALL = 10        # páginas escaneadas por pedido. Eran 30 hasta el 20/11/2026: una respuesta
                                  # tan larga puede cortarse y perder justo las páginas de los requisitos

INDEX_LEADERS = re.compile(r"\.{4,}|…{2,}|_{4,}")
# 04/12/2026: «Anexo N° 6» al comienzo de una línea dentro de los requisitos («…según el\nAnexo N° 6») cortaba
# la sección a los ~300 caracteres (bases 1266167 y 1266294). Ahora cortan los títulos: «CAPÍTULO»,
# «ANEXO(S)» o «SECCIÓN» en mayúsculas, o «Capítulo IV» / «Sección II» con número romano.
NEXT_SECTION_PATTERN = re.compile(r"\n[ \t]*(CAP[IÍ]TULO|ANEXOS?|SECCI[OÓ]N)\s|\n[ \t]*(Cap[ií]tulo|Secci[oó]n)[ \t]+[IVX]+\b"
                                  r"|(?i:\n\s*[0-9.]*\s*factores\s+de\s+evaluaci)")
# "PROPUESTA DE": en algunas bases el requerimiento titula "10.1. PROPUESTA DE REQUISITOS DE CALIFICACIÓN"
# (hallado con --diagnosticar-bases en la base 1248982 del SP-005, página 32).
# Numeración con coma: el OCR lee "10." como "10," y "10.1" como "10,1" (base 1262730, página 33, 03/11/2026).
# Puntos repetidos tras el numeral: "XVI... REQUISITOS DE CALIFICACIÓN OBLIGATORIOS" (base 1266149, página 34,
# 20/11/2026). Hasta 3: los índices usan 4 o más (INDEX_LEADERS) y esas líneas se descartan aparte.
# 04/12/2026: el OCR deja basura antes del título: «EREQUISITOS DE CALIFICACIÓN», «ye Las REQUISITOS…»,
# «A 3.5.2 REQUISITOS…» (base 1266413). Se toleran hasta dos palabritas de 1 a 3 letras (noise) o una mayúscula
# pegada (stuck), pero entonces el título debe ir en mayúsculas (is_heading).
HEADING_PREFIX = re.compile(r"(^|\n)[ \t|\-–—()\[\]!_*•]*(?P<noise>(?:[a-zñáéíóú]{1,3}[ \t]+){1,2})?"
                            r"(?P<chapter>cap[ií]tulo[ \t]+[ivx0-9]+[ \t]*[:.\-–]?[ \t]*)?"
                            r"(?P<number>[0-9]+([.,][0-9]+)*[.,]{0,3}|[a-z]\.|[ivx]+[.,]{1,3})?[ \t]*"
                            r"(propuesta[ \t]+de[ \t]+)?(?P<stuck>[A-ZÁÉÍÓÚÑ])?$", re.I)


def _spaced(word):
    """Tolera un espacio suelto entre letras ("R EQUISITOS"), como deja pypdf en algunos PDF."""
    return r"\s?".join(re.escape(ch) for ch in word)


# 04/12/2026: también en singular, «3.4.1 REQUISITO DE CALIFICACIÓN ADICIONAL» (base 1264258)
REQUIREMENTS_PATTERN = re.compile(_spaced("requisito") + r"\s?s?\s+" + _spaced("de") + r"\s+"
                                  + "(" + _spaced("calificaci") + "|" + _spaced("habilitaci") + ")", re.I)


@dataclass
class Section:
    """Sección de requisitos encontrada: su texto y en qué página empieza cada carácter."""
    text: str
    document: str                       # nombre del archivo dentro de lo descargado
    source: str                         # "texto" u "ocr"
    page_marks: list = field(default_factory=list)   # [(posición en text, página)]; vacío en Word
    ocr_engine: str | None = None       # con source "ocr": "gemini" o "tesseract" (20/11/2026)

    def page_at(self, position):
        page = None
        for start, number in self.page_marks:
            if start <= position:
                page = number
        return page


@dataclass
class ReadResult:
    status: str                          # "extraido", "seccion_no_encontrada" o "no_legible"
    section: Section | None = None
    detail: str = ""
    schedule: object = None              # schedule.ScheduleResult de los documentos leídos (HU-018), o None
    context: str = ""                    # partes de las bases fuera de la sección que también se analizan
                                         # (cuantía, consorcio, personal clave, equipamiento; 20/11/2026)
    used_gemini: bool = False            # alguna página escaneada se leyó con Gemini
    gemini_failed: bool = False          # Gemini no respondió en alguna (se usó tesseract): vale reintentar


# ---------------------------------------------------------------------------
# Abrir lo descargado
# ---------------------------------------------------------------------------
def _archive_tools():
    """Herramientas para RAR y 7z en orden de preferencia (prueba del SP-006, 27/10/2026)."""
    tools = []
    if shutil.which("bsdtar"):
        tools.append(lambda src, dst: ["bsdtar", "-xf", src, "-C", dst])
    elif shutil.which("tar"):
        try:
            version = subprocess.run(["tar", "--version"], capture_output=True, text=True, timeout=10).stdout.lower()
        except (OSError, subprocess.SubprocessError):
            version = ""
        if "bsdtar" in version or "libarchive" in version:      # macOS: tar es bsdtar
            tools.append(lambda src, dst: ["tar", "-xf", src, "-C", dst])
    if shutil.which("unar"):
        tools.append(lambda src, dst: ["unar", "-q", "-f", "-o", dst, src])
    if shutil.which("7z"):
        tools.append(lambda src, dst: ["7z", "x", "-y", f"-o{dst}", src])
    return tools


def _extract_archive(content, suffix):
    for command in _archive_tools():
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / f"archivo.{suffix}"
            source.write_bytes(content)
            out = Path(tmp) / "x"
            out.mkdir()
            try:
                subprocess.run(command(str(source), str(out)), capture_output=True, timeout=300)
            except (OSError, subprocess.SubprocessError):
                continue
            files = [(p.name, p.read_bytes()) for p in sorted(out.rglob("*"))
                     if p.is_file() and p.suffix.lower() in READABLE_SUFFIXES]
            files = [(n, b) for n, b in files if b]           # el 7z de Ubuntu deja archivos vacíos
            if files:
                return files
    return []


def documents_in(content):
    """[(nombre, bytes)] de los PDF y Word que hay en lo descargado."""
    kind = bases_download.detect_kind(content[:8192])
    if kind in ("docx", "xlsx", "zip"):
        # Los primeros bytes no bastan: un ZIP que trae un Word sin comprimir también dice "word/".
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as archive:
                kind = "docx" if "word/document.xml" in archive.namelist() else "zip"
        except zipfile.BadZipFile:
            return []
    if kind == "pdf":
        return [("bases.pdf", content)]
    if kind == "docx":
        return [("bases.docx", content)]
    if kind == "doc":
        return [("bases.doc", content)]
    if kind == "zip":
        try:
            with zipfile.ZipFile(io.BytesIO(content)) as archive:
                inner = [(Path(n).name, archive.read(n)) for n in archive.namelist()
                         if n.lower().endswith(READABLE_SUFFIXES) and not n.startswith("__MACOSX")]
        except zipfile.BadZipFile:
            return []
        return [(n, b) for n, b in inner if b]
    if kind in ("rar", "7z"):
        return _extract_archive(content, kind)
    return []


# ---------------------------------------------------------------------------
# Texto por página
# ---------------------------------------------------------------------------
def pdf_pages(content):
    return pdf_pages_info(content)[0]


BIG_IMAGE_SIDE = 400            # px: el logo y la franja lateral de las bases miden menos de un lado
IMAGE_PAGE_MAX_CHARS = 1000     # una página con imagen grande y menos texto que esto se lee con OCR


def _has_big_image(page):
    """True si la página trae una imagen de al menos 400 × 400 px (sin decodificarla)."""
    try:
        xobjects = page["/Resources"].get_object().get("/XObject")
        if not xobjects:
            return False
        for ref in xobjects.get_object().values():
            obj = ref.get_object()
            if (obj.get("/Subtype") == "/Image" and int(obj.get("/Width", 0)) >= BIG_IMAGE_SIDE
                    and int(obj.get("/Height", 0)) >= BIG_IMAGE_SIDE):
                return True
    except Exception:
        return False
    return False


def pdftotext_path():
    """pdftotext de Poppler: en el PATH, en POPPLER_PATH o junto a pdftoppm (Poppler los instala juntos)."""
    found = tool_path("pdftotext")
    if found:
        return found
    pdftoppm = tool_path("pdftoppm")
    if pdftoppm:
        folder = os.path.dirname(pdftoppm)
        for name in ("pdftotext", "pdftotext.exe"):
            candidate = os.path.join(folder, name)
            if os.path.isfile(candidate):
                return candidate
    return None


def poppler_pages(content, expected):
    """Texto de cada página con pdftotext, o None si no está instalado o no coincide el número de páginas.

    pypdf parte palabras en los PDF de texto justificado: en 4 bases reales (1258549, 1262520, 1262142 y
    1263973, 14/11/2026) dejó entre 14 y 22 palabras partidas cada una («Decr eto», «N acional»,
    «p ostores»); pdftotext no dejó ninguna.
    """
    tool = pdftotext_path()
    if not tool or expected == 0:
        return None
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "bases.pdf")
        with open(path, "wb") as f:
            f.write(content)
        try:
            result = subprocess.run([tool, "-enc", "UTF-8", "-q", path, "-"], capture_output=True, timeout=120)
        except (OSError, subprocess.SubprocessError):
            return None
    if result.returncode != 0:
        return None
    pages = result.stdout.decode("utf-8", errors="replace").split("\f")
    if pages and not pages[-1].strip():
        pages = pages[:-1]            # pdftotext termina cada página con un salto de página
    return pages if len(pages) == expected else None


def pdf_pages_info(content):
    """(texto de cada página, si cada página trae una imagen grande).

    El texto sale de pdftotext (Poppler) si está instalado y, si no, de pypdf.
    """
    from pypdf import PdfReader
    reader = PdfReader(io.BytesIO(content))
    pages, big = [], []
    for page in reader.pages:
        try:
            pages.append(page.extract_text() or "")
        except Exception:          # una página dañada no debe tumbar toda la base
            pages.append("")
        big.append(_has_big_image(page))
    better = poppler_pages(content, len(pages))
    if better is not None:
        # Por página: si pdftotext no sacó nada donde pypdf sí (página rara), se queda lo de pypdf
        pages = [b if b.strip() or not a.strip() else a for a, b in zip(pages, better)]
    return pages, big


IMAGE_SUFFIXES = (".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp")
MIN_IMAGE_BYTES = 30_000         # menos suele ser un logo o un sello
MAX_WORD_IMAGES = 60


def docx_images(content):
    """Imágenes del Word en el orden en que aparecen en el documento: [(nombre, bytes)]."""
    return [(name, data) for _rid, name, data in docx_embedded(content)]


def docx_embedded(content):
    """Como docx_images, con el identificador de cada imagen en el documento: [(rId, nombre, bytes)]."""
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        xml = archive.read("word/document.xml").decode("utf-8", errors="ignore")
        try:
            rels = archive.read("word/_rels/document.xml.rels").decode("utf-8", errors="ignore")
        except KeyError:
            return []
        targets = {}
        for rel in re.findall(r"<Relationship\b[^>]*>", rels):
            rid = re.search(r'Id="([^"]+)"', rel)
            target = re.search(r'Target="([^"]+)"', rel)
            if rid and target:
                targets[rid.group(1)] = target.group(1)
        images, seen = [], set()
        for rid in re.findall(r'r:embed="([^"]+)"', xml):
            target = targets.get(rid, "")
            path = "word/" + target.lstrip("/") if not target.startswith("word/") else target
            if path in seen or not path.lower().endswith(IMAGE_SUFFIXES):
                continue
            seen.add(path)
            try:
                data = archive.read(path)
            except KeyError:
                continue
            if len(data) >= MIN_IMAGE_BYTES:
                images.append((rid, Path(path).name, data))
        return images[:MAX_WORD_IMAGES]


def ocr_image(name, data):
    """Texto de una imagen suelta (la que trae un Word) con tesseract en español."""
    with tempfile.TemporaryDirectory() as tmp:
        image = Path(tmp) / Path(name).name
        image.write_bytes(data)
        text = _tesseract(image, "3")
        if _spanish_score(text) < 0.14:
            retry = _tesseract(image, "1")
            if _spanish_score(retry) > _spanish_score(text):
                text = retry
        return text


IMAGE_MARK = re.compile(r"\x00IMG:([^\x00]+)\x00")


def docx_text(content, image_texts=None):
    """Texto del Word. Con image_texts ({rId: texto leído con OCR}) devuelve (texto, tramos de imagen).

    04/12/2026: el texto de cada imagen va donde está la imagen. Antes iba al final del documento y el título
    «18. Requisitos de calificación» quedaba seguido de 189 caracteres, porque la entidad pegó los
    requisitos como foto (base 1266294).
    """
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        xml = archive.read("word/document.xml").decode("utf-8", errors="ignore")
    if image_texts:
        def mark(match):
            rid = re.search(r'r:embed="([^"]+)"', match.group(0))
            return f"\x00IMG:{rid.group(1)}\x00" if rid and rid.group(1) in image_texts else ""
        xml = re.sub(r"<w:drawing\b.*?</w:drawing>", mark, xml, flags=re.S)
    xml = re.sub(r"</w:p>", "\n", xml)
    xml = re.sub(r"<w:tab/>", "\t", xml)
    text = html.unescape(re.sub(r"<[^>]+>", "", xml))
    if image_texts is None:
        return text
    out, spans, last, used = [], [], 0, set()
    for match in IMAGE_MARK.finditer(text):
        out.append(text[last:match.start()])
        last = match.end()
        rid = match.group(1)
        if rid in used:                              # la misma imagen repetida: su texto una sola vez
            continue
        used.add(rid)
        position = sum(len(part) for part in out)
        inserted = "\n" + image_texts[rid].strip() + "\n"
        out.append(inserted)
        spans.append((position, position + len(inserted)))
    out.append(text[last:])
    return "".join(out), spans


COMMON_WORDS = {"de", "la", "el", "en", "que", "los", "del", "y", "las", "por", "con", "se", "a", "o",
                "para", "su", "al", "un", "una", "no", "es"}
OCR_ORDINAL = re.compile(r"(?<![0-9])(?<![Nn])º|(?<=[Nn])º(?!\s?\d)")


def _spanish_score(text):
    words = re.findall(r"[a-záéíóúñ]+", text.lower())
    return sum(w in COMMON_WORDS for w in words) / len(words) if words else 0.0


# Dónde suelen quedar en Windows si no se agregaron al PATH (instalador de UB Mannheim y ZIP de Poppler)
WINDOWS_TESSERACT = [r"C:\Program Files\Tesseract-OCR\tesseract.exe", r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
                     os.path.join(os.environ.get("LOCALAPPDATA", ""), "Programs", "Tesseract-OCR", "tesseract.exe")]
WINDOWS_POPPLER = [r"C:\poppler\*\Library\bin\pdftoppm.exe", r"C:\poppler\Library\bin\pdftoppm.exe",
                   r"C:\Program Files\poppler*\Library\bin\pdftoppm.exe", r"C:\Program Files\poppler*\bin\pdftoppm.exe",
                   os.path.join(os.environ.get("USERPROFILE", ""), "poppler*", "Library", "bin", "pdftoppm.exe")]


@functools.lru_cache(maxsize=None)
def tool_path(name):
    """Ruta del programa externo ("tesseract" o "pdftoppm"), o None si no está.

    Orden: la variable TESSERACT_PATH / POPPLER_PATH del .env (el .exe o su carpeta), el PATH y, en
    Windows, las carpetas donde suelen instalarse. Así el OCR funciona en Windows aunque no se haya
    tocado el PATH.
    """
    variable = {"tesseract": "TESSERACT_PATH", "pdftoppm": "POPPLER_PATH", "pdftotext": "POPPLER_PATH"}.get(name)
    configured = os.environ.get(variable, "").strip().strip('"') if variable else ""
    if configured:
        for candidate in (configured, os.path.join(configured, name), os.path.join(configured, name + ".exe")):
            if os.path.isfile(candidate):
                return candidate
    found = shutil.which(name)
    if found:
        return found
    if os.name == "nt":
        patterns = WINDOWS_TESSERACT if name == "tesseract" else WINDOWS_POPPLER if name == "pdftoppm" else []
        for pattern in patterns:
            matches = sorted(glob.glob(pattern), reverse=True)      # la versión más nueva primero
            if matches:
                return matches[0]
    return None


def ocr_available():
    tesseract, pdftoppm = tool_path("tesseract"), tool_path("pdftoppm")
    if not (tesseract and pdftoppm):
        return False
    try:
        langs = subprocess.run([tesseract, "--list-langs"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return False
    return "spa" in (langs.stdout + langs.stderr).split()


ENUMERATION = re.compile(r"[A-Za-z0-9]{1,2}[.)]")


def clean_ocr(text):
    """Quita las líneas sueltas de 1 a 4 caracteres que deja el OCR de sellos, firmas y franjas
    laterales ("1]", "(5)", "fo]"), salvo enumeraciones como "A." o "2)"."""
    kept = []
    for line in text.split("\n"):
        short = line.strip()
        if short and len(short) <= 4 and not ENUMERATION.fullmatch(short):
            continue
        kept.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(kept))


def _tesseract(image, psm):
    result = subprocess.run([tool_path("tesseract") or "tesseract", str(image), "stdout", "-l", "spa", "--psm", psm],
                            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    return clean_ocr(OCR_ORDINAL.sub("o", result.stdout)) if result.returncode == 0 else ""


# ---------------------------------------------------------------------------
# Lectura con Gemini de las páginas escaneadas (20/11/2026)
# ---------------------------------------------------------------------------
GEMINI_PROMPT = """Este PDF tiene páginas escaneadas de las bases de un procedimiento de contratación pública del Perú.
Sus páginas corresponden, en orden, a estas páginas del documento original: {pages}.

Para CADA página escribe primero una línea exacta «=== PÁGINA N ===», donde N es el número original. Luego:
- Si la página contiene, aunque sea en parte, los requisitos de calificación, los requisitos de habilitación,
  el personal clave, la experiencia del postor, el cronograma del procedimiento o el índice: transcribe todo su
  texto de forma literal, con sus títulos, numeración, montos y fechas tal como aparecen. No resumas, no
  corrijas y no completes lo que no se lee.
- En cualquier otra página: escribe solo su título o su primera línea.
Responde solo con el texto, sin comentarios ni formato markdown."""
GEMINI_PAGE_MARK = re.compile(r"^\s*=+\s*P[ÁA]GINA\s+(\d+)\s*=+\s*$", re.M | re.I)


GEMINI_FAILURES_TO_SWITCH = 3      # fallos seguidos de Gemini (sin decir que es la cuota del día) para pasar a tesseract
_ocr_failures = {"seguidos": 0}
_ocr_lock = threading.Lock()


def _gemini_answered():
    with _ocr_lock:
        _ocr_failures["seguidos"] = 0


def _gemini_failed(error):
    """Gemini no leyó unas páginas. Si se acabó la cuota (o falló varias veces seguidas), el resto de la
    ejecución lee las escaneadas con tesseract, sin volver a intentar con Gemini (20/11/2026)."""
    from services import llm
    with _ocr_lock:
        _ocr_failures["seguidos"] += 1
        switch = llm.out_of_quota(error) or _ocr_failures["seguidos"] >= GEMINI_FAILURES_TO_SWITCH
    if switch and llm.mark_exhausted("texto"):
        print(f"  Gemini se quedó sin cuota ({error}): las páginas escaneadas se leen con tesseract desde ahora. "
              "Esas bases quedan para releer con Gemini (--releer-escaneadas) cuando haya cuota.", flush=True)


def gemini_ocr_enabled():
    """True si las páginas escaneadas se leen con Gemini (OCR_MOTOR=gemini, o auto con clave)."""
    engine = config.OCR_ENGINE
    return engine == "gemini" or (engine == "auto" and bool(config.GEMINI_API_KEY))


def _pdf_of_pages(content, page_numbers):
    """PDF nuevo solo con esas páginas (desde 1), en ese orden."""
    from pypdf import PdfReader, PdfWriter
    reader, writer = PdfReader(io.BytesIO(content)), PdfWriter()
    for number in page_numbers:
        writer.add_page(reader.pages[number - 1])
    out = io.BytesIO()
    writer.write(out)
    return out.getvalue()


def split_marked_pages(text, page_numbers):
    """{página: texto} de la respuesta de Gemini, separada por «=== PÁGINA N ===»."""
    marks = list(GEMINI_PAGE_MARK.finditer(text or ""))
    pages = {}
    for i, mark in enumerate(marks):
        number = int(mark.group(1))
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        if number in page_numbers:
            pages[number] = (pages.get(number, "") + "\n" + text[mark.end():end]).strip()
    return pages


def gemini_pages(content, page_numbers, transcribe=None):
    """Texto de las páginas escaneadas leído con Gemini, de a GEMINI_PAGES_PER_CALL por pedido.

    Devuelve ({página: texto}, tokens usados). Lanza llm.ModelError si Gemini no responde.
    """
    if transcribe is None:
        from services import llm
        transcribe = llm.transcribe_pdf
    texts, tokens = {}, 0
    for start in range(0, len(page_numbers), GEMINI_PAGES_PER_CALL):
        group = page_numbers[start:start + GEMINI_PAGES_PER_CALL]
        answer, used = transcribe(_pdf_of_pages(content, group),
                                  GEMINI_PROMPT.format(pages=", ".join(map(str, group))))
        tokens += used
        found = split_marked_pages(answer, set(group))
        texts.update({number: found.get(number, "") for number in group})
    return texts, tokens


def _fill_missing(content, texts):
    """Las páginas que Gemini dejó vacías (respuesta cortada o sin su marca) se leen con tesseract."""
    missing = [n for n, text in texts.items() if not text.strip()]
    if missing and ocr_available():
        texts.update(ocr_pages(content, missing))
    return texts


def ocr_pages(content, page_numbers):
    """Texto de las páginas indicadas (desde 1) con pdftoppm + tesseract en español."""
    texts = {}
    with tempfile.TemporaryDirectory() as tmp:
        pdf = Path(tmp) / "doc.pdf"
        pdf.write_bytes(content)
        for n in page_numbers:
            prefix = Path(tmp) / f"p{n:04d}"
            subprocess.run([tool_path("pdftoppm") or "pdftoppm", "-r", str(OCR_DPI), "-gray", "-f", str(n), "-l", str(n),
                            str(pdf), str(prefix)],
                           capture_output=True, timeout=300)
            images = sorted(Path(tmp).glob(f"{prefix.name}*.pgm"))
            text = _tesseract(images[0], "3") if images else ""
            if images and _spanish_score(text) < 0.14:       # página girada (SP-006): reintenta con --psm 1
                retry = _tesseract(images[0], "1")
                if _spanish_score(retry) > _spanish_score(text):
                    text = retry
            texts[n] = text
    return texts


# ---------------------------------------------------------------------------
# Sección de requisitos
# ---------------------------------------------------------------------------
def is_heading(text, start):
    """Título = la frase empieza la línea y va en mayúsculas o con numeración ("3.6")."""
    line_start = text.rfind("\n", 0, start) + 1
    match = HEADING_PREFIX.match("\n" + text[line_start:start])
    if not match:
        return False
    upper = text[start:start + 25].upper() == text[start:start + 25]
    if match.group("noise") or match.group("stuck"):
        return upper                         # con basura del OCR delante, solo si el título va en mayúsculas
    numbered = bool(match.group("chapter") or match.group("number"))
    return numbered or upper


# En las subastas inversas el requerimiento trae un numeral "15. HABILITACIONES" (o "15, HABILITACIONES"
# con OCR) con la inscripción en OSINERGMIN y su acreditación (base 1262142, página 27, 03/11/2026).
HABILITATION_HEADING = re.compile(r"(?:^|\n)[ \t|]*[0-9]{1,2}[.,]?[ \t]+(HABILITACI[OÓ]N(?:ES)?)[ \t—–\-]*(?=\n|$)")
NEXT_NUMBERED_ITEM = re.compile(r"\n[ \t|]*[0-9]{1,2}[.,]?[ \t]+[A-ZÁÉÍÓÚÑ]{4,}")
MAX_HABILITATION_CHARS = 6000


def _habilitation_candidates(text):
    found = []
    for match in HABILITATION_HEADING.finditer(text):
        start = match.start(1)
        rest = text[start:]
        ends = [m.start() for m in (NEXT_NUMBERED_ITEM.search(rest, 20), NEXT_SECTION_PATTERN.search(rest, 20)) if m]
        length = min(ends + [MAX_HABILITATION_CHARS, len(rest)])
        verdict = "corta" if length / CHARS_PER_TOKEN < SHORT_SECTION_TOKENS else "seccion"
        found.append({"start": start, "end": start + length, "verdict": verdict, "kind": "habilitaciones"})
    return found


MIN_BRIEF_SECTION_CHARS = 200
# Línea de índice sin puntos guía: termina en un número de página («3.6 REQUISITOS DE CALIFICACIÓN 31»)
PAGE_NUMBER_LINE = re.compile(r"[A-ZÁÉÍÓÚÑ]{3,}[ \t]+[0-9]{1,3}[ \t]*(\n|$)")


def candidates(text):
    """Cada aparición de "requisitos de calificación/habilitación" con su veredicto.

    Veredictos: "seccion" (se usa), "mencion" (dentro de un párrafo, no es título),
    "indice" (línea del índice con puntos guía) y "corta" (menos de ~600 caracteres).
    """
    found = []
    for match in REQUIREMENTS_PATTERN.finditer(text):
        rest = text[match.start():]
        end = NEXT_SECTION_PATTERN.search(rest, 200)
        length = min(end.start() if end else len(rest), MAX_SECTION_CHARS)
        body = rest[:length]
        if not is_heading(text, match.start()):
            verdict = "mencion"
        elif INDEX_LEADERS.search(body[:300]):
            verdict = "indice"
        elif len(body) / CHARS_PER_TOKEN < SHORT_SECTION_TOKENS:
            # 05/12/2026: corta pero completa si termina en el título del capítulo siguiente y no parece índice
            # (en las subastas inversas «3.6 REQUISITOS DE CALIFICACIÓN» puede medir ~300 caracteres y seguir
            # «CAPÍTULO IV EVALUACIÓN»: base 1266167). Se usa solo si no hay una sección de largo normal.
            complete = (end is not None and len(body) >= MIN_BRIEF_SECTION_CHARS
                        and not PAGE_NUMBER_LINE.search(body))
            verdict = "breve" if complete else "corta"
        else:
            verdict = "seccion"
        found.append({"start": match.start(), "end": match.start() + length, "verdict": verdict, "kind": "requisitos"})
    return found + _habilitation_candidates(text)


def best_section(text):
    """(inicio, fin) de la sección útil: título de sección, no línea del índice, la más larga.

    "Requisitos de calificación/habilitación" tiene prioridad; "HABILITACIONES" solo se usa si no hay otra.
    """
    found = candidates(text)
    for kind in ("requisitos", "habilitaciones"):
        useful = [(c["start"], c["end"]) for c in found if c["verdict"] == "seccion" and c["kind"] == kind]
        if useful:
            return max(useful, key=lambda c: c[1] - c[0])
    brief = [(c["start"], c["end"]) for c in found if c["verdict"] == "breve"]
    if brief:                       # una sección breve pero completa, solo si no hay otra
        return max(brief, key=lambda c: c[1] - c[0])
    return None


@dataclass
class DocumentText:
    """Texto de un documento de las bases, con el carácter donde empieza cada página."""
    name: str
    text: str
    starts: list                 # posición de inicio de cada página; vacío en Word
    pages: int = 0
    image_pages: list = field(default_factory=list)   # páginas sin texto (escaneadas)
    ocr_pages: set = field(default_factory=set)       # páginas leídas con OCR
    unread_scan: bool = False    # escaneado que no se pudo leer (sin OCR o demasiado largo)
    image_text_from: int | None = None   # en Word: desde dónde el texto sale de las imágenes (OCR)
    image_spans: list = field(default_factory=list)   # en Word: [(inicio, fin)] del texto leído de cada imagen
    ocr_engine: str | None = None        # "gemini" o "tesseract": con qué se leyeron las páginas escaneadas
    gemini_failed: bool = False          # Gemini no respondió y se usó tesseract (20/11/2026)

    def page_of(self, position):
        page = None
        for i, start in enumerate(self.starts):
            if start <= position:
                page = i + 1
        return page


def legacy_word_text(data):
    """Texto de un Word 97-2003 (.doc), o None si esta computadora no tiene con qué convertirlo.

    Lo publican algunas entidades (base 1265987, 20/11/2026). Se prueba, en orden: textutil (viene con
    macOS), antiword y LibreOffice (soffice). En Windows sin LibreOffice queda None: la base sigue
    «no legible» y se reintenta en otra computadora.
    """
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "bases.doc"
        source.write_bytes(data)
        target = Path(tmp) / "bases.txt"
        commands = []
        if shutil.which("textutil"):
            commands.append([shutil.which("textutil"), "-convert", "txt", "-encoding", "UTF-8",
                             "-output", str(target), str(source)])
        if shutil.which("antiword"):
            commands.append([shutil.which("antiword"), "-m", "UTF-8.txt", str(source)])
        soffice = shutil.which("soffice") or shutil.which("libreoffice")
        if soffice:
            # Perfil propio: dos soffice a la vez con el mismo perfil fallan (la lectura usa varios hilos)
            commands.append([soffice, f"-env:UserInstallation={Path(tmp, 'perfil').as_uri()}", "--headless",
                             "--convert-to", "txt:Text (encoded):UTF8", "--outdir", tmp, str(source)])
        for command in commands:
            try:
                done = subprocess.run(command, capture_output=True, timeout=120)
            except (OSError, subprocess.TimeoutExpired):
                continue
            if done.returncode != 0:
                continue
            raw = target.read_bytes() if target.exists() else done.stdout   # antiword escribe en la salida
            text = raw.decode("utf-8", errors="replace").replace("\r\n", "\n").replace("\r", "\n")
            if text.strip():
                return fix_mac_roman(text)
    return None


# 04/12/2026: algunos .doc salen con las tildes cambiadas («RevisiÛn de los requisitos de calificaciÛn»,
# «tÈcnica», «CapÌtulo», «ac·pites», comillas «ìî»: base 1264288). Son bytes de Windows-1252 leídos como
# Mac Roman. Se revierte el cambio solo si el texto lo muestra claramente.
_MAC_TO_WINDOWS = {}
for _byte in range(0x80, 0x100):
    try:
        _mac, _win = bytes([_byte]).decode("mac_roman"), bytes([_byte]).decode("cp1252")
    except UnicodeDecodeError:
        continue
    if _mac != _win:
        _MAC_TO_WINDOWS[ord(_mac)] = _win
# Letra + vocal o eñe cambiada + letra: «calificaciÛn», «tÈcnica», «CapÌtulo», «ac·pites», «compaÒÌa» y en
# mayúsculas «CALIFICACI”N» (Ó), «P⁄BLICA» (Ú), «CAPÕTULO» (Í), «T…CNICA» (É), «¡REA» (Á), «ESPA—A» (Ñ).
_WRONG_LETTER = "ÛÈÌ·˙ÒÁ”Õ…¡⁄—"
MAC_ROMAN_SIGN = re.compile(rf"[A-Za-z][{_WRONG_LETTER}][A-Za-z]")
# Palabra con alguna de esas letras cambiadas, más las comillas «ì…î» pegadas a ella
MAC_ROMAN_WORD = re.compile(rf"ì?[A-Za-z{_WRONG_LETTER}]*[A-Za-z][{_WRONG_LETTER}][A-Za-z{_WRONG_LETTER}]*î?"
                            rf"|ì(?=[A-Za-z])|(?<=[A-Za-z.,;:])î")


def fix_mac_roman(text):
    """Corrige las palabras de un .doc leídas con la tabla de caracteres equivocada.

    05/12/2026: solo se tocan las palabras dañadas. Un mismo .doc puede traer partes bien y partes mal (base
    1264288), y convertir todo el texto dañaba las tildes correctas.
    """
    if len(MAC_ROMAN_SIGN.findall(text)) < 3:
        return text
    return MAC_ROMAN_WORD.sub(lambda match: match.group(0).translate(_MAC_TO_WINDOWS), text)


def document_text(name, data, use_ocr, word_images=False, engine=None):
    """DocumentText de un PDF o Word, o None si no se puede abrir.

    word_images: en un Word, además lee con OCR sus imágenes (algunas entidades pegan el Capítulo III
    como fotos: base 1255879, 03/11/2026). El texto de cada imagen va donde está la imagen (04/12/2026).
    """
    if name.lower().endswith(".doc"):
        text = legacy_word_text(data)
        return DocumentText(name=name, text=text, starts=[]) if text else None
    if name.lower().endswith(".docx"):
        try:
            text = docx_text(data)
            doc = DocumentText(name=name, text=text, starts=[])
            if word_images and use_ocr:
                images = docx_embedded(data)
                if images:
                    texts = {rid: ocr_image(n, b) for rid, n, b in images}
                    doc.text, doc.image_spans = docx_text(data, texts)
                    doc.image_text_from = doc.image_spans[0][0] if doc.image_spans else None
                    doc.image_pages = list(range(1, len(images) + 1))
                    # Para el diagnóstico: cuántas imágenes dieron texto (antes decía «OCR en 0» siempre)
                    doc.ocr_pages = {i + 1 for i, (rid, _n, _b) in enumerate(images) if texts[rid].strip()}
            return doc
        except (zipfile.BadZipFile, KeyError):
            return None
    try:
        pages, big_image = pdf_pages_info(data)
    except Exception:
        return None
    if not pages:
        return None
    # Escaneada = casi sin texto, o una imagen grande con solo el encabezado en texto (base 1258549:
    # el Capítulo III son fotos con 212 caracteres de encabezado, apenas sobre el límite de 200)
    image_pages = [i + 1 for i, p in enumerate(pages)
                   if len(p.strip()) < SCANNED_CHARS_PER_PAGE
                   or (big_image[i] and len(p.strip()) < IMAGE_PAGE_MAX_CHARS)]
    scanned = sum(len(p.strip()) for p in pages) / len(pages) < SCANNED_CHARS_PER_PAGE
    ocr_done = set()
    forced, (read_pages, engine), gemini_failed = engine, (None, None), False
    if (image_pages and use_ocr and forced != "tesseract" and gemini_ocr_enabled()
            and len(image_pages) <= GEMINI_MAX_PAGES):
        # 20/11/2026: primero Gemini; si no responde (cuota, red), tesseract como antes. Si ya se sabe que se
        # acabó la cuota, ni se intenta: la base queda para releer con Gemini (gemini_failed).
        from services import llm
        if llm.exhausted("texto"):
            gemini_failed = True
        else:
            try:
                read_pages, _tokens = gemini_pages(data, image_pages)
                _gemini_answered()
                read_pages = _fill_missing(data, read_pages)
                engine = "gemini"
            except llm.ModelError as error:
                gemini_failed = True
                _gemini_failed(error)
                logging.getLogger(__name__).info("Gemini no leyó las páginas escaneadas (%s); se usa tesseract", error)
    tesseract_ok = not gemini_ocr_enabled() or ocr_available()     # tras Gemini, solo si tesseract está instalado
    if read_pages is None and image_pages and use_ocr and tesseract_ok and len(image_pages) <= OCR_MAX_PAGES:
        # Escaneado completo, o PDF con texto que trae escaneadas justo las páginas del
        # requerimiento (pasó en 4 de las bases del SP-005): solo esas páginas pasan por OCR
        read_pages = ocr_pages(data, image_pages)
        engine = "tesseract"
    if read_pages is not None:
        for number, page_text in read_pages.items():
            pages[number - 1] = page_text
        ocr_done = set(image_pages)
        scanned = False
    starts, pos = [], 0
    for page in pages:
        starts.append(pos)
        pos += len(page) + 1
    return DocumentText(name=name, text="\n".join(pages), starts=starts, pages=len(pages),
                        image_pages=image_pages, ocr_pages=ocr_done, unread_scan=scanned,
                        ocr_engine=engine if ocr_done else None, gemini_failed=gemini_failed)


def _section_of(doc):
    found = best_section(doc.text)
    if found and doc.starts and doc.ocr_pages:
        # Si la sección existe en páginas con texto, se prefiere a la que salió del OCR (más limpia):
        # en 1250704 y 1257132 el requerimiento repite la sección como foto, con firmas y sellos.
        text_only = [c for c in candidates(doc.text) if c["verdict"] == "seccion"
                     and doc.page_of(c["start"]) not in doc.ocr_pages]
        if text_only:
            best_kind = min(("requisitos", "habilitaciones").index(c["kind"]) for c in text_only)
            pick = max((c for c in text_only if ("requisitos", "habilitaciones").index(c["kind"]) == best_kind),
                       key=lambda c: c["end"] - c["start"])
            found = (pick["start"], pick["end"])
    if not found:
        return None
    begin, end = found
    if not doc.starts:
        from_images = any(start < end and begin < stop for start, stop in doc.image_spans)
        return Section(text=doc.text[begin:end], document=doc.name, source="ocr" if from_images else "texto",
                       ocr_engine="tesseract" if from_images else None)
    starts = doc.starts
    marks = [(max(0, s - begin), i + 1) for i, s in enumerate(starts)
             if s < end and (i + 1 == len(starts) or starts[i + 1] > begin)]
    source = "ocr" if any(number in doc.ocr_pages for _, number in marks) else "texto"
    return Section(text=doc.text[begin:end], document=doc.name, source=source, page_marks=marks,
                   ocr_engine=doc.ocr_engine if source == "ocr" else None)


# ---------------------------------------------------------------------------
# Otras partes de las bases que se analizan con la sección (20/11/2026)
# ---------------------------------------------------------------------------
# La sección de requisitos no dice todo lo que decide si una empresa puede postular: la cuantía (o que la
# entidad la reserva) está en el Capítulo I, las reglas del consorcio en la sección general, y el personal
# clave y el equipamiento a veces solo en los términos de referencia. Se toman los párrafos que los
# mencionan, en orden de importancia, hasta CONTEXT_CHARS.
CONTEXT_TERMS = (
    r"cuant[ií]a\s+de\s+la\s+contrataci[oó]n|valor\s+(?:estimado|referencial)|monto\s+(?:estimado|referencial)",
    r"consorci",
    r"personal\s+clave|plantel\s+(?:profesional|t[eé]cnico)",
    r"equipamiento\s+(?:estrat[eé]gico|m[ií]nimo)",
    r"prestaci[oó]n(?:es)?\s+accesorias?",
    r"plazo\s+de\s+(?:ejecuci[oó]n|entrega|prestaci[oó]n)",
)
CONTEXT_CHARS = 8000
CONTEXT_BEFORE, CONTEXT_AFTER = 250, 900
CONTEXT_PER_TERM = 3          # párrafos por tema: «consorcio» aparece decenas de veces


def context_text(doc, skip=None):
    """Párrafos de `doc` (DocumentText) sobre los temas de CONTEXT_TERMS, con su página: «[página 5] …».

    skip: (inicio, fin) de la sección de requisitos, que ya se envía entera.
    """
    text, taken, parts, used = doc.text, [], [], 0
    for term in CONTEXT_TERMS:
        found = 0
        for match in re.finditer(term, text, flags=re.IGNORECASE):
            if found >= CONTEXT_PER_TERM or used >= CONTEXT_CHARS:
                break
            start, end = max(0, match.start() - CONTEXT_BEFORE), min(len(text), match.end() + CONTEXT_AFTER)
            if skip and skip[0] <= match.start() < skip[1]:
                continue
            if any(a <= match.start() < b for a, b in taken):
                continue
            taken.append((start, end))
            piece = re.sub(r"[ \t]+", " ", text[start:end]).strip()
            piece = piece[:CONTEXT_CHARS - used]
            page = doc.page_of(match.start()) if doc.starts else None
            parts.append((f"[página {page}] " if page else "") + piece)
            used += len(piece)
            found += 1
    return "\n---\n".join(parts)


def _context_for(doc, section):
    start = doc.text.find(section.text[:300]) if section else -1
    skip = (start, start + len(section.text)) if start >= 0 else None
    try:
        return context_text(doc, skip)
    except Exception:            # el análisis es un extra: nunca impide guardar la sección
        return ""


def read_bases(content, use_ocr=None):
    """Lee lo descargado y devuelve ReadResult con la sección de requisitos, si la hay."""
    use_ocr = (ocr_available() or gemini_ocr_enabled()) if use_ocr is None else use_ocr
    documents = documents_in(content)
    if not documents:
        kind = bases_download.detect_kind(content[:8192])
        return ReadResult("no_legible", detail=f"no se pudo abrir el archivo ({kind or 'formato desconocido'})")
    readable = False
    unread_scans = []
    found_schedule = None        # HU-018: el cronograma se busca en cada documento que se abre
    gemini_docs, flags = [], {"used_gemini": False, "gemini_failed": False}
    for name, data in documents:
        doc = document_text(name, data, use_ocr)
        if doc is None:
            continue
        flags["used_gemini"] |= doc.ocr_engine == "gemini"
        flags["gemini_failed"] |= doc.gemini_failed
        if doc.unread_scan:
            unread_scans.append(len(doc.image_pages))
            continue
        readable = readable or len(doc.text.strip()) >= SCANNED_CHARS_PER_PAGE
        found_schedule = schedule.better(found_schedule, schedule.schedule_of_document(doc))
        section = _section_of(doc)
        if section:
            return ReadResult("extraido", section, schedule=found_schedule, context=_context_for(doc, section),
                              **flags)
        if doc.ocr_engine == "gemini":
            gemini_docs.append((name, data))
    if use_ocr and ocr_available():
        # 20/11/2026: si con lo que leyó Gemini no aparece la sección, otra oportunidad con tesseract. Así una
        # relectura con Gemini nunca encuentra menos que la lectura anterior con tesseract.
        for name, data in gemini_docs:
            doc = document_text(name, data, use_ocr, engine="tesseract")
            section = _section_of(doc) if doc and not doc.unread_scan else None
            if section:
                return ReadResult("extraido", section, schedule=found_schedule, context=_context_for(doc, section),
                                  **flags)
    if use_ocr:
        # Segunda pasada, solo si ningún documento trae la sección: OCR de las imágenes de los Word
        # (en 1248982 el Word trae fotos de otra cosa y el PDF sí tenía la sección)
        for name, data in documents:
            if name.lower().endswith(".docx"):
                with_images = document_text(name, data, use_ocr, word_images=True)
                section = _section_of(with_images) if with_images else None
                if section:
                    return ReadResult("extraido", section, schedule=found_schedule,
                                      context=_context_for(with_images, section), **flags)
    if readable:
        return ReadResult("seccion_no_encontrada", detail=f"se leyeron {len(documents)} documento(s) sin la sección",
                          schedule=found_schedule, **flags)
    if unread_scans and use_ocr:
        limit = GEMINI_MAX_PAGES if gemini_ocr_enabled() else OCR_MAX_PAGES
        detail = (f"PDF escaneado de {max(unread_scans)} páginas: supera el límite de OCR ({limit}) "
                  "o no se pudo leer")
    elif unread_scans:
        detail = "PDF escaneado y no hay OCR instalado (tesseract con español y pdftoppm)"
    else:
        detail = "sin texto legible"
    return ReadResult("no_legible", detail=detail, schedule=found_schedule, **flags)


def context_of(content):
    """Las otras partes de las bases (context_text) de lo descargado, sin OCR: para analizar los requisitos de
    bases leídas antes del 20/11/2026, cuya sección ya está guardada. "" si no hay texto."""
    best = ""
    for name, data in documents_in(content):
        doc = document_text(name, data, False)
        if doc is None or doc.unread_scan or not doc.text.strip():
            continue
        section = _section_of(doc)
        context = _context_for(doc, section)
        if section:
            return context
        best = best or context
    return best


def read_schedule(content):
    """Solo el cronograma (HU-018), sin OCR: lo usa la ingesta cuando cambia la etapa de una convocatoria
    cuyas bases ya se leyeron, o cuando el cronograma aún no se leyó. Devuelve un schedule.ScheduleResult."""
    found = None
    for name, data in documents_in(content):
        doc = document_text(name, data, use_ocr=False)
        if doc is not None and not doc.unread_scan:
            found = schedule.better(found, schedule.schedule_of_document(doc))
    return found or schedule.ScheduleResult(schedule.NO_LEGIBLE, detail="las bases no tienen texto legible sin OCR")


# ---------------------------------------------------------------------------
# Diagnóstico de las bases sin sección (no guarda nada)
# ---------------------------------------------------------------------------
QUALIFY_LINE = re.compile(r"califica|habilitaci", re.I)
VERDICT_TEXT = {
    "seccion": "título reconocido (se usaría)",
    "mencion": "mención dentro de un párrafo: no empieza la línea, o no va en mayúsculas ni numerada",
    "indice": "línea del índice (puntos guía hacia un número de página)",
    "corta": "título reconocido, pero la sección mide menos de ~600 caracteres",
    "breve": "título reconocido; sección breve pero completa (termina en el capítulo siguiente): se usaría si no hay otra",
    "otra": "dice «califica/habilitación» sin la frase «requisitos de …» (otro título u OCR deformado)",
}


ORDER = {"corta": 0, "breve": 0, "otra": 1, "indice": 2, "seccion": 3, "mencion": 4}
NUMBERING = re.compile(r"^([0-9]+([.,][0-9]+)*[.,]?|[a-zA-Z][.)]|[ivxIVX]+\.)\s")


def looks_like_title(line):
    """Línea corta, sin punto final, en mayúsculas o numerada: puede ser un título con otra redacción."""
    letters = [c for c in line if c.isalpha()]
    upper = sum(c.isupper() for c in letters) / len(letters) if letters else 0
    return len(line) <= 90 and not line.endswith((".", ",", ";")) and (upper >= 0.6 or bool(NUMBERING.match(line)))


def explain(content, use_ocr=None, max_lines=12):
    """Por qué no se encontró la sección: documentos leídos y cada línea que menciona la calificación.

    Devuelve [{"document", "pages", "image_pages", "ocr_pages", "unread_scan", "lines": [(página, línea, veredicto)]}].
    """
    use_ocr = (ocr_available() or gemini_ocr_enabled()) if use_ocr is None else use_ocr
    report = []
    for name, data in documents_in(content):
        doc = document_text(name, data, use_ocr, word_images=True)
        if doc is None:
            report.append({"document": name, "error": "no se pudo abrir"})
            continue
        verdict_at = {c["start"]: c for c in candidates(doc.text)}
        lines, seen = [], set()
        for match in QUALIFY_LINE.finditer(doc.text):
            line_start = doc.text.rfind("\n", 0, match.start()) + 1
            if line_start in seen:
                continue
            seen.add(line_start)
            line_end = doc.text.find("\n", match.start())
            line_end = len(doc.text) if line_end == -1 else line_end
            line = re.sub(r"\s+", " ", doc.text[line_start:line_end]).strip()[:140]
            hit = next((c for start, c in verdict_at.items() if line_start <= start < line_end), None)
            verdict = hit["verdict"] if hit else "otra"
            if verdict == "otra" and not looks_like_title(line):
                continue                     # un párrafo cualquiera que dice "calificación": no ayuda
            if hit and verdict in ("corta", "breve"):
                after = re.sub(r"\s+", " ", doc.text[hit["end"]:hit["end"] + 60]).strip()
                verdict_text = (f"{VERDICT_TEXT[verdict]} ({hit['end'] - hit['start']} caracteres)"
                                + (f"; la corta: «{after}»" if after else "; el documento termina ahí"))
            else:
                verdict_text = VERDICT_TEXT[verdict]
            lines.append((ORDER[verdict], doc.page_of(match.start()), line, verdict_text))
        # Primero las que más ayudan a corregir el lector: títulos cortos o con otra redacción
        lines = [l[1:] for l in sorted(lines, key=lambda l: l[0])]
        report.append({"document": name, "pages": doc.pages, "image_pages": len(doc.image_pages),
                       "ocr_pages": len(doc.ocr_pages), "unread_scan": doc.unread_scan,
                       "total_lines": len(seen), "lines": lines[:max_lines]})
    return report