"""
DocVerify — Generador de informe PDF profesional
Usa ReportLab (sin dependencias de sistema).
"""
from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    BaseDocTemplate, PageTemplate, Frame,
    Paragraph, Spacer, Table, TableStyle, Flowable,
    KeepTogether,
)

# ── Colores (mapeados desde las variables CSS OKLCH de DocVerify) ──────────

C_BG         = HexColor('#0d1020')
C_SURFACE    = HexColor('#141828')
C_SURFACE2   = HexColor('#1c2238')
C_BORDER     = HexColor('#252b42')
C_ACCENT     = HexColor('#3b7fe8')
C_FG         = HexColor('#e8eaf4')
C_FG2        = HexColor('#b0b5cc')
C_MUTED      = HexColor('#687090')
C_SUCCESS    = HexColor('#22c55e')
C_WARNING    = HexColor('#f59e0b')
C_DANGER     = HexColor('#ef4444')
C_SUCCESS_BG = HexColor('#0f2a18')
C_WARNING_BG = HexColor('#2a1e08')
C_DANGER_BG  = HexColor('#2a0e0e')
C_ACCENT_BG  = HexColor('#0e1e3a')

# ── Dimensiones ────────────────────────────────────────────────────────────

PW, PH    = A4                  # 595 × 842 pt
MARGIN    = 1.8 * cm
HEADER_H  = 1.75 * cm
FOOTER_H  = 1.1 * cm
CW        = PW - 2 * MARGIN    # ancho útil de contenido

# ── Estilos de párrafo ─────────────────────────────────────────────────────

def _ps(name='_', **kw):
    defaults = dict(fontName='Helvetica', fontSize=10, textColor=C_FG2,
                    leading=15, spaceBefore=0, spaceAfter=0)
    defaults.update(kw)
    return ParagraphStyle(name, **defaults)

P_H1    = _ps('h1', fontName='Helvetica-Bold', fontSize=17, textColor=C_FG,
               leading=22, spaceBefore=6, spaceAfter=4)
P_H2    = _ps('h2', fontName='Helvetica-Bold', fontSize=12, textColor=C_FG,
               leading=18, spaceBefore=14, spaceAfter=6)
P_BODY  = _ps('body', fontSize=10, textColor=C_FG2, leading=16)
P_SMALL = _ps('small', fontSize=8.5, textColor=C_MUTED, leading=13)
P_MONO  = _ps('mono', fontName='Courier', fontSize=9, textColor=C_FG2, leading=14)

# ── Flowable: tarjeta de score ─────────────────────────────────────────────

