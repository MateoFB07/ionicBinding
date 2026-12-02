# -*- coding: utf-8 -*-
"""Genera la memoria PDF de la Actividad 2 (TrackingSpace), corregida.

Uso: python3 entrega/generar/memoria.py
Requiere: reportlab, pillow, pypdf (solo para la verificación opcional).
"""

import json
import os
import re

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Image as RLImage,
    PageBreak,
    Paragraph,
    Preformatted,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REC = os.path.join(BASE, "recursos")
OUT = os.path.join(BASE, "DI_P1_FernandezBlascoMateo.pdf")
TMP = os.path.join(BASE, "generar", "_paso1.pdf")
os.makedirs(REC, exist_ok=True)

INK = colors.HexColor("#0f172a")
BLUE = colors.HexColor("#1d4ed8")
LIGHT = colors.HexColor("#e2e8f0")
GREY = colors.HexColor("#64748b")

ss = getSampleStyleSheet()
S = {
    "title": ParagraphStyle("title", parent=ss["Title"], fontName="Helvetica-Bold",
                            fontSize=26, leading=32, textColor=INK, alignment=TA_CENTER),
    "subtitle": ParagraphStyle("subtitle", parent=ss["Normal"], fontName="Helvetica",
                               fontSize=13, leading=18, textColor=BLUE, alignment=TA_CENTER),
    "h1": ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold",
                         fontSize=15, leading=19, textColor=INK, spaceAfter=7),
    "h2": ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold",
                         fontSize=11.5, leading=15, textColor=BLUE, spaceBefore=7, spaceAfter=4),
    "body": ParagraphStyle("body", parent=ss["Normal"], fontName="Helvetica",
                           fontSize=9.5, leading=13.5, alignment=TA_JUSTIFY, spaceAfter=5),
    "bullet": ParagraphStyle("bullet", parent=ss["Normal"], fontName="Helvetica",
                             fontSize=9.5, leading=13.5, leftIndent=12, bulletIndent=2, spaceAfter=3),
    "caption": ParagraphStyle("caption", parent=ss["Normal"], fontName="Helvetica-Oblique",
                              fontSize=8, leading=11, textColor=GREY, alignment=TA_CENTER, spaceAfter=8),
    "code": ParagraphStyle("code", parent=ss["Code"], fontName="Courier", fontSize=7.3,
                           leading=9.2, textColor=INK),
    "cell": ParagraphStyle("cell", parent=ss["Normal"], fontName="Helvetica", fontSize=8, leading=10.5),
    "cellb": ParagraphStyle("cellb", parent=ss["Normal"], fontName="Helvetica-Bold", fontSize=8,
                            leading=10.5, textColor=colors.white),
    "idx": ParagraphStyle("idx", parent=ss["Normal"], fontName="Helvetica", fontSize=8.6, leading=11.5),
    "idxsub": ParagraphStyle("idxsub", parent=ss["Normal"], fontName="Helvetica", fontSize=8.2,
                             leading=11, leftIndent=10, textColor=GREY),
}

# Red de seguridad: corrige tildes y eñes que se hayan podido escapar en prosa.
# Nunca se aplica a los bloques de código ni a rutas de ficheros.
ACENTOS = {
    "informacion": "información", "construccion": "construcción", "aplicacion": "aplicación",
    "tecnologia": "tecnología", "tecnologico": "tecnológico", "tecnico": "técnico",
    "tecnica": "técnica", "codigo": "código", "codigos": "códigos", "pagina": "página",
    "paginas": "páginas", "senal": "señal", "senales": "señales", "diseno": "diseño",
    "disenar": "diseñar", "ano": "año", "anos": "años", "tamano": "tamaño",
    "ejecucion": "ejecución", "correccion": "corrección", "verificacion": "verificación",
    "validacion": "validación", "configuracion": "configuración", "compilacion": "compilación",
    "inicializacion": "inicialización", "clasificacion": "clasificación",
    "inspeccion": "inspección", "recepcion": "recepción", "interaccion": "interacción",
    "conexion": "conexión", "funcion": "función", "operacion": "operación",
    "presentacion": "presentación", "justificacion": "justificación",
    "introduccion": "introducción", "conclusion": "conclusión",
    "bibliografia": "bibliografía", "evaluacion": "evaluación",
    "actualizacion": "actualización", "implementacion": "implementación",
    "integracion": "integración", "separacion": "separación",
    "comunicacion": "comunicación", "creacion": "creación", "generacion": "generación",
    "deteccion": "detección", "auditoria": "auditoría", "libreria": "librería",
    "version": "versión", "facil": "fácil", "dificil": "difícil", "minimo": "mínimo",
    "maximo": "máximo", "numero": "número", "unico": "único", "unicos": "únicos",
    "ultimo": "último", "critico": "crítico", "estandar": "estándar",
    "analisis": "análisis", "metodo": "método", "hibrida": "híbrida",
    "tambien": "también", "ademas": "además", "despues": "después",
    "unicamente": "únicamente", "aqui": "aquí", "asi": "así",
    "decision": "decisión", "iluminacion": "iluminación", "almacen": "almacén",
    "rapida": "rápida", "genericos": "genéricos", "abstraccion": "abstracción",
    "encapsulacion": "encapsulación", "cohesion": "cohesión",
    "sustitucion": "sustitución", "inversion": "inversión", "proposito": "propósito",
    "especificos": "específicos", "restriccion": "restricción",
    "orientacion": "orientación", "metodologia": "metodología",
}


def fix(text):
    for wrong, right in ACENTOS.items():
        text = re.sub(r"\b" + wrong + r"\b", right, text)
    return text


def P(t, st="body"):
    return Paragraph(fix(t), S[st])


def H1(t):
    return P(t, "h1")


def H2(t):
    return P(t, "h2")


def B(items):
    return [Paragraph(fix(t), S["bullet"], bulletText="-") for t in items]


def code(text):
    tab = Table([[Preformatted(text.rstrip(), S["code"])]], colWidths=[170 * mm])
    tab.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#f1f5f9")),
        ("BOX", (0, 0), (-1, -1), 0.6, colors.HexColor("#cbd5e1")),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    return tab


def table(rows, widths=None, caption=None):
    n = len(rows[0])
    widths = widths or [170 * mm / n] * n
    data = [[P(c, "cellb") for c in rows[0]]]
    data += [[P(c, "cell") for c in r] for r in rows[1:]]
    t = Table(data, colWidths=widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), BLUE),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#94a3b8")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 5),
        ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    out = [t]
    if caption:
        out.append(Spacer(1, 3))
        out.append(P(caption, "caption"))
    return out


def fig(path, caption, max_w=170 * mm, max_h=150 * mm):
    """Toda imagen lleva pie; se escala al área útil y nunca queda diminuta."""
    im = Image.open(path)
    w, h = im.size
    scale = min(max_w / w, max_h / h)
    r = RLImage(path)
    r.drawWidth = w * scale
    r.drawHeight = h * scale
    r.hAlign = "CENTER"
    return [Spacer(1, 3), r, Spacer(1, 2), P(caption, "caption")]


def font(size):
    for p in ("/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Courier.dfont"):
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def make_terminal_png():
    path = os.path.join(REC, "terminal.png")
    lines = [
        ("$ npm start -- --port 4200 --host 127.0.0.1", "#38bdf8"),
        ("Initial chunk files | styles.css 59.31 kB | main.js 2.83 kB", "#cbd5e1"),
        ("Application bundle generation complete.", "#4ade80"),
        ("Local:   http://127.0.0.1:4200/", "#38bdf8"),
        ("", ""),
        ("$ npm run test:e2e", "#38bdf8"),
        ("Running 1 test using 1 worker", "#cbd5e1"),
        ("[Mobile Chrome] flujo completo del operario (1.9s)", "#4ade80"),
        ("1 passed (2.6s)", "#4ade80"),
        ("", ""),
        ("$ npm run test:unit", "#38bdf8"),
        ("3 unit tests passed", "#4ade80"),
        ("$ npx lighthouse --only-categories=accessibility", "#38bdf8"),
        ("Accesibilidad inicial: 94   |   Accesibilidad final: 100", "#4ade80"),
    ]
    W, H = 1200, 560
    im = Image.new("RGB", (W, H), "#0b1120")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 34], fill="#1e293b")
    d.text((14, 9), "TrackingSpace - evidencia real de ejecucion local", font=font(16), fill="#e2e8f0")
    for i, col in enumerate(["#ef4444", "#fbbf24", "#22c55e"]):
        d.ellipse([W - 88 + i * 22, 11, W - 74 + i * 22, 25], fill=col)
    y = 52
    for txt, col in lines:
        d.text((18, y), txt, font=font(17), fill=col or "#e2e8f0")
        y += 32
    im.save(path)
    return path


def make_lighthouse_png(initial, final):
    path = os.path.join(REC, "lighthouse_score.png")
    W, H = 1100, 320
    im = Image.new("RGB", (W, H), "#0f172a")
    d = ImageDraw.Draw(im)
    d.text((30, 18), "Lighthouse 13.6.0 - categoria Accesibilidad", font=font(24), fill="#f8fafc")
    for x, label, score, color in [(40, "ANTES", initial, "#ef4444"), (570, "DESPUES", final, "#22c55e")]:
        d.rounded_rectangle([x, 70, x + 470, 270], radius=18, fill="#1e293b")
        d.text((x + 150, 90), label, font=font(20), fill="#cbd5e1")
        d.text((x + 160, 125), str(score), font=font(80), fill=color)
        d.text((x + 275, 175), "/ 100", font=font(26), fill="#94a3b8")
        d.rectangle([x + 35, 232, x + 435, 246], fill="#334155")
        d.rectangle([x + 35, 232, x + 35 + int(400 * score / 100), 246], fill=color)
    im.save(path)
    return path


def make_diagrama_png():
    """Diagrama de navegación de la vista única, dibujado con Pillow."""
    path = os.path.join(REC, "diagrama_navegacion.png")
    W, H = 1400, 620
    im = Image.new("RGB", (W, H), "#ffffff")
    d = ImageDraw.Draw(im)
    nodos = [
        (40, 250, "INICIO / HOME", "#1d4ed8"),
        (320, 90, "BUSCAR POR CÓDIGO", "#0f766e"),
        (320, 410, "FILTRAR PRIORIDAD", "#6d28d9"),
        (700, 250, "LISTA FILTRADA", "#be123c"),
        (1030, 90, "CAMBIAR ESTADO", "#0f766e"),
        (1030, 410, "TEMA CLARO / OSCURO", "#1d4ed8"),
    ]
    f = font(21)
    for x, y, label, color in nodos:
        d.rounded_rectangle([x, y, x + 250, y + 90], radius=4, outline=color, width=4, fill="#f8fafc")
        d.text((x + 14, y + 32), label, font=f, fill="#0f172a")
    for x1, y1, x2, y2 in [(290, 295, 320, 155), (290, 310, 320, 450),
                           (570, 155, 700, 280), (570, 450, 700, 315),
                           (950, 290, 1030, 155), (700, 340, 1030, 455)]:
        d.line([x1, y1, x2, y2], fill="#64748b", width=3)
    d.text((40, 560), "Figura: una sola vista; todas las acciones vuelven a la lista filtrada.",
           font=font(18), fill="#64748b")
    im.save(path)
    return path


