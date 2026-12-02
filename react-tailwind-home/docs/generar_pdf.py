"""Genera un PDF básico con la Home en RWD: Desktop, Tablet y Mobile.

Uso:  python3 docs/generar_pdf.py
Requiere: pip install reportlab
"""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE = Path(__file__).resolve().parent
CAPTURAS = BASE / "captures"
SALIDA = BASE / "Entrega_Home_React_Tailwind.pdf"

AMARILLO = colors.HexColor("#ffe600")
VERDE = colors.HexColor("#b8ff5c")
NEGRO = colors.black

styles = getSampleStyleSheet()

titulo = ParagraphStyle(
    "Titulo", parent=styles["Title"], fontName="Helvetica-Bold",
    fontSize=34, leading=38, textColor=NEGRO, alignment=TA_LEFT,
)
subtitulo = ParagraphStyle(
    "Subtitulo", parent=styles["Normal"], fontName="Helvetica",
    fontSize=12, leading=17, alignment=TA_LEFT,
)
etiqueta = ParagraphStyle(
    "Etiqueta", parent=styles["Normal"], fontName="Helvetica-Bold",
    fontSize=12, leading=15,
)
datos = ParagraphStyle(
    "Datos", parent=styles["Normal"], fontName="Helvetica",
    fontSize=10, leading=14,
)


def bloque(texto, estilo, color, alto=14 * mm):
    """Bloque plano con borde negro: estética brutalista mínima."""
    tabla = Table([[Paragraph(texto, estilo)]], colWidths=[170 * mm], rowHeights=[alto])
    tabla.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), color),
        ("BOX", (0, 0), (-1, -1), 1.5, NEGRO),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    return tabla


def captura(nombre, ancho_max=170 * mm, alto_max=225 * mm):
    """Imagen centrada y ajustada al área útil de la página."""
    img = Image(str(CAPTURAS / nombre))
    factor = min(ancho_max / img.imageWidth, alto_max / img.imageHeight, 1)
    img.drawWidth = img.imageWidth * factor
    img.drawHeight = img.imageHeight * factor
    img.hAlign = "CENTER"
    return img


def pie(canvas, doc):
    """Solo número de página, sin más información."""
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.drawRightString(190 * mm, 10 * mm, str(canvas.getPageNumber()))
    canvas.restoreState()


story = []

# ============================ PORTADA ============================
story.append(Spacer(1, 30 * mm))
story.append(bloque("DESARROLLO DE INTERFACES · 2º DAM", etiqueta, AMARILLO))
story.append(Spacer(1, 14 * mm))
story.append(Paragraph("HOME RWD", titulo))
story.append(Spacer(1, 4 * mm))
story.append(Paragraph("React + Tailwind CSS · Desktop · Tablet · Mobile", subtitulo))
story.append(Spacer(1, 20 * mm))
story.append(bloque("MATEO FERNÁNDEZ BLASCO", datos, VERDE, 12 * mm))
story.append(PageBreak())

# ============================ CAPTURAS ============================
for titulo_seccion, nombre in [
    ("DESKTOP · 1440 × 900 px", "desktop.png"),
    ("TABLET · 820 × 1180 px", "tablet.png"),
    ("MÓVIL · 390 × 844 px", "mobile.png"),
]:
    story.append(bloque(titulo_seccion, etiqueta, AMARILLO))
    story.append(Spacer(1, 6 * mm))
    story.append(captura(nombre))
    story.append(PageBreak())

doc = SimpleDocTemplate(
    str(SALIDA),
    pagesize=A4,
    leftMargin=20 * mm,
    rightMargin=20 * mm,
    topMargin=18 * mm,
    bottomMargin=20 * mm,
    title="Home RWD · Desktop · Tablet · Mobile",
    author="Mateo Fernández Blasco",
)
doc.build(story, onFirstPage=pie, onLaterPages=pie)
print(f"PDF generado: {SALIDA}")