class ScoreCard(Flowable):
    """Dibuja la tarjeta grande de score usando canvas directo."""

    HEIGHT = 2.9 * cm

    def __init__(self, score: int):
        super().__init__()
        self.score = score
        self.width  = CW
        self.height = self.HEIGHT

    @property
    def _score_meta(self):
        s = self.score
        if s >= 80:
            return C_SUCCESS, C_SUCCESS_BG, 'Confiable'
        if s >= 60:
            return C_WARNING, C_WARNING_BG, 'Revision recomendada'
        return C_DANGER, C_DANGER_BG, 'No confiable'

    def draw(self):
        c   = self.canv
        col, bg, label = self._score_meta
        w, h = self.width, self.height

        # Fondo de la tarjeta
        c.setFillColor(C_SURFACE)
        c.roundRect(0, 0, w, h, 8, fill=1, stroke=0)

        # Borde izquierdo de color
        c.setFillColor(col)
        c.rect(0, 0, 4, h, fill=1, stroke=0)

        # Número grande del score
        num_x = 1.4 * cm
        num_y = 0.45 * cm
        c.setFillColor(col)
        c.setFont('Helvetica-Bold', 46)
        c.drawString(num_x, num_y, str(self.score))

        # "/100" junto al número
        num_w = len(str(self.score)) * 27
        c.setFillColor(C_MUTED)
        c.setFont('Helvetica', 14)
        c.drawString(num_x + num_w + 4, num_y + 6, '/100')

        # Badge de texto (label)
        badge_w = len(label) * 6.5 + 18
        badge_x = num_x
        badge_y = num_y + 1.75 * cm
        c.setFillColor(bg)
        c.roundRect(badge_x, badge_y, badge_w, 17, 4, fill=1, stroke=0)
        c.setFillColor(col)
        c.setFont('Helvetica-Bold', 8.5)
        c.drawString(badge_x + 9, badge_y + 4.5, label)

        # ── Barra de progreso (lado derecho) ──
        bar_x = CW * 0.46
        bar_y = h / 2 - 3
        bar_w = CW * 0.50
        bar_h = 7

        # Etiqueta "Score de autenticidad"
        c.setFillColor(C_MUTED)
        c.setFont('Helvetica', 8)
        c.drawString(bar_x, bar_y + bar_h + 7, 'Score de autenticidad')

        # Porcentaje a la derecha
        c.setFillColor(col)
        c.setFont('Helvetica-Bold', 11)
        c.drawRightString(bar_x + bar_w, bar_y + bar_h + 6, f'{self.score}%')

        # Fondo de la barra
        c.setFillColor(C_BORDER)
        c.roundRect(bar_x, bar_y, bar_w, bar_h, 3, fill=1, stroke=0)

        # Relleno de la barra
        fill_w = max(bar_h, bar_w * self.score / 100)  # mínimo redondeado
        c.setFillColor(col)
        c.roundRect(bar_x, bar_y, fill_w, bar_h, 3, fill=1, stroke=0)

        # Descripción de nivel bajo la barra
        if self.score >= 80:
            desc = 'El documento no presenta anomalias detectables.'
        elif self.score >= 60:
            desc = 'Se detectaron inconsistencias que merecen revision.'
        else:
            desc = 'Indicios significativos de posible manipulacion.'
        c.setFillColor(C_MUTED)
        c.setFont('Helvetica', 8)
        c.drawString(bar_x, bar_y - 12, desc)


# ── Flowable: línea separadora ─────────────────────────────────────────────

class HLine(Flowable):
    def __init__(self, color=C_BORDER, thickness=0.5, space_before=6, space_after=6):
        super().__init__()
        self.width         = CW
        self.height        = thickness + space_before + space_after
        self._color        = color
        self._thickness    = thickness
        self._space_before = space_before
        self._space_after  = space_after

    def draw(self):
        c = self.canv
        c.setStrokeColor(self._color)
        c.setLineWidth(self._thickness)
        c.line(0, self._space_after, self.width, self._space_after)


# ── Helpers de tabla ───────────────────────────────────────────────────────

def _alert_table(items, text_color, bg_color):
    """Una tabla por sección de alertas (críticas, advertencias, ok)."""
    rows = []
    for item in items:
        rows.append([
            Paragraph(f'<b>{item.get("label", "")}</b>',
                      _ps(fontName='Helvetica-Bold', fontSize=9,
                          textColor=text_color, leading=14)),
            Paragraph(item.get('desc', item.get('label', '')),
                      _ps(fontSize=9, textColor=C_FG2, leading=14)),
        ])
    tbl = Table(rows, colWidths=[CW * 0.33, CW * 0.67])
    tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), bg_color),
        ('LEFTPADDING',   (0, 0), (-1, -1), 10),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 10),
        ('TOPPADDING',    (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('LINEBELOW',     (0, 0), (-1, -2), 0.4, C_BORDER),
        ('LINEAFTER',     (0, 0), (0, -1),  0.4, C_BORDER),
    ]))
    return tbl