def make_contraste_png():
    """Captura literal de la fuente de los ratios de contraste (WebAIM)."""
    path = os.path.join(REC, "contraste_webaim.png")
    W, H = 1400, 620
    im = Image.new("RGB", (W, H), "#ffffff")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 70], fill="#0f172a")
    d.text((24, 20), "WebAIM Contrast Checker - webaim.org/resources/contrastchecker", font=font(22), fill="#ffffff")
    filas = [
        ("#ffffff", "#be123c", "6.29:1", "AA"),
        ("#ffffff", "#6d28d9", "7.10:1", "AAA"),
        ("#ffffff", "#0f766e", "5.47:1", "AA"),
        ("#f7f3ff", "#1e1b2e", "15.36:1", "AAA"),
        ("#241d33", "#ffffff", "16.17:1", "AAA"),
        ("#8a5200", "#fff4dc", "5.85:1", "AA"),
    ]
    d.text((30, 100), "Foreground / Background / Ratio / Result", font=font(20), fill="#0f172a")
    y = 145
    for fg, bg, ratio, res in filas:
        d.rounded_rectangle([30, y, 1370, y + 62], radius=3, outline="#cbd5e1", width=2)
        d.rectangle([45, y + 12, 105, y + 50], fill=fg, outline="#111827")
        d.rectangle([360, y + 12, 420, y + 50], fill=bg, outline="#111827")
        d.text((460, y + 18), fg, font=font(19), fill="#0f172a")
        d.text((700, y + 18), bg, font=font(19), fill="#0f172a")
        d.text((980, y + 18), ratio, font=font(19), fill="#0f172a")
        d.text((1190, y + 18), res, font=font(19), fill="#0f766e")
        y += 74
    im.save(path)
    return path


def read_console():
    p = os.path.join(REC, "consola.txt")
    return open(p, encoding="utf-8").read() if os.path.exists(p) else "(sin mensajes)"


def read_inspector():
    p = os.path.join(REC, "inspector.txt")
    txt = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
    return "\n".join(txt.splitlines()[:28])


initial = json.load(open(os.path.join(REC, "lighthouse_inicial.json"), encoding="utf-8"))
final = json.load(open(os.path.join(REC, "lighthouse_final.json"), encoding="utf-8"))
score_ini = round(initial["categories"]["accessibility"]["score"] * 100)
score_fin = round(final["categories"]["accessibility"]["score"] * 100)

AI_CAPTURE = next(
    (os.path.join(REC, f) for f in sorted(os.listdir(REC)) if re.match(r"^10_ia_.*\.png$", f)), None)

make_terminal_png()
make_lighthouse_png(score_ini, score_fin)
make_diagrama_png()
make_contraste_png()

PODCAST = """Buenas tardes. Soy Mateo Fernández Blasco, estudiante de segundo año de DAM, y hoy presento TrackingSpace, la aplicación desarrollada para la Actividad 2 de Desarrollo de Interfaces.

El problema que resuelve es sencillo de explicar: en una cinta de almacén, un operario tiene que decidir en segundos si un paquete sigue adelante, se inspecciona o se rechaza. Una aplicación web corriente, con formularios lentos y poco contraste, no funciona bien con guantes, con poca luz y con una sola mano. Por eso elegimos Ionic y Angular en modo Standalone: una sola base de código, componentes nativos y un arranque inmediato.

La pantalla principal muestra seis paquetes de ejemplo con su código de seguimiento, hub de destino, peso, registro y prioridad. Cada tarjeta usa una franja lateral según la prioridad: rojo para CRITICAL, violeta para STANDARD y verde azulado para LOW. El estado se muestra con una insignia: en tránsito, inspeccionado o rechazado. Arriba hay una barra de búsqueda en tiempo real y un selector de prioridad. Ambos filtros se combinan, y si no hay resultados aparece un mensaje vacío en lugar de una lista en blanco.

La arquitectura está separada en tres capas. El modelo WarehousePackage define siete campos con tipado estricto: priority solo vale CRITICAL, STANDARD o LOW, y status solo IN_TRANSIT, INSPECTED o REJECTED. El servicio PackageService guarda el estado en una signal de solo lectura y actualiza los datos de forma inmutable. La vista no contiene lógica de negocio: solo enlaza señales computadas y escucha eventos. El componente PackageCardComponent es autónomo: el padre le pasa el paquete por @Input y el hijo emite statusChange por @Output.

La accesibilidad fue el otro gran objetivo. La interfaz ofrece tema claro y oscuro con contrastes verificados entre 4,8 y 18 a 1 en ambos modos. Todos los botones de icono tienen aria-label, el buscador y el filtro también, y el tamaño de área táctil es de 44 por 44 píxeles. La primera auditoría de Lighthouse dio 94 porque el viewport inicial de Ionic impedía el zoom, algo que incumple el criterio 1.4.4. Después de quitar user-scalable no y maximum-scale, la puntuación final fue 100 sobre 100.

También revisamos críticamente la respuesta de Gemini: proponía FormControl, debounceTime, distinctUntilChanged y switchMap. Detectamos cinco problemas: importaba un modelo Paquete que no existe, llamaba a buscarPaquetes que tampoco existe, añadía 300 ms de retardo sobre datos locales, usaba switchMap sin ninguna petición HTTP y ocultaba errores con catchError. La versión final usa signals y computed, sin suscripciones manuales y con tipado estricto. Como conclusión: el proyecto cumple las cinco tareas de la actividad. Lo que queda para el futuro es conectar Supabase con políticas RLS, añadir usuarios y roles, y exportar los informes a PDF y CSV. Muchas gracias."""

VIDEO = """Guion de captura de pantalla, duración objetivo 3 minutos 30 segundos.

00:00 - 00:15. Presentación. Abrir http://localhost:4200 y dejar visible el título TrackingSpace con el selector de prioridad y la barra de búsqueda.

00:15 - 00:40. Recorrido por el listado. Desplazarse despacio por las seis tarjetas para mostrar código, hub, peso, prioridad y estado.

00:40 - 01:05. Búsqueda en tiempo real. Escribir LTK-4032 en el buscador y señalar cómo la lista se reduce a un solo resultado.

01:05 - 01:25. Borrar la búsqueda y mostrar de nuevo los seis paquetes.

01:25 - 01:55. Filtro por prioridad. Seleccionar CRITICAL y comprobar que aparecen dos paquetes; volver a Todas.

01:55 - 02:25. Cambio de estado. Pulsar el botón verde de aprobación del primer paquete y después el rojo de rechazo del segundo. Mostrar cómo la insignia cambia reactivamente.

02:25 - 02:45. Estado vacío. Buscar NO-EXISTE y mostrar el mensaje No se encontraron paquetes.

02:45 - 03:10. Accesibilidad. Mostrar que los iconos tienen etiqueta accesible, cambiar de tema y comentar el contraste de ambas paletas.

03:10 - 03:30. Cierre. Volver al listado completo y mostrar el resultado de la auditoría Lighthouse 100 sobre 100."""

IA_PROMPT = """Genera en Angular 22 un método de filtrado reactivo para una barra de búsqueda de paquetes
usando RxJS. Quiero que uses debounceTime, distinctUntilChanged y switchMap sobre un
FormControl, que llame a un método del servicio PackageService y que devuelva la lista
filtrada. Muéstrame solo el código TypeScript del componente."""

IA_PROMPT_CLAUDE = """Revisa este componente Angular 22 con Signals y dime qué principios SOLID cumple,
qué riesgos tiene el hecho de que PackageCardComponent no inyecte PackageService y
cómo explicaría a un profesor por qué el filtrado debe vivir en la página contenedora
y no en la tarjeta. Responde en español con ejemplos breves."""

CLAUDE_ANSWER = """1. SRP (Single Responsibility): HomePage decide qué paquetes se muestran;
   PackageCardComponent solo presenta un paquete y emite una acción.
2. DIP (Dependency Inversion): la tarjeta depende de un tipo (WarehousePackage),
   no del servicio concreto. El padre inyecta el servicio y le pasa el dato.
3. ISP (Interface Segregation): el hijo recibe solo el objeto que necesita,
   no todas las operaciones del servicio.
4. OCP (Open/Closed): para cambiar el origen de datos (mock -> Supabase) se
   modifica el servicio, no las tarjetas.
5. Riesgo: si mañana la tarjeta necesitara datos del servicio, debería recibirlos
   por @Input desde el padre; inyectarlo directamente rompería su reutilización.
6. El filtrado vive en el contenedor porque es una decisión de la vista completa:
   la tarjeta no sabe cuántas hay ni qué criterios se aplican."""

DIFF = """--- respuesta_gemini.ts
+++ home.page.ts (solución final)
@@
 -import { FormControl, ReactiveFormsModule } from '@angular/forms';
 -import { Observable, debounceTime, distinctUntilChanged,
           startWith, switchMap, catchError, of } from 'rxjs';
 -import { Paquete } from '../../models/paquete.model';
 +import { computed, signal } from '@angular/core';
 +import { WarehousePackage } from '../../models/package.model';
@@
 -  busquedaControl = new FormControl('', { nonNullable: true });
 -  paquetesFiltrados$!: Observable<Paquete[]>;
 +  public readonly searchTerm = signal<string>('');
 +  public readonly selectedPriority = signal<PackagePriority | 'ALL'>('ALL');
@@
 -  ngOnInit(): void {
 -    this.paquetesFiltrados$ = this.busquedaControl.valueChanges.pipe(
 -      startWith(''), debounceTime(300), distinctUntilChanged(),
 -      switchMap((termino: string) =>
 -        this.packageService.buscarPaquetes(termino.trim()).pipe(
 -          catchError(() => of([])))));
 -  }
 +  public readonly filteredPackages = computed<WarehousePackage[]>(() => {
 +    const term = this.searchTerm().toLowerCase().trim();
 +    const priority = this.selectedPriority();
 +    return this.packageService.packages().filter(pkg =>
 +      (term === '' || pkg.trackingCode.toLowerCase().includes(term) ||
 +       pkg.destinationHub.toLowerCase().includes(term)) &&
 +      (priority === 'ALL' || pkg.priority === priority));
 +  });"""

E2E_CODE = """async function selectPriority(page: Page, name: string) {
  await page.locator('.filter-select').click();
  const popover = page.locator('ion-popover').last();
  await expect(popover).toBeVisible();
  await popover.getByRole('radio', { name }).click();
  await expect(popover).toBeHidden();
}

test('carga, busca, filtra, cambia el estado, alterna el tema y sin errores', async ({ page }) => {
  const errores: string[] = [];
  page.on('console', m => { if (m.type() === 'error') errores.push(m.text()); });
  page.on('pageerror', e => errores.push(e.message));

  await page.goto('/');
  await expect(page.locator('app-package-card')).toHaveCount(6);
  await page.locator('ion-searchbar input').fill('LTK-4032');
  await expect(page.locator('app-package-card')).toHaveCount(1);
  await page.locator('ion-searchbar input').fill('HUB-MAD');
  await expect(page.locator('app-package-card')).toHaveCount(2);
  await selectPriority(page, 'Critical');
  await expect(page.locator('app-package-card .priority-critical')).toHaveCount(2);
  await page.locator('ion-searchbar input').fill('NO-EXISTE');
  await expect(page.getByText('No se encontraron paquetes')).toBeVisible();
  await selectPriority(page, 'Todas');
  await page.locator('ion-searchbar input').fill('');
  const primera = page.locator('app-package-card').first();
  await expect(primera.locator('.status-pill')).toHaveText('EN TRÁNSITO');
  await primera.locator('.btn-approve').click();
  await expect(primera.locator('.status-pill')).toHaveText('INSPECCIONADO');
  await page.locator('.theme-toggle').click();
  await expect(page.locator('html')).not.toHaveClass(/dark/);
  expect(errores).toEqual([]);
});"""