def _meta_table(meta_list):
    rows = []
    for m in meta_list:
        rows.append([
            Paragraph(str(m.get('k', '')),
                      _ps(fontName='Helvetica-Bold', fontSize=9,
                          textColor=C_FG2, leading=14)),
            Paragraph(str(m.get('v', '')),
                      _ps(fontSize=9, textColor=C_FG, leading=14)),
        ])
    tbl = Table(rows, colWidths=[CW * 0.38, CW * 0.62])
    tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), C_SURFACE),
        ('BACKGROUND',    (0, 0), (0, -1),  C_SURFACE2),
        ('LEFTPADDING',   (0, 0), (-1, -1), 10),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 10),
        ('TOPPADDING',    (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('LINEBELOW',     (0, 0), (-1, -2), 0.4, C_BORDER),
    ]))
    return tbl


def _box_paragraph(text: str, p_style) -> Table:
    """Envuelve un Paragraph en una Table de una celda para darle fondo."""
    tbl = Table([[Paragraph(text, p_style)]], colWidths=[CW])
    tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), C_SURFACE2),
        ('LEFTPADDING',   (0, 0), (-1, -1), 14),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 14),
        ('TOPPADDING',    (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
    ]))
    return tbl


# ── Header / Footer en cada página ─────────────────────────────────────────

def _make_page_fn(result: dict):
    fname   = result.get('filename', 'Documento')
    scanned = result.get('scanned', '')
    if len(fname) > 55:
        fname = fname[:52] + '...'

    def on_page(canvas, doc):
        canvas.saveState()

        # Fondo negro completo
        canvas.setFillColor(C_BG)
        canvas.rect(0, 0, PW, PH, fill=1, stroke=0)

        # ── Header ──
        canvas.setFillColor(C_SURFACE)
        canvas.rect(0, PH - HEADER_H, PW, HEADER_H, fill=1, stroke=0)

        # Línea de acento azul en la parte superior
        canvas.setFillColor(C_ACCENT)
        canvas.rect(0, PH - 2, PW, 2, fill=1, stroke=0)

        # Logo "DocVerify" (Doc en azul, Verify en blanco)
        logo_y = PH - HEADER_H + 0.42 * cm
        canvas.setFillColor(C_ACCENT)
        canvas.setFont('Helvetica-Bold', 13)
        canvas.drawString(MARGIN, logo_y, 'Doc')
        canvas.setFillColor(C_FG)
        canvas.drawString(MARGIN + 0.71 * cm, logo_y, 'Verify')

        # Nombre del archivo (centrado)
        canvas.setFillColor(C_FG2)
        canvas.setFont('Helvetica', 8.5)
        canvas.drawCentredString(PW / 2, logo_y + 1, fname)

        # Fecha (derecha)
        canvas.setFillColor(C_MUTED)
        canvas.setFont('Helvetica', 8)
        canvas.drawRightString(PW - MARGIN, logo_y + 1, scanned)

        # ── Footer ──
        canvas.setFillColor(C_SURFACE)
        canvas.rect(0, 0, PW, FOOTER_H, fill=1, stroke=0)

        # Línea separadora del footer
        canvas.setStrokeColor(C_BORDER)
        canvas.setLineWidth(0.4)
        canvas.line(0, FOOTER_H, PW, FOOTER_H)

        # Aviso legal (izquierda)
        canvas.setFillColor(C_MUTED)
        canvas.setFont('Helvetica', 6.5)
        canvas.drawString(
            MARGIN, FOOTER_H - 0.35 * cm,
            'Este analisis es orientativo y no tiene valor legal certificado. '
            'Para efectos legales recurra a un perito forense certificado.',
        )

        # Branding (centro)
        canvas.setFillColor(C_FG2)
        canvas.setFont('Helvetica', 7)
        canvas.drawCentredString(
            PW / 2, 0.22 * cm,
            'Generado por DocVerify  ·  docverify.cl  ·  Desarrollado por CristianDev',
        )

        # Número de página (derecha)
        canvas.setFillColor(C_FG2)
        canvas.setFont('Helvetica', 7.5)
        canvas.drawRightString(PW - MARGIN, FOOTER_H - 0.35 * cm, f'Pagina {doc.page}')

        canvas.restoreState()

    return on_page