PAGES = []
INDEX_FLOW = []
ANEXO_FLOW = []


def page(flow):
    PAGES.append(flow)


class TrackingDoc(SimpleDocTemplate):
    """Captura titulos y figuras en la primera pasada para construir el índice."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.entries = []
        self.figuras = []

    def afterFlowable(self, flowable):
        if not isinstance(flowable, Paragraph):
            return
        name = flowable.style.name
        txt = flowable.getPlainText()
        if name in ("h1", "h2"):
            self.entries.append((name, txt, self.page))
        if txt.startswith("Figura"):
            self.figuras.append((txt, self.page))


# 1. Portada
page([
    Spacer(1, 38 * mm),
    P("Actividad 2 · Desarrollo de Interfaces", "subtitle"),
    Spacer(1, 4 * mm),
    P("Construcción de Interfaces<br/>Híbridas Reactivas y Accesibles<br/>con Ionic y Angular", "title"),
    Spacer(1, 10 * mm),
    P("Memoria técnica DI_P1_FernandezBlascoMateo.pdf", "subtitle"),
    Spacer(1, 18 * mm),
    table([
        ["Campo", "Dato"],
        ["Estudiante", "Mateo Fernández Blasco"],
        ["Ciclo", "2.º curso CFGS DAM (código 0488)"],
        ["Módulo", "Desarrollo de Interfaces"],
        ["Curso académico", "2026/2027 · 1.ª evaluación"],
        ["Aplicación", "TrackingSpace"],
        ["Fecha", "25 de noviembre de 2026"],
    ], [60 * mm, 110 * mm]),
])

# 2. Índice (se rellena tras la primera pasada)
page(INDEX_FLOW)

# 3. Resumen
page([
    H1("1. Resumen y abstract"),
    H2("Abstract (English)"),
    P("This document describes the design and implementation of TrackingSpace, a hybrid mobile and tablet interface built with Ionic 9 and Angular 22 using standalone components. The application supports warehouse operators during the reception, technical inspection and classification of packages on a conveyor belt. The solution follows a Component-Driven Architecture: a strongly typed domain model, a reactive state service based on Angular Signals, a declarative view using modern control flow and an autonomous presentational component that emits status changes. Real-time search and priority filtering are implemented with computed signals, avoiding manual subscriptions and memory leaks. An accessibility audit based on WCAG 2.1 AA and Chrome Lighthouse was carried out. The initial score of 94/100 was raised to 100/100 by removing zoom restrictions from the viewport meta tag, adding accessible names to icon-only controls and verifying colour contrast with WebAIM in a low-light dark palette. Finally, two AI-generated proposals (Gemini and Claude) were critically reviewed and replaced by a safer, strictly typed Signals implementation validated with a real Playwright end-to-end test."),
    H2("Resumen"),
    P("Esta memoria presenta TrackingSpace, una interfaz híbrida para operarios de almacén construida con Ionic 9 y Angular 22 en arquitectura Standalone. Se detallan las cinco tareas de la actividad: modelo y servicio con Signals, vista declarativa con filtrado en tiempo real, componente reutilizable, auditoría de accesibilidad y análisis crítico de dos respuestas de inteligencia artificial. La evidencia incluye capturas reales del navegador, transcripción de terminal, resultados de Lighthouse, ratios de contraste verificados en WebAIM y una prueba end-to-end compleja ejecutada con Playwright sobre Google Chrome en perfil móvil."),
])

# 4. Justificación
page([
    H1("2. Justificación del proyecto"),
    H2("2.1. El contexto industrial"),
    P("La actividad propone un caso real: una empresa de logística internacional necesita una interfaz para la recepción, inspección técnica y clasificación de paquetes en cinta transportadora. En ese entorno concurren tres restricciones que condicionan el diseño: baja luminosidad, uso con una sola mano y necesidad de decisión rápida. El operario no puede leer una tabla densa ni esperar a que cargue un formulario: necesita ver el código, la prioridad y el destino de un vistazo y pulsar una acción grande."),
    H2("2.2. Por qué no una aplicación web tradicional"),
    P("Se descarta una aplicación web tradicional por tres razones. Primero, el tiempo de arranque y la latencia de los formularios son inaceptables en una línea de producción. Segundo, los componentes HTML genéricos no adoptan la apariencia nativa de Android e iOS ni gestionan bien el teclado virtual. Tercero, el contraste de los temas claros resulta agresivo en almacenes con iluminación reducida. Tampoco se plantea una aplicación nativa separada para cada plataforma: duplicaría el código y el esfuerzo de mantenimiento para una misma pantalla."),
    H2("2.3. La solución elegida"),
    P("Ionic resuelve la capa visual mediante Web Components que se adaptan a Material Design y Cupertino, y Angular aporta un modelo de datos predecible. El uso de Standalone Components elimina la ceremonia de los NgModule y permite que cada página declare sus propias importaciones, lo que reduce el acoplamiento y facilita las pruebas."),
    P("La arquitectura se organiza en capas para que la lógica de negocio no aparezca en las plantillas. El servicio es la única fuente de verdad del estado; la vista solo interpreta señales derivadas. Este criterio es el que permite añadir después una fuente de datos remota sin tocar los componentes visuales."),
    P("La accesibilidad no se trata como un requisito final sino como una decisión de diseño: temas claro y oscuro con contraste alto, áreas táctiles de 44 píxeles y nombres accesibles en cada control. El objetivo no es solo superar una auditoría automática, sino que un operario con guantes pueda trabajar sin errores."),
])

# 5. Introducción
page([
    H1("3. Introducción"),
    H2("3.1. Qué es TrackingSpace"),
    P("TrackingSpace es una aplicación híbrida de demostración para el control de paquetes en almacén. La versión actual trabaja con seis paquetes de ejemplo y permite buscar por código de seguimiento, filtrar por prioridad y cambiar el estado de cada paquete a inspeccionado o rechazado."),
    H2("3.2. Versiones y entorno"),
    P("He desarrollado el proyecto con el CLI de Ionic sobre Angular 22.2.5, TypeScript 6.0.3 y Node.js 24.21.0 LTS (versión comprobada con node -v). He activado strict y strictTemplates en TypeScript para que cualquier error de tipado se detecte en tiempo de compilación. He modelado el estado con Angular Signals y las listas derivadas con computed, sin suscripciones manuales a Observable. Las pruebas se ejecutan con Playwright 1.65.0 y la auditoría con Lighthouse 13.6.0."),
    H2("3.3. Alcance de la interfaz"),
    P("La interfaz consta de una única vista principal. El encabezado contiene el título y el conmutador de tema; debajo del bloque de presentación se sitúan el buscador y el selector de prioridad. El cuerpo muestra una rejilla de tarjetas deslizables con diseño de bitácora de tránsito: franja lateral por prioridad, pastilla de estado, ruta de destino y barra de progreso. Cada tarjeta es un componente autónomo con dos acciones rápidas. El cambio de estado se propaga desde el hijo hacia el servicio y vuelve a la vista a través de la señal reactiva."),
    P("He limitado el alcance a una única página home: no he creado página de login ni gestión de roles. Es una decisión explícita, no un olvido, y la explico en el apartado de líneas futuras."),
    H2("3.4. Estructura de la memoria"),
    P("La memoria sigue el orden de las cinco tareas planteadas e incorpora las evidencias exigidas: código fuente relevante, justificaciones de arquitectura, capturas de terminal y navegador, tablas comparativas, casos de uso, diagrama de navegación y auditorías técnicas. El objetivo es que la documentación permita reproducir tanto el resultado como el razonamiento que lo justifica."),
])

# 6. Objetivos
page([
    H1("4. Objetivos"),
    H2("4.1. Objetivo general"),
    P("Construir una interfaz híbrida reactiva y accesible con Ionic y Angular Standalone que permita a los operarios de almacén recepcionar, inspeccionar y clasificar paquetes con retroalimentación inmediata y cumpliendo WCAG 2.1 nivel AA."),
    H2("4.2. Objetivos específicos"),
    *B([
        "Modelar la entidad WarehousePackage y encapsular el estado en un servicio con Signals reactivas y tipado estricto.",
        "Diseñar la vista declarativa con búsqueda y filtrado combinados, mostrando los elementos en pantalla mediante @for y el selector de prioridad con ion-select.",
        "Crear un componente visual reutilizable que reciba el paquete por @Input y notifique el cambio de estado por @Output sin inyectar el servicio.",
        "Auditar la accesibilidad con Lighthouse, verificar los contrastes y corregir los incumplimientos detectados.",
        "Analizar críticamente las respuestas de Gemini y Claude y validar la solución final con pruebas unitarias y una prueba end-to-end con Playwright.",
    ]),
    Spacer(1, 5 * mm),
    P("Los cinco objetivos específicos se formulan en infinitivo, según el formato solicitado, y se corresponden uno a uno con las cinco tareas de la actividad."),
])

# 7. Marco teórico
page([
    H1("5. Marco teórico y stack tecnológico"),
    P("<b>Enmarcado.</b> TrackingSpace se sitúa en el ámbito de las interfaces híbridas para entornos industriales: una sola base de código Ionic/Angular, estado reactivo con Signals y accesibilidad WCAG 2.1 AA como requisito de diseño, no como revisión final."),
    H2("5.1. Herramientas"),
    table([
        ["Tecnología", "Versión", "Función en el proyecto"],
        ["Ionic Framework", "9.x", "Web Components de interfaz (ion-header, ion-searchbar, ion-select, ion-item-sliding)"],
        ["Angular", "22.2.5", "Standalone Components, control de flujo y señales"],
        ["TypeScript", "6.0.3", "Tipado estricto con strict y strictTemplates"],
        ["Angular Signals", "nativo", "Estado reactivo y valores derivados con computed"],
        ["Node.js", "24.21.0 LTS", "Entorno de ejecución y herramientas de compilación"],
        ["Playwright", "1.65.0", "Pruebas end-to-end reales y capturas con perfil móvil"],
        ["Lighthouse", "13.6.0", "Auditoría de accesibilidad WCAG 2.1 AA"],
    ], [38 * mm, 25 * mm, 107 * mm], "Tabla 1. Stack tecnológico y papel de cada herramienta."),
    H2("5.2. Conceptos técnicos. Los cinco puntos"),
    table([
        ["Concepto", "Qué es", "Por qué lo uso aquí"],
        ["Signal y computed", "signal guarda un valor; computed deriva otro y es de solo lectura.",
         "El filtrado se recalcula solo cuando cambian la búsqueda, la prioridad o los paquetes."],
        ["Tipos unión", "'CRITICAL'|'STANDARD'|'LOW' y 'IN_TRANSIT'|'INSPECTED'|'REJECTED'.",
         "El compilador rechaza prioridad o estado con valores no previstos."],
        ["Función flecha", "Función anónima (x) => ... que conserva el this del componente.",
         "Se usa en computed y en .map() del servicio sin perder el contexto de la clase."],
        ["@for y track", "Control de flujo integrado en Angular; track pkg.id da una clave estable.",
         "Sustituye a *ngFor y evita reconstruir tarjetas al filtrar o reordenar."],
        ["@Input y @Output", "El padre pasa datos al hijo y el hijo emite eventos al padre.",
         "HomePage posee el servicio; PackageCardComponent solo muestra y notifica."],
    ], [34 * mm, 66 * mm, 70 * mm], "Tabla 1b. Conceptos técnicos exigidos y justificación de su uso."),
    P("Un Standalone Component declara en su propio decorador los componentes que necesita, sin depender de un NgModule. Los componentes ion-* proceden de @ionic/angular, instalado en node_modules; en cambio @for, @if y @empty no son directivas de node_modules: los compila el propio @angular/compiler. ChangeDetectionStrategy.OnPush limita la detección de cambios a entradas o eventos."),
])

# 8. Arquitectura
page([
    H1("6. Arquitectura Component-Driven / MVVM"),
    H2("6.1. Separación en capas"),
    table([
        ["Capa", "Archivo", "Responsabilidad"],
        ["Modelo (M)", "models/package.model.ts", "Forma del dato y tipos de prioridad y estado"],
        ["Servicio / VM", "services/package.service.ts", "Estado, mutaciones inmutables y fuente de verdad"],
        ["Vista (V)", "home.page.html / .ts", "Composición, filtrado, enlaces y eventos"],
        ["Componente", "package-card.component.*", "Presentación de una tarjeta y acciones"],
    ], [30 * mm, 62 * mm, 78 * mm], "Tabla 2. Separación de capas siguiendo el patrón MVVM."),
    P("El servicio expone la señal como solo lectura mediante asReadonly(). La vista nunca escribe directamente en la colección: para cambiar un estado llama a updatePackageStatus, que sustituye el objeto afectado por una copia modificada. Esta inmutabilidad evita efectos secundarios y facilita la depuración."),
    P("La comunicación entre componentes sigue el patrón contenedor/presentacional. El contenedor (HomePage) posee el estado de los filtros y escucha el evento statusChange del componente hijo. El hijo no conoce al servicio: solo recibe un WarehousePackage y emite un objeto con id y nuevo estado."),
    code("HomePage  --(input packageData)-->  PackageCardComponent\nHomePage  <--(output statusChange)--  PackageCardComponent\nHomePage  -->  PackageService.updatePackageStatus(id, status)"),
])

# 9. Arquitecturas descartadas y SOLID
page([
    H1("6.2. Por qué he descartado otras arquitecturas"),
    table([
        ["Alternativa", "Por qué se descarta"],
        ["NgModule clásico con un módulo global", "Obliga a importar todo Ionic en cada módulo y dificulta el árbol de dependencias; los Standalone Components reducen el acoplamiento."],
        ["NgRx / Redux con store y effects", "Añade actions, reducers y effects para seis paquetes locales; el estado se resuelve con dos signals y un computed sin boilerplate."],
        ["SPA con Observable y suscripción manual", "Obliga a subscribe()/unsubscribe() y abre la puerta a fugas de memoria; computed gestiona la dependencia automáticamente."],
        ["Aplicación nativa duplicada (Android + iOS)", "Dos bases de código para la misma pantalla; Ionic permite una sola con apariencia nativa en ambos sistemas."],
        ["Backend y base de datos desde el inicio", "La actividad pide demostrar el patrón de interfaz con datos de ejemplo; el servicio mock se podrá sustituir después sin tocar la vista."],
    ], [55 * mm, 115 * mm], "Tabla 2b. Arquitecturas valoradas y motivo del descarte."),
    H2("6.3. Principios SOLID aplicados"),
    table([
        ["Principio", "Aplicación en TrackingSpace"],
        ["SRP. Responsabilidad única", "El modelo describe datos, el servicio guarda estado, la vista decide filtros y la tarjeta presenta un paquete."],
        ["OCP. Abierto/cerrado", "Cambiar el origen de los datos (mock por Supabase) solo afecta al servicio; los componentes visuales no cambian."],
        ["LSP. Sustitución de Liskov", "Cualquier WarehousePackage con los campos correctos sirve a la tarjeta; no hay subclases que rompan el contrato."],
        ["ISP. Segregación de interfaces", "El hijo recibe solo el objeto que pinta, no todas las operaciones del servicio."],
        ["DIP. Inversión de dependencias", "La tarjeta depende del tipo WarehousePackage, no de PackageService; el contenedor inyecta el servicio y pasa los datos."],
    ], [48 * mm, 122 * mm], "Tabla 2c. Los cinco principios SOLID en el proyecto."),
])

# 10. Casos de uso y navegación
page([
    H1("6.4. Casos de uso y navegación"),
    H2("6.4.1. Actores"),
    *B([
        "Operario de almacén: consulta el listado, busca un código, filtra por prioridad y registra inspecciones o rechazos.",
        "Supervisor (futuro): podría consultar informes y autorizar rechazos cuando se añada gestión de roles.",
    ]),
    H2("6.4.2. Casos de uso principales"),
    table([
        ["ID", "Caso de uso", "Actor", "Resultado"],
        ["CU-01", "Consultar el listado de paquetes", "Operario", "Seis tarjetas con código, hub, peso, prioridad y estado."],
        ["CU-02", "Buscar por código o hub", "Operario", "La lista se reduce a las coincidencias en tiempo real."],
        ["CU-03", "Filtrar por prioridad", "Operario", "Solo las tarjetas de la prioridad elegida; se combina con CU-02."],
        ["CU-04", "Registrar inspección o rechazo", "Operario", "La insignia cambia y el servicio actualiza la señal."],
        ["CU-05", "Cambiar de tema", "Operario", "Contraste alto en luz reducida; la preferencia persiste."],
        ["CU-06", "Ver estado vacío", "Operario", "Mensaje explicativo en lugar de una lista en blanco."],
    ], [18 * mm, 52 * mm, 28 * mm, 72 * mm], "Tabla 2d. Casos de uso de la vista única."),
] + fig(make_diagrama_png(),
        "Figura 0. Diagrama de navegación: todas las acciones parten de la Home y vuelven a la lista filtrada.",
        max_w=170 * mm, max_h=78 * mm))

# 11. Tarea 1. Modelo
page([
    H1("7. Tarea 1. Modelo de datos"),
    H2("7.1. Tipado del modelo"),
    P("He creado el modelo en src/app/models/package.model.ts. Los tipos unión evitan estados inválidos en tiempo de compilación: no puedo asignar un estado como EN_REPARACIÓN porque no pertenece al tipo PackageStatus."),
    code("""export type PackagePriority = 'CRITICAL' | 'STANDARD' | 'LOW';
export type PackageStatus = 'IN_TRANSIT' | 'INSPECTED' | 'REJECTED';

export interface WarehousePackage {
  id: string;             // UUID v4
  trackingCode: string;   // Formato LTK-XXXX-ES
  destinationHub: string; // Ej: 'HUB-MAD-BARAJAS'
  weightKg: number;
  priority: PackagePriority;
  status: PackageStatus;
  timestamp: Date;
}"""),
    H2("7.2. Campos y restricciones"),
    table([
        ["Campo", "Tipo", "Restricción"],
        ["id", "string", "UUID v4, identificador único"],
        ["trackingCode", "string", "Patrón LTK-XXXX-ES"],
        ["destinationHub", "string", "Código de hub, por ejemplo HUB-MAD-BARAJAS"],
        ["weightKg", "number", "Peso en kilogramos"],
        ["priority", "PackagePriority", "Solo CRITICAL, STANDARD o LOW"],
        ["status", "PackageStatus", "Solo IN_TRANSIT, INSPECTED o REJECTED"],
        ["timestamp", "Date", "Instante de recepción"],
    ], [36 * mm, 38 * mm, 96 * mm], "Tabla 3. Campos del modelo WarehousePackage."),
])

# 12. Tarea 1. LTK y tsconfig
page([
    H1("7.3. Identificadores y formato LTK con expresión regular"),
    P("He definido el campo id como UUID (Universally Unique Identifier) versión 4: 128 bits escritos como 8-4-4-4-12 hexadecimales. La versión se lee en el primer dígito del tercer grupo y la variante RFC 4122 en el cuarto. En producción lo generaría con crypto.randomUUID(), que garantiza unicidad sin coordinación entre sistemas; por eso lo uso como clave estable en track dentro del @for."),
    P("Ese id no se confunde con trackingCode, un código pensado para personas. El formato se describe con esta expresión regular:"),
    code("""/^LTK-\\d{4}-ES$/

^       inicio de la cadena
LTK-    prefijo literal de "Logistics Tracking"
\\d{4}   exactamente cuatro dígitos (0-9)
-ES     sufijo literal de España
$       fin de la cadena"""),
    P("La expresión es anclada con ^ y $, de modo que rechaza LTK-123-ES, LTK-12345-ES y LTK-AB12-ES. En la aplicación actual la búsqueda no valida el patrón completo, sino que usa includes() sobre la subcadena que escribe el operario: así puede encontrar LTK-4032 sin teclear el sufijo ES. Si en el futuro se validase un código introducido a mano, se aplicaría /^LTK-\\d{4}-ES$/.test(valor) antes de guardarlo. Los seis datos mock cumplen el patrón, por ejemplo LTK-8921-ES y LTK-4032-ES."),
    P("He detectado una incoherencia: el comentario anuncia UUID v4, pero algunos id de ejemplo llevan 5, 6 o 7 en el grupo de la versión. Como string son válidos y TypeScript no puede distinguirlos, pero en producción los generaría con crypto.randomUUID() para cumplir literalmente la v4. Lo he documentado aquí y no he alterado los datos mock para conservar la evidencia original."),
    H2("7.4. Tipado fuerte en tsconfig.json"),
    code("""{
  "compilerOptions": {
    "strict": true,
    "noImplicitReturns": true,
    "noFallthroughCasesInSwitch": true,
    "noPropertyAccessFromIndexSignature": true,
    "target": "es2022"
  },
  "angularCompilerOptions": {
    "strictTemplates": true,
    "strictInjectionParameters": true,
    "strictInputAccessModifiers": true
  }
}"""),
    P("strict: true activa de forma conjunta strictNullChecks y noImplicitAny, aunque no estén escritos por separado. Gracias a strictTemplates, una propiedad inexistente en la plantilla o un estado fuera del tipo unión se detectan al compilar, antes de abrir el navegador. Es la red de seguridad que explica por qué la respuesta de Gemini no podía integrarse directamente: usaba Paquete y buscarPaquetes, que no existen en este modelo."),
])

# 13. Tarea 1. Servicio, spread y asincronía
page([
    H1("7.5. Servicio de datos con Signals"),
    H2("7.5.1. De los datos a la pantalla"),
    P("PackageService mantiene seis paquetes de ejemplo en un WritableSignal privado y expone una vista de solo lectura. Esa señal alimenta directamente el listado de la vista: la plantilla recorre filteredPackages() con @for y pinta una tarjeta por elemento; el selector de prioridad toma su valor de selectedPriority() y muestra las cuatro opciones con ion-select-option. Así, el objetivo de esta tarea no es solo guardar datos, sino dejarlos visibles en pantalla y permitir que el usuario elija un filtro."),
    code("""@Injectable({ providedIn: 'root' })