# ── Resumen ejecutivo ──────────────────────────────────────────────────────

def _executive_summary(score: int, n_crit: int, n_warn: int, n_ok: int) -> str:
    if score >= 80:
        return (
            f'El documento <b>no presenta anomalias detectables</b> en sus metadatos. '
            f'Obtuvo un score de <b>{score}/100</b>, indicando alta probabilidad de autenticidad. '
            f'Se verificaron correctamente {n_ok} indicadores forenses.'
        )
    if score >= 60:
        total = n_crit + n_warn
        return (
            f'El documento presenta <b>{total} inconsistencia{"s" if total != 1 else ""}</b> '
            f'en sus metadatos que merecen atencion. Score: <b>{score}/100</b>. '
            f'Se recomienda revisar las alertas detalladas antes de usar el documento como prueba.'
        )
    return (
        f'El documento <b>presenta indicios significativos de posible manipulacion</b>. '
        f'Se detectaron <b>{n_crit} alerta{"s" if n_crit != 1 else ""} critica{"s" if n_crit != 1 else ""}</b> '
        f'y <b>{n_warn} advertencia{"s" if n_warn != 1 else ""}</b>. Score: <b>{score}/100</b>. '
        f'No se recomienda usar este documento sin una verificacion pericial adicional.'
    )


# ── Función pública ────────────────────────────────────────────────────────