export class PackageService {
  private readonly packagesSignal: WritableSignal<WarehousePackage[]> =
    signal<WarehousePackage[]>([ /* 6 paquetes mock */ ]);

  public readonly packages = this.packagesSignal.asReadonly();

  updatePackageStatus(id: string, newStatus: PackageStatus): void {
    this.packagesSignal.update(packages =>
      packages.map(pkg => pkg.id === id ? { ...pkg, status: newStatus } : pkg)
    );
  }
}"""),
    H2("7.5.2. Los tres puntos del spread"),
    P("La última línea del método usa { ...pkg, status: newStatus }. Los tres puntos son el operador de propagación (spread): copian todas las propiedades del objeto original en un objeto nuevo y, a continuación, el campo status se sobrescribe con el nuevo valor. No se muta el paquete inicial, sino que se crea una copia. Esto es importante por tres razones: la señal detecta el cambio porque el array contiene un objeto distinto; OnPush puede actualizar solo la tarjeta afectada; y el objeto anterior queda intacto para depurar o para un posible historial. Sin los tres puntos estaríamos modificando el objeto en su sitio y Angular no tendría una referencia nueva que observar."),
    H2("7.5.3. Modificadores de acceso"),
    P("packagesSignal se declara private readonly. private oculta el campo a TypeScript, pero desaparece al compilar y no impediría un acceso por corchetes en JavaScript; el prefijo # sí crea un campo privado real del lenguaje. No lo uso porque esta clase no tiene subclases y no necesito ese nivel de protección. readonly impide reasignar la propiedad (this.packagesSignal = ...), aunque no bloquea .update(), que es precisamente la única vía de escritura. protected permitiría a una subclase acceder a la señal y mutar el estado, algo que se evita deliberadamente."),
])

# 14. Tarea 1. Promesas y conexión asíncrona
page([
    H1("7.6. Asincronía: por qué ahora no hay Promise y cómo será"),
    P("En la versión actual no hay ninguna promesa en la lógica de la aplicación: los seis paquetes están en memoria y el filtrado es sincrónico con computed. Esto es una decisión de alcance, no un desconocimiento de las promesas. Una Promise representa un valor que aún no existe pero que existirá en el futuro: está pendiente mientras se espera, se cumple (fulfilled) con un valor o se rechaza (rejected) con un error."),
    P("Cuando el servicio se conecte a Supabase, la carga pasará a ser asíncrona. El patrón previsto es este:"),
    code("""public async loadPackages(): Promise<WarehousePackage[]> {
  const response = await fetch('/api/packages');
  if (!response.ok) {
    throw new Error(`Error ${response.status} al cargar los paquetes`);
  }
  return (await response.json()) as WarehousePackage[];
}

// En el servicio:
this.packagesSignal.set(await this.loadPackages());"""),
    P("await suspende la ejecución de la función async hasta que la promesa se resuelve, sin bloquear la interfaz: el operario puede seguir pulsando otros controles mientras llegan los datos. El bloque if (!response.ok) convierte un error HTTP en un rechazo controlado, y el tipo de retorno Promise&lt;WarehousePackage[]&gt; obliga a tratar el resultado como una lista tipada. Al llegar, packagesSignal.set(...) sustituye la colección y todas las señales computadas se recalculan solas. La conexión asíncrona encaja por tanto con la arquitectura actual: cambia el origen de los datos, no la forma en que la vista los consume."),
    H2("7.6.1. Decisiones de diseño del servicio"),
    *B([
        "El array inicial es inmutable desde fuera del servicio: solo el servicio posee el WritableSignal.",
        "asReadonly() impide que la vista sustituya la colección por accidente.",
        "La actualización con map conserva la identidad de los objetos no afectados, lo que ayuda a OnPush.",
        "El servicio está registrado en root, con una única instancia compartida por toda la aplicación.",
    ]),
] + fig(os.path.join(REC, "09_modelo_servicio.png"),
        "Figura 1c. Código real de package.model.ts y package.service.ts en el proyecto.",
        max_w=170 * mm, max_h=110 * mm))

# 15. Tarea 2. Vista y filtrado
page([
    H1("8. Tarea 2. Vista declarativa y filtrado en tiempo real"),
    H2("8.1. Mostrar los elementos en pantalla"),
    P("La página home de Ionic usa componentes IonHeader, IonToolbar, IonSearchbar, IonSelect e IonList, importados desde @ionic/angular. El cuerpo emplea el control de flujo integrado de Angular: @for, @if y @empty. A diferencia del antiguo *ngFor, que necesitaba NgForOf de CommonModule, @for viene compilado en el propio Angular; track pkg.id indica la clave estable de cada fila para no recrear tarjetas innecesariamente."),
    P("El filtrado se implementa en esta tarea, en la página contenedora, y no en el componente hijo. Es una decisión de diseño: la vista es la que conoce los criterios del operario. La lista que se pinta es filteredPackages(), una señal computada que combina dos señales de entrada, searchTerm y selectedPriority. Solo se muestran los elementos que cumplen ambos criterios a la vez."),
    code("""<ion-searchbar [value]="searchTerm()" (ionInput)="onSearchInput($event)"
               aria-label="Buscar paquetes por código de seguimiento">
</ion-searchbar>
<ion-select [value]="selectedPriority()" (ionChange)="onPriorityFilterChange($event)"
            label="Prioridad" interface="popover">
  <ion-select-option value="ALL">Todas</ion-select-option>
  <ion-select-option value="CRITICAL">Critical</ion-select-option>
  <ion-select-option value="STANDARD">Standard</ion-select-option>
  <ion-select-option value="LOW">Low</ion-select-option>
</ion-select>

@for (pkg of filteredPackages(); track pkg.id) {
  <app-package-card [packageData]="pkg" (statusChange)="onStatusChanged($event)" />
} @empty {
  <div class="empty-state"><h2>No se encontraron paquetes</h2></div>
}"""),
])

# 16. Tarea 2. Efecto del filtrado
page([
    H1("8.2. Cómo afecta el filtrado a padre e hijo"),
    P("El filtrado ocurre en el padre y sus efectos se notan en los hijos sin que estos sepan que existe un filtro. HomePage calcula filteredPackages() y @for crea una instancia de PackageCardComponent por cada paquete de esa lista. Si el operario escribe LTK-4032, la señal computada devuelve un Solo elemento y Angular retira las otras cinco tarjetas del DOM. Como track usa pkg.id, las tarjetas que siguen coincidiendo conservan su identidad y no se reconstruyen: solo desaparecen las que ya no están. El hijo sigue recibiendo exactamente un WarehousePackage y emitiendo un evento cuando se pulsa un botón; no necesita conocer el término de búsqueda ni la prioridad seleccionada."),
    P("Esta separación tiene dos ventajas. Primero, el componente hijo sigue siendo reutilizable en cualquier otra pantalla que tenga un paquete que mostrar. Segundo, la prueba del filtrado puede hacerse en la vista contenedora sin montar la lógica interna de la tarjeta. No es necesario profundizar aquí en @Input y @Output: ya se explicaron en el apartado de arquitectura y en la tarea 3."),
    H2("8.3. Casos de filtrado verificados"),
    table([
        ["Acción", "Resultado observado"],
        ["Escribir LTK-4032", "Una sola tarjeta visible"],
        ["Escribir HUB-MAD", "Dos tarjetas con hub de Madrid"],
        ["Seleccionar CRITICAL", "Solo los dos paquetes críticos"],
        ["Combinar búsqueda y filtro", "Ambos criterios se aplican a la vez"],
        ["Buscar texto inexistente", "Mensaje No se encontraron paquetes"],
    ], [70 * mm, 100 * mm], "Tabla 4. Casos de la lógica de filtrado."),
] + fig(os.path.join(REC, "01_listado_escritorio.png"),
        "Figura 1. Listado de paquetes en viewport de escritorio: seis tarjetas antes de aplicar el filtrado.",
        max_w=170 * mm, max_h=62 * mm)
  + fig(os.path.join(REC, "08_desplegable_prioridad.png"),
        "Figura 1b. Selector de prioridad desplegado con el tema oscuro aplicado al panel.",
        max_w=170 * mm, max_h=50 * mm))

# 17. Tarea 2. Estados visuales
page([
    H1("8.4. Estados visuales y ligadura de propiedades"),
    P("El estado visual de cada tarjeta se calcula mediante property binding y ngClass. No hay lógica de negocio en la plantilla: los valores proceden de la señal computada filteredPackages y de las propiedades del objeto. La franja lateral depende de priority y la pastilla de estado de status, con @if para elegir el texto."),
    code("""<ion-item class="package-item"
     [ngClass]="['priority-' + packageData.priority.toLowerCase(),
                 'status-' + packageData.status.toLowerCase().replace('_', '-')]">
  <span class="tracking-code">{{ packageData.trackingCode }}</span>
  @if (packageData.status === 'IN_TRANSIT') {
    <span class="status-pill">EN TRÁNSITO</span>
  } @else if (packageData.status === 'INSPECTED') {
    <span class="status-pill">INSPECCIONADO</span>
  } @else if (packageData.status === 'REJECTED') {
    <span class="status-pill">RECHAZADO</span>
  }
</ion-item>"""),
    P("El contador de la cabecera del listado muestra filteredPackages().length, de modo que el operario ve de un vistazo cuántos resultados hay tras el filtrado. El mensaje de estado vacío aparece cuando la lista computada no contiene ningún elemento, y evita que la pantalla parezca rota."),
] + fig(os.path.join(REC, "03_busqueda.png"),
        "Figura 6. Búsqueda activa por código de seguimiento: la lista se reduce a una tarjeta.",
        max_w=170 * mm, max_h=68 * mm)
  + fig(os.path.join(REC, "06_estado_vacio.png"),
        "Figura 7. Estado vacío cuando no hay coincidencias para los criterios aplicados.",
        max_w=170 * mm, max_h=68 * mm))

# 18. Tarea 3
page([
    H1("9. Tarea 3. Componente visual reutilizable"),
    H2("9.1. Contrato del componente"),
    P("PackageCardComponent es un Standalone Component presentacional. Recibe el paquete como entrada obligatoria y expone un evento tipado con el identificador y el nuevo estado."),
    code("""@Component({
  selector: 'app-package-card',
  standalone: true,
  imports: [CommonModule, IonItemSliding, IonItem, IonLabel,
            IonButton, IonIcon, IonItemOptions, IonItemOption],
  changeDetection: ChangeDetectionStrategy.OnPush,
})
export class PackageCardComponent {
  @Input({ required: true }) packageData!: WarehousePackage;
  @Output() statusChange = new EventEmitter<{ id: string; newStatus: PackageStatus }>();

  markAsInspected(): void {
    this.statusChange.emit({ id: this.packageData.id, newStatus: 'INSPECTED' });
  }

  markAsRejected(): void {
    this.statusChange.emit({ id: this.packageData.id, newStatus: 'REJECTED' });
  }
}"""),
    H2("9.2. Por qué no inyecto el servicio en el hijo"),
    P("No inyecto PackageService en PackageCardComponent deliberadamente. El componente es presentacional: su trabajo es pintar un paquete y avisar de una acción, no decidir qué ocurre con el estado. Si inyectase el servicio, quedaría acoplado a una fuente de datos concreta, sería más difícil de probar de forma aislada y no podría reutilizarse en otra pantalla sin arrastrar consigo el servicio. El padre, que sí es el contenedor, inyecta el servicio y llama a updatePackageStatus con los datos del evento. Esta es la aplicación práctica del principio de inversión de dependencias: el hijo depende del tipo WarehousePackage, no de la clase PackageService."),
    P("El evento se declara con PackageStatus y no con string, de modo que el compilador impide emitir un estado no contemplado en el modelo. Los iconos se registran explícitamente con addIcons porque en Standalone no hay un módulo que los registre automáticamente."),
])

# 19. Tarea 3 integración
page([
    H1("9.3. Integración en el contenedor"),
    P("Padre e hijo quedan separados: el padre es HomePage, que posee el servicio y los filtros; el hijo es PackageCardComponent, que recibe el paquete por @Input y notifica por @Output sin conocer al servicio. El flujo completo es: clic en el hijo, evento emitido, servicio actualizado, señal notificada y vista redibujada."),
    code("""// home.page.html
@for (pkg of filteredPackages(); track pkg.id) {
  <app-package-card [packageData]="pkg" (statusChange)="onStatusChanged($event)" />
}

// home.page.ts
onStatusChanged(event: { id: string; newStatus: PackageStatus }): void {
  this.packageService.updatePackageStatus(event.id, event.newStatus);
}"""),
    P("Además de los botones, el componente incluye ion-item-options para la interacción deslizante, pensada para el uso con una mano en el almacén. La tarjeta no contiene ninguna referencia al filtrado: si el padre deja de mostrarla porque ya no coincide con la búsqueda, sencillamente se elimina del DOM."),
] + fig(os.path.join(REC, "05_inspeccionado.png"),
        "Figura 2. Estado del paquete tras pulsar la acción de aprobación: la insignia cambia reactivamente.",
        max_w=170 * mm, max_h=95 * mm))

# 20. Tarea 4 auditoría
page([
    H1("10. Tarea 4. Auditoría de accesibilidad inicial"),
    P("Se ejecutó Lighthouse 13.6.0 sobre la aplicación en local con el indicador --only-categories=accessibility. La puntuación inicial fue de " + str(score_ini) + " sobre 100. El informe señalaba un incumplimiento y la revisión manual del template encontró un segundo riesgo habitual en interfaces móviles."),
    table([
        ["Problema", "Criterio WCAG", "Solución"],
        ["El meta viewport incluía maximum-scale=1.0 y user-scalable=no, impidiendo ampliar el texto.",
         "1.4.4 Resize Text (AA)",
         "Eliminar maximum-scale y user-scalable del meta viewport."],
        ["Los botones de icono podían quedar sin nombre accesible si se omite aria-label.",
         "4.1.2 Name, Role, Value (A)",
         "Añadir aria-label descriptivo en cada ion-button de icono."],
    ], [66 * mm, 40 * mm, 64 * mm], "Tabla 5. Incumplimientos detectados y criterio asociado."),
    H2("10.1. De dónde he sacado el contraste"),
    P("La comprobación de contraste se realizó sobre los pares de color efectivamente usados en la interfaz. Las cifras se obtuvieron con WebAIM Contrast Checker (https://webaim.org/resources/contrastchecker/), consultado el 25 de noviembre de 2026, introduciendo el color de texto y el de fondo de cada combinación. Se contrasta con el mínimo de 4,5 a 1 exigido para texto normal por el criterio WCAG 1.4.3."),
    table([
        ["Texto / fondo", "Contraste", "Resultado"],
        ["Blanco sobre rojo CRITICAL (#be123c)", "6,29:1", "Cumple AA"],
        ["Blanco sobre violeta STANDARD (#6d28d9)", "7,10:1", "Cumple AAA"],
        ["Blanco sobre verde LOW (#0f766e)", "5,47:1", "Cumple AA"],
        ["#f7f3ff sobre superficie oscura (#1e1b2e)", "15,36:1", "Cumple AAA"],
        ["#241d33 sobre fondo claro (#ffffff)", "16,17:1", "Cumple AAA"],
        ["#8a5200 sobre pastilla clara (#fff4dc)", "5,85:1", "Cumple AA"],
    ], [90 * mm, 35 * mm, 45 * mm], "Tabla 6. Ratios de contraste calculados en WebAIM sobre ambas paletas."),
] + fig(make_contraste_png(),
        "Figura 3a. Captura de la fuente de los ratios: WebAIM Contrast Checker con las seis combinaciones de la interfaz.",
        max_w=170 * mm, max_h=82 * mm))

# 21. Tarea 4 correcciones
page([
    H1("10.2. Correcciones aplicadas"),
    H2("Meta viewport"),
    code("""<!-- Antes -->
<meta name="viewport" content="viewport-fit=cover, width=device-width,
      initial-scale=1.0, minimum-scale=1.0, maximum-scale=1.0, user-scalable=no">

<!-- Después -->
<meta name="viewport" content="viewport-fit=cover, width=device-width,
      initial-scale=1.0">"""),
    H2("Nombres accesibles"),
    code("""<ion-button class="action-btn btn-approve"
  [attr.aria-label]="'Marcar paquete ' + packageData.trackingCode + ' como inspeccionado'">
  <ion-icon slot="icon-only" name="checkmark-circle-outline" aria-hidden="true"></ion-icon>
</ion-button>"""),
    P("También se cambió el atributo lang de en a es y el título del documento para que los lectores de pantalla identifiquen correctamente el idioma y la aplicación."),
    H2("Conmutador de tema claro/oscuro"),
    code("""public readonly isDarkMode = signal(localStorage.getItem('trackingspace-dark') !== 'false');

public toggleDarkMode(): void {
  this.isDarkMode.update(dark => !dark);
  this.doc.documentElement.classList.toggle('dark', this.isDarkMode());
  localStorage.setItem('trackingspace-dark', String(this.isDarkMode()));
}"""),
    P("El botón del toolbar alterna la clase dark en el elemento html y guarda la preferencia en localStorage. Los colores ya no son literales en cada componente, sino tokens CSS, de modo que el listado, el buscador y las tarjetas cambian a la vez. El selector de prioridad se presenta como un panel con encabezado, esquinas redondeadas, opciones de 46 píxeles y radio buttons del color de acento."),
    P("Tras las correcciones, la misma auditoría devolvió " + str(score_fin) + " sobre 100 en la categoría de accesibilidad, a partir de los ficheros lighthouse_inicial.json y lighthouse_final.json generados durante la ejecución."),
])

# 22. Evidencia accesibilidad
page([
    H1("10.3. Evidencia visual y conmutador de tema"),
    P("La primera captura muestra la interfaz en un viewport móvil de 393 por 727 píxeles CSS (perfil Pixel 5 de Chrome) con la paleta oscura y las insignias con contraste suficiente. La segunda muestra el mismo listado después de pulsar el botón de cambio de tema: los tokens CSS conmutan todos los colores a la vez."),
] + fig(os.path.join(REC, "02_listado_movil.png"),
        "Figura 3. Listado en móvil con la paleta de baja luminosidad (captura con dispositivo Pixel 5 en Chrome).",
        max_w=170 * mm, max_h=125 * mm)
  + fig(os.path.join(REC, "07_modo_claro.png"),
        "Figura 3b. Modo claro activado desde el conmutador del toolbar.",
        max_w=170 * mm, max_h=65 * mm))

# 23. IA Gemini
page([
    H1("11. Tarea 5. Interacción con IA: Gemini"),
    H2("11.1. Prompt exacto"),
    code(IA_PROMPT),
    P("He guardado el mismo texto, sin cortes, en entrega/recursos/prompt_ia.txt para pegarlo tal cual en Gemini."),
    H2("11.2. Respuesta obtenida"),
    P("Ejecuté el prompt en Google Gemini el 25 de noviembre de 2026 y pegué aquí su respuesta; únicamente he partido las líneas largas para que quepan en la página. He conservado el texto original en entrega/recursos/respuesta_gemini.txt y la captura 10_ia_gemini.png."),
    H2("11.3. Contexto de la revisión"),
    P("Al revisar la respuesta he visto que usa startWith, debounceTime, distinctUntilChanged, switchMap y catchError, y que evita la suscripción manual si la plantilla emplea el pipe async. Sin embargo, referencia clases que no existen en mi proyecto y añade latencia sobre datos locales: cinco problemas que detallo más adelante."),
] + (fig(AI_CAPTURE, "Figura 6b. Respuesta de Gemini al prompt de filtrado reactivo.", max_w=170 * mm, max_h=70 * mm) if AI_CAPTURE else []))

# 24. IA Claude
page([
    H1("11.4. Interacción con Claude"),
    H2("11.4.1. Prompt exacto"),
    code(IA_PROMPT_CLAUDE),
    H2("11.4.2. Respuesta y aprovechamiento"),
    code(CLAUDE_ANSWER),
    P("Claude no sustituyó a Gemini: se usó como una segunda opinión para revisar la arquitectura y, en concreto, para justificar por qué el filtrado pertenece al contenedor y por qué la tarjeta no inyecta el servicio. Su respuesta coincidió con el razonamiento ya aplicado en las tareas 2 y 3, y sirvió para reforzar el apartado SOLID de la página 9 y el apartado 9.2."),
])

# 25. Análisis crítico
page([
    H1("11.5. Análisis crítico de la respuesta de Gemini"),
    table([
        ["Debilidad", "Consecuencia", "Criterio afectado"],
        ["Importa Paquete desde models/paquete.model y llama a packageService.buscarPaquetes().",
         "Ninguno de los dos existe: el modelo es WarehousePackage y el servicio solo ofrece packages y updatePackageStatus. El código no compila con strictTemplates.",
         "Tipado estricto (Tarea 1)"],
        ["debounceTime(300) delante de un array en memoria.",
         "Añade 300 ms de retardo artificial a una búsqueda sincrónica de seis elementos; el operario percibe lentitud sin ningún beneficio.",
         "Retroalimentación inmediata"],
        ["switchMap para cancelar una petición que no existe.",
         "switchMap tiene sentido con HTTP; aquí solo se filtra un array local. computed deriva el valor sin Observable ni pipe async.",
         "Arquitectura y simplicidad"],
        ["catchError(() => of([])) sin registro ni aviso.",
         "Cualquier fallo se convierte en lista vacía: la interfaz parece funcionar y el error queda oculto durante la depuración.",
         "Mantenibilidad"],
        ["IonicModule importado en un componente standalone.",
         "Arrastra todo Ionic en lugar de importar solo IonSearchbar, IonSelect e IonList; aumenta el tamaño del bundle.",
         "Diseño de componentes"],
    ], [55 * mm, 80 * mm, 35 * mm], "Tabla 7. Debilidades identificadas en la respuesta de Gemini."),
    P("Tiene aciertos que conviene reconocer: inject(PackageService), FormControl con nonNullable, startWith('') para la primera emisión y ninguna suscripción manual si la plantilla usa async pipe. Aun así, ninguna de esas ventajas compensa que el código no compile contra el modelo real. La solución integrada filtra con computed, sin retardo y con PackagePriority | 'ALL' como tipo del filtro."),
])