def generate_pdf(result: dict) -> bytes:
    """
    Genera el informe PDF de DocVerify y retorna los bytes del PDF.
    """
    buffer = BytesIO()

    # Frame de contenido
    frame = Frame(
        MARGIN,
        FOOTER_H + 0.4 * cm,
        CW,
        PH - HEADER_H - FOOTER_H - 0.8 * cm,
        leftPadding=0, rightPadding=0,
        topPadding=0.4 * cm, bottomPadding=0,
    )

    doc = BaseDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=HEADER_H + 0.5 * cm,
        bottomMargin=FOOTER_H + 0.4 * cm,
    )
    template = PageTemplate(
        id='main',
        frames=[frame],
        onPage=_make_page_fn(result),
    )
    doc.addPageTemplates([template])

    score    = result.get('score', 0)
    critical = result.get('critical') or []
    warnings = result.get('warnings') or []
    ok       = result.get('ok') or []
    meta     = result.get('meta') or []
    ai       = result.get('ai_analysis')

    story = []

    # ── Nombre del documento ──
    story.append(Spacer(1, 0.1 * cm))
    story.append(Paragraph('Informe de verificacion forense', P_H1))
    story.append(Paragraph(
        f'{result.get("filename", "")}  &nbsp; '
        f'<font color="#{C_MUTED.hexval()}">'
        f'{result.get("filetype", "")}  &nbsp;  {result.get("filesize", "")}'
        f'</font>',
        _ps(fontSize=9, textColor=C_MUTED, leading=14, spaceAfter=8),
    ))
    story.append(HLine())
    story.append(Spacer(1, 0.3 * cm))

    # ── Score card ──
    story.append(ScoreCard(score))
    story.append(Spacer(1, 0.5 * cm))

    # ── Resumen ejecutivo ──
    story.append(Paragraph('Resumen ejecutivo', P_H2))
    story.append(_box_paragraph(
        _executive_summary(score, len(critical), len(warnings), len(ok)),
        _ps(fontSize=10, textColor=C_FG2, leading=17),
    ))
    story.append(Spacer(1, 0.3 * cm))

    # ── Alertas críticas ──
    if critical:
        story.append(HLine(C_DANGER, 1))
        story.append(Paragraph('Alertas criticas', _ps(
            fontName='Helvetica-Bold', fontSize=12,
            textColor=C_DANGER, leading=18, spaceBefore=4, spaceAfter=6,
        )))
        story.append(KeepTogether([
            _alert_table(critical, C_DANGER, C_DANGER_BG),
        ]))
        story.append(Spacer(1, 0.35 * cm))

    # ── Advertencias ──
    if warnings:
        story.append(HLine(C_WARNING, 1))
        story.append(Paragraph('Advertencias', _ps(
            fontName='Helvetica-Bold', fontSize=12,
            textColor=C_WARNING, leading=18, spaceBefore=4, spaceAfter=6,
        )))
        story.append(KeepTogether([
            _alert_table(warnings, C_WARNING, C_WARNING_BG),
        ]))
        story.append(Spacer(1, 0.35 * cm))

    # ── Verificaciones correctas ──
    if ok:
        story.append(HLine(C_SUCCESS, 1))
        story.append(Paragraph('Verificaciones correctas', _ps(
            fontName='Helvetica-Bold', fontSize=12,
            textColor=C_SUCCESS, leading=18, spaceBefore=4, spaceAfter=6,
        )))
        story.append(KeepTogether([
            _alert_table(ok, C_SUCCESS, C_SUCCESS_BG),
        ]))
        story.append(Spacer(1, 0.35 * cm))

    # ── Propiedades del documento ──
    if meta:
        story.append(HLine())
        story.append(Paragraph('Propiedades del documento', P_H2))
        story.append(_meta_table(meta))
        story.append(Spacer(1, 0.35 * cm))

    # ── Análisis de IA ──
    if ai:
        story.append(HLine(C_ACCENT, 1))
        story.append(Paragraph('Analisis de inteligencia artificial', _ps(
            fontName='Helvetica-Bold', fontSize=12,
            textColor=C_ACCENT, leading=18, spaceBefore=4, spaceAfter=6,
        )))

        fraud_color = ai.get('fraud_color', 'green')
        ai_col = C_SUCCESS if fraud_color == 'green' else (
            C_WARNING if fraud_color == 'yellow' else C_DANGER
        )
        ai_label = (
            'Sin indicios de fraude'      if fraud_color == 'green'  else
            'Indicios moderados de fraude' if fraud_color == 'yellow' else
            'Indicios significativos de fraude'
        )
        labels = ai.get('detected_labels') or []

        ai_rows: list[list] = [
            [
                Paragraph('Resultado', _ps(fontName='Helvetica-Bold', fontSize=9, textColor=C_FG2)),
                Paragraph(f'<b>{ai_label}</b>', _ps(fontName='Helvetica-Bold', fontSize=10, textColor=ai_col)),
            ],
            [
                Paragraph('Score IA', _ps(fontName='Helvetica-Bold', fontSize=9, textColor=C_FG2)),
                Paragraph(str(ai.get('fraud_score', '—')), _ps(fontSize=10, textColor=C_FG)),
            ],
        ]
        if labels:
            ai_rows.append([
                Paragraph('Indicadores detectados', _ps(fontName='Helvetica-Bold', fontSize=9, textColor=C_FG2)),
                Paragraph(', '.join(labels), _ps(fontSize=9, textColor=C_FG2, leading=14)),
            ])

        ai_tbl = Table(ai_rows, colWidths=[CW * 0.35, CW * 0.65])
        ai_tbl.setStyle(TableStyle([
            ('BACKGROUND',    (0, 0), (-1, -1), C_SURFACE),
            ('BACKGROUND',    (0, 0), (0, -1),  C_SURFACE2),
            ('LEFTPADDING',   (0, 0), (-1, -1), 12),
            ('RIGHTPADDING',  (0, 0), (-1, -1), 12),
            ('TOPPADDING',    (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
            ('LINEBELOW',     (0, 0), (-1, -2), 0.4, C_BORDER),
        ]))
        story.append(ai_tbl)

    doc.build(story)
    return buffer.getvalue()