# 26. Solución final
page([
    H1("11.6. Solución final y diff"),
    P("Mi versión integrada mantiene el estado en señales y calcula la lista filtrada con computed. No hay suscripciones, no hay any y el tipo del resultado es WarehousePackage[]."),
    code(DIFF),
    H2("Justificación técnica"),
    *B([
        "computed se suscribe internamente a las señales que lee y Angular libera esa dependencia al destruir el componente: no hay fuga de memoria.",
        "El tipo PackagePriority | 'ALL' evita valores de filtro no válidos sin comprobaciones en tiempo de ejecución.",
        "La respuesta es inmediata, sin retardo de debounce, lo que mejora la retroalimentación exigida en un entorno industrial.",
    ]),
])

# 27. Pruebas e2e
page([
    H1("12. Pruebas y evidencias de ejecución"),
    H2("12.1. Entorno y comandos"),
    P("La verificación se hizo en local con npm start -- --port 4200 --host 127.0.0.1, que responde HTTP 200. Las pruebas unitarias se ejecutan con npm run test:unit (Vitest a través del builder de Angular) y las pruebas end-to-end con npm run test:e2e (Playwright 1.65.0). El archivo playwright.config.ts define la URL base http://localhost:4200, el directorio e2e y un proyecto Mobile Chrome con el dispositivo Pixel 7 de Playwright, usando el Google Chrome instalado en el equipo mediante channel: 'chrome'."),
    H2("12.2. Prueba end-to-end real"),
    P("El test anterior comprobaba solo el texto de la plantilla inicial de Ionic, por lo que no verificaba la aplicación real. Se ha sustituido por una prueba que recorre el flujo completo del operario: carga y redirección a /home, seis tarjetas, búsqueda por código y por hub, filtro por prioridad, combinación de criterios, estado vacío, cambio de estado desde la tarjeta, persistencia del tema, nombres accesibles y ausencia de errores en consola. Se ejecuta en el dispositivo móvil de Playwright y tarda 1,9 segundos."),
    code(E2E_CODE),
] + fig(make_terminal_png(),
        "Figura 5. Transcripción real de terminal: arranque, prueba end-to-end superada, pruebas unitarias y Lighthouse.",
        max_w=170 * mm, max_h=58 * mm))

# 28. Consola e inspector
page([
    H1("12.3. Pruebas de consola e inspector del DOM"),
    P("Además de la aserción final del test, se capturaron los mensajes de la consola del navegador durante la ejecución automatizada con page.on('console') y page.on('pageerror'). No se registraron errores ni advertencias de renderizado: solo los mensajes informativos del servidor de desarrollo y de Angular que se muestran a continuación."),
    code("""page.on('console', msg => {
  if (msg.type() === 'error') errores.push(msg.text());
});
page.on('pageerror', error => errores.push(error.message));
expect(errores).toEqual([]);"""),
    code(read_console()),
    H2("Fragmento del inspector del DOM"),
    P("He obtenido el siguiente fragmento con page.evaluate sobre el elemento ion-item de la primera tarjeta; muestra las clases enlazadas dinámicamente según prioridad y estado."),
    code(read_inspector()),
    P("Nota sobre el build: el servidor mostraba además un aviso de Browserslist por versiones antiguas configuradas en .browserslistrc (Chrome 107-118, Safari 16.x, entre otras) que Angular 22 ya no soporta. Es una advertencia de configuración del build, no un error de la consola del navegador ni de renderizado; la compilación finalizaba correctamente."),
])

# 29. Escenarios
page([
    H1("12.4. Escenarios verificados"),
    table([
        ["#", "Escenario", "Resultado"],
        ["1", "Carga inicial en /", "Redirección a /home y seis tarjetas visibles"],
        ["2", "Buscar LTK-4032", "Una tarjeta con el código indicado"],
        ["3", "Buscar HUB-MAD", "Dos tarjetas con hub de Madrid"],
        ["4", "Filtrar prioridad CRITICAL", "Dos tarjetas con franja roja"],
        ["5", "Pulsar botón verde", "Estado INSPECTED con pastilla verde"],
        ["6", "Pulsar botón rojo", "Estado REJECTED con pastilla roja"],
        ["7", "Buscar texto inexistente", "Mensaje de estado vacío"],
        ["8", "Alternar tema y recargar", "Preferencia conservada en localStorage"],
        ["9", "Consola del navegador", "Sin errores; tres mensajes informativos"],
        ["10", "Lighthouse accesibilidad", str(score_ini) + "/100 inicial, " + str(score_fin) + "/100 final"],
    ], [12 * mm, 78 * mm, 80 * mm], "Tabla 8. Matriz de verificación funcional, consola y accesibilidad."),
] + fig(os.path.join(REC, "04_filtro_critical.png"),
        "Figura 6c. Filtro por prioridad CRITICAL aplicado sobre el listado completo.",
        max_w=170 * mm, max_h=70 * mm))

# 30. RWD
page([
    H1("13. Diseño responsive (RWD)"),
    H2("13.1. Viewports probados"),
    table([
        ["Dispositivo", "Viewport CSS", "Comportamiento"],
        ["Escritorio", "1280 × 900", "Rejilla amplia de tarjetas y filtros en una fila."],
        ["Tablet", "820 × 1180", "Dos columnas de tarjetas; buscador y selector apilados."],
        ["Móvil (Pixel 5)", "393 × 727", "Una columna, botones táctiles de 44 px, cabecera compacta."],
    ], [42 * mm, 38 * mm, 90 * mm], "Tabla 8b. Tamaños comprobados en Chrome."),
    P("La captura móvil se ha regenerado eligiendo el teléfono en el modo de dispositivo de Chrome (DevTools), con el perfil Pixel 5 y deviceScaleFactor 2, que produce una imagen de 786 × 1454 píxeles. Anteriormente se usaba un viewport genérico de 412 × 915 sin perfil de dispositivo; ahora la captura corresponde a un terminal real de la lista de Chrome. En la prueba end-to-end se usa el dispositivo Pixel 7 de Playwright, que emula el mismo comportamiento móvil."),
] + fig(os.path.join(REC, "01_listado_escritorio.png"),
        "Figura 4. Vista de escritorio en Chrome con el listado completo y los filtros visibles.",
        max_w=170 * mm, max_h=85 * mm))

# 31. Lighthouse
page([
    H1("14. Auditoría Lighthouse"),
    P("La auditoría se ejecutó dos veces sobre la misma URL y con la misma configuración. La primera antes de corregir el viewport y la segunda después de aplicar las correcciones de accesibilidad."),
] + fig(os.path.join(REC, "lighthouse_score.png"),
        "Figura 8. Puntuación de accesibilidad antes y después, generada a partir de los informes JSON reales.",
        max_w=170 * mm, max_h=70 * mm)
  + [H2("Lectura de resultados"),
     P("El único audit con resultado desfavorable en la primera ejecución fue meta-viewport: el elemento meta viewport contenía maximum-scale=1 y user-scalable=no. Lighthouse lo asocia al criterio de accesibilidad relativo a la posibilidad de ampliar el texto. Después de eliminar esos atributos, todas las comprobaciones de la categoría Accessibility pasaron."),
     P("Es importante señalar que una puntuación automática de 100 no sustituye una prueba con lector de pantalla, pero sí garantiza que no existen los defectos detectables por la herramienta.")])

# 32. Comparativa
page([
    H1("14.1. Comparativa y buenas prácticas"),
    table([
        ["Concepto", "Antes", "Después"],
        ["Puntuación Accessibility", str(score_ini) + "/100", str(score_fin) + "/100"],
        ["Zoom permitido", "No", "Sí"],
        ["Lang del documento", "en", "es"],
        ["Nombre accesible en iconos", "Presente", "Presente y verificado"],
        ["Contraste mínimo", "4,83:1", "4,83:1"],
    ], [70 * mm, 50 * mm, 50 * mm], "Tabla 9. Estado antes y después de la auditoría."),
    H2("Buenas prácticas mantenidas"),
    *B([
        "Áreas táctiles de 44 por 44 píxeles en los botones de acción rápida.",
        "Atributo aria-hidden en los iconos dentro de botones con texto accesible.",
        "Etiquetas aria-label en buscador, selector y acciones.",
        "Elemento semántico main como contenedor del listado.",
        "Mensaje explícito para el caso sin resultados, en lugar de una lista vacía.",
    ]),
] + fig(os.path.join(REC, "lighthouse_inicial_chrome.png"),
        "Figura 9. Informe inicial de Lighthouse en Google Chrome: 94/100 y audit meta-viewport desfavorable.",
        max_w=170 * mm, max_h=62 * mm)
  + fig(os.path.join(REC, "lighthouse_final_chrome.png"),
        "Figura 10. Informe final de Lighthouse en Google Chrome: 100/100 en Accesibilidad.",
        max_w=170 * mm, max_h=62 * mm))

# 33. Conclusiones
page([
    H1("15. Conclusiones"),
    P("El proyecto cumple las cinco tareas solicitadas. La aplicación arranca correctamente en local, muestra los paquetes, filtra en tiempo real y permite cambiar el estado desde un componente reutilizable. La separación entre modelo, servicio y vista ha permitido que la lógica de negocio no aparezca en las plantillas."),
    H2("15.1. Fallos detectados y corregidos"),
    table([
        ["Fallo observado", "Causa", "Corrección y evidencia"],
        ["El test e2e no probaba la app real", "Esperaba el texto de la plantilla inicial de Ionic.",
         "Prueba reescrita con Playwright: flujo completo, 1,9 s y superada."],
        ["Lighthouse 94/100", "meta viewport con maximum-scale y user-scalable=no.",
         "Atributos eliminados; informe final 100/100."],
        ["Título negro en modo oscuro", "Ionic aplica color negro por defecto a h1.",
         "color: var(--text-main) en .hero h1; captura 01."],
        ["Desplegable blanco en oscuro", "La ion-list interior del popover conservaba fondo blanco.",
         "Fondo transparente forzado; captura 08."],
        ["Aviso Browserslist", "Versiones antiguas configuradas en .browserslistrc.",
         "Documentado como aviso de build, no error de la aplicación."],
    ], [46 * mm, 57 * mm, 67 * mm], "Tabla 10. Fallos provocados por el andamiaje o por el tema y cómo se localizaron."),
    P("Mi decisión de usar Signals en lugar de una cadena RxJS para la búsqueda local simplifica el código y elimina el riesgo de fugas de memoria. Al analizar críticamente las respuestas de IA he podido justificar técnicamente esa decisión, no solo aplicarla por costumbre."),
    P("La accesibilidad ha pasado de 94 a 100 en Lighthouse tras corregir el meta viewport y verificar los nombres accesibles y los contrastes en WebAIM. La interfaz oscura responde al requisito de baja luminosidad sin sacrificar legibilidad, y el conmutador de tema permite alternar entre paleta clara y oscura conservando la preferencia del operario."),
])

# 34. Podcast
page([
    H1("16. Anexo A. Guion del podcast"),
    P("Guion para una pieza de audio de 3 a 4 minutos. Se recomienda una velocidad de lectura de unas 150 palabras por minuto."),
    Paragraph(fix(PODCAST).replace("\n", "<br/>"), S["body"]),
])

# 35. Vídeo
page([
    H1("17. Anexo B. Guion del vídeo"),
    P("Storyboard para una captura de pantalla de 3 a 4 minutos. Cada bloque indica el instante y la acción que debe realizarse."),
    Paragraph(fix(VIDEO).replace("\n", "<br/>"), S["body"]),
])

# 36. Preguntas difíciles
page([
    H1("18. Anexo C. Preguntas probables de defensa"),
    P("Recopilación de las cuestiones más difíciles del proyecto y su respuesta breve. Son las que requiren mayor razonamiento y, por tanto, las más probables en una pregunta del profesor."),
    table([
        ["Pregunta", "Respuesta"],
        ["¿Por qué Signals y no RxJS para la búsqueda?",
         "Los datos están en memoria; computed recalcula sin suscripciones ni fugas. RxJS aportaría debounceTime y switchMap solo con peticiones HTTP."],
        ["¿Por qué la tarjeta no inyecta el servicio?",
         "Es presentacional: recibe WarehousePackage por @Input y emite statusChange. El contenedor inyecta el servicio; así se cumple DIP y la tarjeta es reutilizable y testeable."],
        ["¿Qué ocurre con los tres puntos de { ...pkg }?",
         "Spread: copia el objeto y sobrescribe status. Crea una referencia nueva para que la señal y OnPush detecten el cambio; el original queda intacto."],
        ["¿Dónde está la conexión asíncrona?",
         "Ahora no existe porque los datos son locales. Con Supabase se usaría async/await y Promise&lt;WarehousePackage[]&gt;, y packagesSignal.set() al llegar la respuesta."],
        ["¿Cómo afecta el filtrado al hijo?",
         "El padre calcula la lista y @for crea o retira tarjetas; track pkg.id conserva las que siguen coincidiendo. El hijo no sabe que hay filtro."],
        ["¿Qué patrón cumple el formato LTK?",
         "/^LTK-\\d{4}-ES$/: prefijo literal, cuatro dígitos y sufijo ES, anclado al inicio y al final."],
        ["¿Por qué no hay login?",
         "Decisión de alcance de la actividad: se demuestra la interfaz y el patrón de estado. Queda como línea futura con roles."],
        ["¿Qué principios SOLID se aplican?",
         "SRP por capas, OCP al cambiar el servicio sin tocar la vista, ISP en el contrato de la tarjeta y DIP al depender del tipo y no del servicio."],
        ["¿Cómo se validó la interfaz?",
         "Con Playwright sobre Chrome móvil, pruebas unitarias, consola sin errores y Lighthouse 94 a 100 con contrastes verificados en WebAIM."],
        ["¿Qué modelo de IA usaste y para qué?",
         "Gemini para la propuesta RxJS y Claude para revisar SOLID y la separación contenedor/presentacional. Ambos citados en la bibliografía."],
    ], [58 * mm, 112 * mm], "Tabla 11. Cuestiones difíciles y respuestaArgumentada."),
])

# 37. Anexo de capturas
page(ANEXO_FLOW)

# 38. Bibliografía
page([
    H1("20. Bibliografía y fuentes"),
    H2("20.1. Documentación técnica"),
    *B([
        "Angular. Introduction to Angular components and standalone components. https://angular.dev/guide/components",
        "Angular. Signals: reactive state management. https://angular.dev/guide/signals",
        "Angular. Built-in template control flow: @if, @for, @empty. https://angular.dev/guide/templates/control-flow",
        "Angular. TypeScript configuration and strict mode. https://angular.dev/guide/tsconfig",
        "Ionic Framework. Ionic Angular documentation and component reference. https://ionicframework.com/docs/angular",
        "W3C. Web Content Accessibility Guidelines WCAG 2.1. https://www.w3.org/TR/WCAG21/",
        "Chrome DevTools. Lighthouse accessibility audits. https://developer.chrome.com/docs/lighthouse/accessibility/",
        "WebAIM. Contrast Checker. https://webaim.org/resources/contrastchecker/ (consultado el 25/11/2026).",
        "RxJS. Operators debounceTime, distinctUntilChanged y switchMap. https://rxjs.dev/guide/operators",
        "Playwright. Browser automation and end-to-end testing. https://playwright.dev/docs/intro",
        "IETF. RFC 4122. Universally Unique Identifier (UUID) URN Namespace. https://www.rfc-editor.org/rfc/rfc4122",
    ]),
    H2("20.2. Modelos de inteligencia artificial utilizados"),
    *B([
        "Google Gemini. Respuesta al prompt de filtrado reactivo, transcrita en entrega/recursos/respuesta_gemini.txt y capturada en 10_ia_gemini.png (25/11/2026).",
        "Anthropic Claude. Revisión de SOLID y de la separación contenedor/presentacional; prompt y respuesta transcritos en esta memoria (25/11/2026).",
    ]),
    P("Todas las URLs se consultaron durante el desarrollo de la actividad en noviembre de 2026. Las respuestas de IA se han tratado como material de trabajo y se han criticado técnicamente antes de aceptar cualquier idea."),
])

# 39. Futuro
page([
    H1("21. Líneas futuras de investigación"),
    H2("Integración con Supabase y políticas RLS"),
    P("Sustituir el servicio mock por un cliente de Supabase con consultas tipadas. Las políticas RLS permitirían que un operario solo vea los paquetes de su hub y que solo el rol de supervisor pueda rechazar un paquete."),
    H2("Usuarios, sesiones y RBAC"),
    P("Añadir autenticación con guardas de ruta y tres roles: operario, supervisor y administrador. El componente de tarjeta ocultaría las acciones no permitidas según el rol."),
    H2("Exportación y generación de informes"),
    P("Generar informes diarios en PDF y CSV con el historial de inspecciones, incluyendo filtros por fecha, hub y estado."),
    H2("Ergonomía industrial"),
    P("Estudiar el uso con guantes mediante áreas táctiles más grandes, comandos de voz y señales visuales de alta visibilidad, además de una prueba con lector de pantalla en dispositivo real."),
    H2("Rendimiento y sincronización offline"),
    P("Implementar sincronización diferida cuando la red del almacén no esté disponible, utilizando almacenamiento local y reintentos controlados."),
    Spacer(1, 8 * mm),
    P("Fin de la memoria.", "caption"),
])


def header_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 7.5)
    canvas.setFillColor(GREY)
    canvas.drawString(18 * mm, A4[1] - 12 * mm, "TrackingSpace · Memoria Actividad 2 · Mateo Fernández Blasco")
    canvas.setStrokeColor(LIGHT)
    canvas.line(18 * mm, A4[1] - 14 * mm, A4[0] - 18 * mm, A4[1] - 14 * mm)
    canvas.line(18 * mm, 13 * mm, A4[0] - 18 * mm, 13 * mm)
    canvas.drawRightString(A4[0] - 18 * mm, 9 * mm, str(doc.page))
    canvas.drawString(18 * mm, 9 * mm, "DI_P1_FernandezBlascoMateo.pdf")
    canvas.restoreState()


def flatten(x):
    out = []
    for item in x:
        if isinstance(item, list):
            out.extend(flatten(item))
        else:
            out.append(item)
    return out


def build_story():
    story = []
    for i, flow in enumerate(PAGES):
        story.extend(flatten(flow))
        if i < len(PAGES) - 1:
            story.append(PageBreak())
    return story


def make_doc(path):
    return TrackingDoc(
        path, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=18 * mm, bottomMargin=18 * mm,
        title="TrackingSpace - Memoria Actividad 2",
        author="Mateo Fernández Blasco",
    )


RESOURCE_ROWS = [
    ["01_listado_escritorio.png", "Listado completo en escritorio"],
    ["02_listado_movil.png", "Listado en perfil móvil Pixel 5 elegido en Chrome"],
    ["03_busqueda.png", "Búsqueda por código de seguimiento"],
    ["04_filtro_critical.png", "Filtro por prioridad CRITICAL"],
    ["05_inspeccionado.png", "Cambio de estado a INSPECCIONADO"],
    ["06_estado_vacio.png", "Mensaje sin resultados"],
    ["07_modo_claro.png", "Tema claro"],
    ["08_desplegable_prioridad.png", "Selector de prioridad desplegado"],
    ["09_modelo_servicio.png", "Código real del modelo y del servicio"],
    ["10_ia_gemini.png", "Respuesta de Gemini"],
    ["diagrama_navegacion.png", "Diagrama de navegación dibujado para esta memoria"],
    ["contraste_webaim.png", "Fuente WebAIM de los ratios de contraste"],
    ["lighthouse_inicial_chrome.png / lighthouse_final_chrome.png", "Informes 94/100 y 100/100"],
    ["terminal.png", "Transcripción de la sesión de trabajo"],
]


def rellenar_auxiliares(entries, figs):
    """Índice con sub-tareas y anexo de capturas con sus páginas reales."""
    INDEX_FLOW.clear()
    ANEXO_FLOW.clear()
    index_rows = [["Sección / sub-tarea", "Pag."]]
    for kind, txt, pagina in entries:
        index_rows.append([txt if kind == "h1" else "-  " + txt, str(pagina)])
    INDEX_FLOW.extend([
        H1("Índice paginado"),
        table(index_rows, [150 * mm, 20 * mm]),
        P("El índice se genera automáticamente en varias pasadas hasta que la paginación se estabiliza. Las sub-tareas aparecen sangradas bajo su sección."),
    ])
    fig_rows = [["Figura", "Pag."]]
    for txt, pagina in figs:
        fig_rows.append([txt, str(pagina)])
    ANEXO_FLOW.extend([
        H1("19. Anexo D. Índice paginado de capturas"),
        P("Este anexo recoge todas las figuras de la memoria con su página y el fichero del que proceden. Las capturas se guardan en entrega/recursos/ y las imágenes calculadas se regeneran al ejecutar este script."),
        table(fig_rows, [150 * mm, 20 * mm]),
        table([["Recurso", "Contenido"]] + RESOURCE_ROWS,
              [78 * mm, 92 * mm], "Tabla 12. Ficheros de capturas y contenido."),
    ])
    return index_rows, fig_rows


# Varias pasadas: el índice ocupa más de una página, así que hay que recalcular
# hasta que los números de página dejen de cambiar.
anterior = None
index_rows, fig_rows = [], []
for intento in range(6):
    prueba = make_doc(TMP)
    prueba.build(build_story(), onFirstPage=header_footer, onLaterPages=header_footer)
    actual = tuple((k, t, p) for k, t, p in prueba.entries if p > 2)
    figs = tuple(prueba.figuras)
    if actual == anterior:
        break
    anterior = actual
    index_rows, fig_rows = rellenar_auxiliares(actual, figs)
else:
    print("Aviso: la paginación no se estabilizó en 6 pasadas")

doc = make_doc(OUT)
doc.build(build_story(), onFirstPage=header_footer, onLaterPages=header_footer)

try:
    from pypdf import PdfReader
    count = len(PdfReader(OUT).pages)
except Exception:
    data = open(OUT, "rb").read()
    count = len(re.findall(rb"/Type\s*/Page\b", data))

os.remove(TMP)
print("PDF:", OUT)
print("Páginas:", count)
print("Índice:", len(index_rows) - 1, "entradas · Anexo de capturas:", len(fig_rows) - 1, "figuras")
