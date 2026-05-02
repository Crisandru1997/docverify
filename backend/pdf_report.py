"""
DocVerify — Informe PDF profesional.
Diseno limpio: fondo blanco, texto negro, colores solo en badges y titulos.
Requiere: reportlab>=4.0
"""
from io import BytesIO

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate, Frame, KeepTogether,
    PageBreak, PageTemplate, Paragraph, Spacer,
    Table, TableStyle,
)
from reportlab.platypus.flowables import Flowable

# ── Paleta de colores (fondo blanco) ──────────────────────────────────────────

C_WHITE     = HexColor('#ffffff')
C_BG        = HexColor('#f8fafc')   # fondo de tablas
C_SURFACE   = HexColor('#f1f5f9')   # filas alternas
C_BORDER    = HexColor('#e2e8f0')   # bordes
C_TEXT      = HexColor('#0f172a')   # texto principal
C_TEXT2     = HexColor('#334155')   # texto secundario
C_MUTED     = HexColor('#64748b')   # texto atenuado
C_ACCENT    = HexColor('#2563eb')   # azul DocVerify
C_ACCENT_L  = HexColor('#eff6ff')   # fondo azul suave
C_SUCCESS   = HexColor('#15803d')
C_SUCCESS_L = HexColor('#f0fdf4')
C_WARNING   = HexColor('#b45309')
C_WARNING_L = HexColor('#fffbeb')
C_DANGER    = HexColor('#b91c1c')
C_DANGER_L  = HexColor('#fef2f2')
C_DARK      = HexColor('#0f172a')   # header

# ── Dimensiones ────────────────────────────────────────────────────────────────

PW, PH  = A4                # 595 × 842 pt
MARGIN  = 1.8 * cm
HDR_H   = 1.6 * cm
FTR_H   = 1.0 * cm
CW      = PW - 2 * MARGIN  # ancho util de contenido


# ── Estilos de parrafo ─────────────────────────────────────────────────────────

def _ps(name='_', **kw):
    base = dict(fontName='Helvetica', fontSize=10, textColor=C_TEXT,
                leading=15, spaceBefore=0, spaceAfter=0)
    base.update(kw)
    return ParagraphStyle(name, **base)

P_H1   = _ps('h1', fontName='Helvetica-Bold', fontSize=18, textColor=C_TEXT,
              leading=24, spaceAfter=4)
P_H2   = _ps('h2', fontName='Helvetica-Bold', fontSize=13, textColor=C_TEXT,
              leading=19, spaceBefore=20, spaceAfter=8)
P_BODY = _ps('body',  fontSize=10, textColor=C_TEXT2, leading=16)
P_MUTE = _ps('mute',  fontSize=9,  textColor=C_MUTED, leading=14,
              spaceBefore=4, spaceAfter=4)


# ── Flowable: tarjeta de score ─────────────────────────────────────────────────

class ScoreCard(Flowable):
    HEIGHT = 2.8 * cm

    def __init__(self, score: int):
        super().__init__()
        self.score  = score
        self.width  = CW
        self.height = self.HEIGHT

    def _meta(self):
        s = self.score
        if s >= 75: return C_SUCCESS, C_SUCCESS_L, 'Confiable'
        if s >= 50: return C_WARNING, C_WARNING_L, 'Revision recomendada'
        return C_DANGER, C_DANGER_L, 'No confiable'

    def draw(self):
        cv = self.canv
        col, bg, label = self._meta()
        w, h = self.width, self.height

        # Fondo de tarjeta con borde
        cv.setFillColor(C_BG)
        cv.setStrokeColor(C_BORDER)
        cv.setLineWidth(0.8)
        cv.roundRect(0, 0, w, h, 6, fill=1, stroke=1)

        # Franja de color lateral
        cv.setFillColor(col)
        cv.roundRect(0, 0, 5, h, 3, fill=1, stroke=0)

        # Numero grande del score
        cv.setFillColor(col)
        cv.setFont('Helvetica-Bold', 46)
        cv.drawString(1.3*cm, 0.45*cm, str(self.score))

        # "/100" junto al numero
        offset_x = 1.3*cm + len(str(self.score)) * 27
        cv.setFillColor(C_MUTED)
        cv.setFont('Helvetica', 12)
        cv.drawString(offset_x + 2, 0.65*cm, '/100')

        # Badge de veredicto
        badge_w = len(label) * 6.5 + 22
        bx, by  = 1.3*cm, h - 1.1*cm
        cv.setFillColor(bg)
        cv.setStrokeColor(col)
        cv.setLineWidth(0.6)
        cv.roundRect(bx, by, badge_w, 17, 4, fill=1, stroke=1)
        cv.setFillColor(col)
        cv.setFont('Helvetica-Bold', 8)
        cv.drawString(bx + 11, by + 5, label)

        # Barra de progreso (lado derecho)
        bx2 = CW * 0.45
        by2 = h / 2 - 4
        bw  = CW * 0.50
        bh  = 8

        cv.setFillColor(C_MUTED)
        cv.setFont('Helvetica', 8)
        cv.drawString(bx2, by2 + bh + 9, 'Indice de confianza del documento')

        cv.setFillColor(col)
        cv.setFont('Helvetica-Bold', 11)
        cv.drawRightString(bx2 + bw, by2 + bh + 8, f'{self.score}%')

        cv.setFillColor(C_BORDER)
        cv.roundRect(bx2, by2, bw, bh, 3, fill=1, stroke=0)

        fill_w = max(bh, bw * self.score / 100)
        cv.setFillColor(col)
        cv.roundRect(bx2, by2, fill_w, bh, 3, fill=1, stroke=0)

        desc = (
            'No se detectaron anomalias significativas.'
            if self.score >= 75 else
            'Se detectaron inconsistencias que requieren revision.'
            if self.score >= 50 else
            'Indicios de posible manipulacion o alteracion.'
        )
        cv.setFillColor(C_MUTED)
        cv.setFont('Helvetica', 7.5)
        cv.drawString(bx2, by2 - 13, desc)


# ── Flowable: linea separadora ─────────────────────────────────────────────────

class HLine(Flowable):
    def __init__(self, color=C_BORDER, thickness=0.5, vspace=8):
        super().__init__()
        self.width  = CW
        self.height = thickness + vspace * 2
        self._col   = color
        self._thick = thickness
        self._vs    = vspace

    def draw(self):
        cv = self.canv
        cv.setStrokeColor(self._col)
        cv.setLineWidth(self._thick)
        cv.line(0, self._vs, self.width, self._vs)


# ── Constructores de tablas ────────────────────────────────────────────────────

def _sec_title(text: str, color=C_TEXT) -> Paragraph:
    return Paragraph(text, _ps(
        f'st{hash(text)&0xffff}',
        fontName='Helvetica-Bold', fontSize=13, textColor=color,
        leading=19, spaceBefore=18, spaceAfter=8,
    ))


def _empty(msg='No se detectaron hallazgos en esta seccion.') -> Paragraph:
    return Paragraph(msg, P_MUTE)


def _alert_table(items: list, txt_col, bg_col) -> Table:
    """Tabla de dos columnas para alertas / advertencias / verificaciones."""
    rows = []
    for it in items:
        label = it.get('label', '')
        desc  = it.get('desc', label)
        rows.append([
            Paragraph(f'<b>{label}</b>',
                      _ps(fontName='Helvetica-Bold', fontSize=9,
                          textColor=txt_col, leading=14)),
            Paragraph(desc, _ps(fontSize=9, textColor=C_TEXT2, leading=14)),
        ])
    tbl = Table(rows, colWidths=[CW * 0.34, CW * 0.66])
    tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), bg_col),
        ('LEFTPADDING',   (0, 0), (-1, -1), 10),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 10),
        ('TOPPADDING',    (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('LINEBELOW',     (0, 0), (-1, -2), 0.4, C_BORDER),
        ('LINEAFTER',     (0, 0), (0, -1),  0.4, C_BORDER),
        ('BOX',           (0, 0), (-1, -1), 0.5, C_BORDER),
    ]))
    return tbl


def _kv_table(pairs: list[tuple[str, str]]) -> Table:
    """Tabla clave-valor con filas alternadas."""
    rows = []
    for i, (k, v) in enumerate(pairs):
        bg = C_SURFACE if i % 2 == 0 else C_WHITE
        rows.append([
            Paragraph(str(k), _ps(
                fontName='Helvetica-Bold', fontSize=9,
                textColor=C_TEXT2, leading=14)),
            Paragraph(str(v), _ps(fontSize=9, textColor=C_TEXT, leading=14)),
        ])
    tbl = Table(rows, colWidths=[CW * 0.38, CW * 0.62])
    style = [
        ('LEFTPADDING',   (0, 0), (-1, -1), 10),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 10),
        ('TOPPADDING',    (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('LINEBELOW',     (0, 0), (-1, -2), 0.4, C_BORDER),
        ('BOX',           (0, 0), (-1, -1), 0.5, C_BORDER),
    ]
    for i in range(len(rows)):
        style.append(('BACKGROUND', (0, i), (-1, i),
                       C_SURFACE if i % 2 == 0 else C_WHITE))
    tbl.setStyle(TableStyle(style))
    return tbl


def _summary_box(text: str) -> Table:
    """Caja de resumen con borde azul."""
    tbl = Table(
        [[Paragraph(text, _ps(fontSize=10, textColor=C_TEXT2, leading=17))]],
        colWidths=[CW],
    )
    tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), C_ACCENT_L),
        ('LEFTPADDING',   (0, 0), (-1, -1), 14),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 14),
        ('TOPPADDING',    (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('BOX',           (0, 0), (-1, -1), 1.0, C_ACCENT),
    ]))
    return tbl


def _findings_table(findings: list) -> Table:
    """Tabla de hallazgos forenses con indicador de nivel."""
    rows = []
    for f in findings:
        level = f.get('level', 'ok')
        col   = C_DANGER if level == 'critical' else C_WARNING if level == 'warning' else C_SUCCESS
        rows.append([
            Paragraph(
                '<b>!!</b>' if level == 'critical' else '<b>!</b>' if level == 'warning' else '<b>OK</b>',
                _ps(fontName='Helvetica-Bold', fontSize=8, textColor=col, leading=13),
            ),
            Paragraph(
                f.get('human', f.get('label', '')),
                _ps(fontSize=9, textColor=C_TEXT2, leading=14),
            ),
        ])
    tbl = Table(rows, colWidths=[CW * 0.07, CW * 0.93])
    tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), C_BG),
        ('LEFTPADDING',   (0, 0), (-1, -1), 8),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 8),
        ('TOPPADDING',    (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('LINEBELOW',     (0, 0), (-1, -2), 0.3, C_BORDER),
        ('BOX',           (0, 0), (-1, -1), 0.5, C_BORDER),
    ]))
    return tbl


# ── Header y footer en cada pagina ─────────────────────────────────────────────

def _make_page_fn(result: dict):
    raw_fname = result.get('filename', 'Documento')
    fname     = raw_fname if len(raw_fname) <= 55 else raw_fname[:52] + '...'
    scanned   = result.get('scanned', '')

    def on_page(canvas, doc):
        canvas.saveState()

        # Fondo blanco de pagina
        canvas.setFillColor(C_WHITE)
        canvas.rect(0, 0, PW, PH, fill=1, stroke=0)

        # Header oscuro
        canvas.setFillColor(C_DARK)
        canvas.rect(0, PH - HDR_H, PW, HDR_H, fill=1, stroke=0)

        # Linea de acento azul al tope
        canvas.setFillColor(C_ACCENT)
        canvas.rect(0, PH - 2.5, PW, 2.5, fill=1, stroke=0)

        logo_y = PH - HDR_H + 0.38*cm
        canvas.setFillColor(C_ACCENT)
        canvas.setFont('Helvetica-Bold', 12)
        canvas.drawString(MARGIN, logo_y, 'Doc')
        canvas.setFillColor(white)
        canvas.drawString(MARGIN + 0.68*cm, logo_y, 'Verify')

        # Nombre de archivo (centro header)
        canvas.setFillColor(HexColor('#94a3b8'))
        canvas.setFont('Helvetica', 8)
        canvas.drawCentredString(PW / 2, logo_y + 1, fname)

        # Fecha (derecha header)
        canvas.setFillColor(HexColor('#64748b'))
        canvas.setFont('Helvetica', 7.5)
        canvas.drawRightString(PW - MARGIN, logo_y + 1, scanned)

        # Footer claro
        canvas.setFillColor(C_BG)
        canvas.rect(0, 0, PW, FTR_H, fill=1, stroke=0)
        canvas.setStrokeColor(C_BORDER)
        canvas.setLineWidth(0.5)
        canvas.line(0, FTR_H, PW, FTR_H)

        # Texto legal (izquierda footer)
        canvas.setFillColor(C_MUTED)
        canvas.setFont('Helvetica', 6.5)
        canvas.drawString(
            MARGIN, FTR_H - 0.33*cm,
            'Este analisis es orientativo y no tiene valor legal certificado. '
            'Para efectos legales recurra a un perito forense certificado.',
        )

        # Branding (centro footer)
        canvas.setFillColor(C_TEXT2)
        canvas.setFont('Helvetica', 7)
        canvas.drawCentredString(
            PW / 2, 0.2*cm,
            'Generado por DocVerify  \xb7  docverify.cl  \xb7  Desarrollado por CristianDev',
        )

        # Numero de pagina (derecha footer)
        canvas.setFillColor(C_TEXT)
        canvas.setFont('Helvetica-Bold', 7.5)
        canvas.drawRightString(PW - MARGIN, FTR_H - 0.33*cm, f'Pagina {doc.page}')

        canvas.restoreState()

    return on_page


# ── Texto del resumen ejecutivo ────────────────────────────────────────────────

def _exec_summary(score: int, n_crit: int, n_warn: int, n_ok: int) -> str:
    if score >= 75:
        return (
            f'El documento <b>no presenta anomalias detectables</b> en los indicadores '
            f'forenses analizados. Score: <b>{score}/100</b>. '
            f'Se verificaron correctamente {n_ok} indicador{"es" if n_ok != 1 else ""}. '
            'Puede usarse con confianza razonable para tramites y validaciones.'
        )
    if score >= 50:
        total = n_crit + n_warn
        return (
            f'El documento presenta <b>{total} inconsistencia{"s" if total != 1 else ""}</b> '
            f'en sus metadatos o estructura. Score: <b>{score}/100</b>. '
            'Se recomienda revisar las alertas detalladas antes de usar el documento '
            'en tramites oficiales o como respaldo contractual.'
        )
    return (
        f'El documento <b>presenta indicios de posible manipulacion o alteracion</b>. '
        f'Se detectaron <b>{n_crit} alerta{"s" if n_crit != 1 else ""} critica{"s" if n_crit != 1 else ""}</b> '
        f'y <b>{n_warn} advertencia{"s" if n_warn != 1 else ""}</b>. Score: <b>{score}/100</b>. '
        'No se recomienda usar este documento sin una verificacion pericial adicional.'
    )


# ── Secciones individuales ─────────────────────────────────────────────────────

def _build_deep(deep: dict) -> list:
    story = []
    story.append(HLine())
    story.append(_sec_title('Analisis Estructural Profundo', C_ACCENT))

    doc_type  = deep.get('doc_type_label') or deep.get('doc_type', 'No detectado')
    software  = ', '.join(deep.get('detected_software') or []) or 'No identificado'
    entropy   = deep.get('overall_entropy') or 0.0
    eof_cnt   = int(deep.get('eof_count') or 1)
    deduction = int(deep.get('score_deduction') or 0)
    verd_lbl  = deep.get('verdict_label', 'Sin datos')
    complexity = 'Alta' if entropy > 7.2 else 'Normal' if entropy > 5.5 else 'Baja'
    prev_ver   = max(0, eof_cnt - 1)
    prev_str   = (f'{prev_ver} version{"es" if prev_ver != 1 else ""} previa{"s" if prev_ver != 1 else ""}'
                  if prev_ver else 'Ninguna')
    ded_str    = f'Reduce {deduction} puntos' if deduction else 'Sin deduccion'

    story.append(_kv_table([
        ('Tipo de documento',       doc_type),
        ('Veredicto forense',        verd_lbl),
        ('Software identificado',    software),
        ('Complejidad del archivo',  complexity),
        ('Versiones anteriores',     prev_str),
        ('Efecto en el score',       ded_str),
    ]))

    findings = deep.get('findings') or []
    if findings:
        story.append(Spacer(1, 0.25*cm))
        story.append(Paragraph(
            'Hallazgos del analisis estructural:',
            _ps(fontName='Helvetica-Bold', fontSize=10, textColor=C_TEXT,
                leading=15, spaceAfter=6),
        ))
        story.append(_findings_table(findings))
    else:
        story.append(Spacer(1, 0.1*cm))
        story.append(_empty('No se detectaron hallazgos en el analisis estructural.'))

    return story


def _build_content(content: dict) -> list:
    story = []
    story.append(HLine())
    story.append(_sec_title('Deteccion de Manipulacion de Contenido', C_ACCENT))

    verdict   = content.get('verdict', 'clean')
    verd_lbl  = content.get('verdict_label', 'Sin datos')
    deduction = int(content.get('score_deduction') or 0)
    ded_str   = f'Reduce {deduction} puntos' if deduction else 'Sin deduccion'

    story.append(_kv_table([
        ('Veredicto',          verd_lbl),
        ('Efecto en el score', ded_str),
    ]))
    story.append(Spacer(1, 0.2*cm))

    all_findings = (
        list((content.get('font_mixing')    or {}).get('findings', []))
        + list((content.get('invisible_text') or {}).get('findings', []))
        + list((content.get('ocr_layer')     or {}).get('findings', []))
    )

    if all_findings:
        rows = []
        for f in all_findings:
            level = f.get('level', 'warning')
            col   = C_DANGER if level == 'critical' else C_WARNING
            rows.append([
                Paragraph(
                    f'<b>Pag. {f.get("page", "?")}</b>',
                    _ps(fontName='Helvetica-Bold', fontSize=8, textColor=col, leading=13),
                ),
                Paragraph(
                    f.get('human', ''),
                    _ps(fontSize=9, textColor=C_TEXT2, leading=14),
                ),
            ])
        tbl = Table(rows, colWidths=[CW * 0.1, CW * 0.9])
        tbl.setStyle(TableStyle([
            ('BACKGROUND',    (0, 0), (-1, -1), C_BG),
            ('LEFTPADDING',   (0, 0), (-1, -1), 8),
            ('RIGHTPADDING',  (0, 0), (-1, -1), 8),
            ('TOPPADDING',    (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
            ('LINEBELOW',     (0, 0), (-1, -2), 0.3, C_BORDER),
            ('BOX',           (0, 0), (-1, -1), 0.5, C_BORDER),
        ]))
        story.append(tbl)
    else:
        story.append(_empty('No se detectaron indicios de manipulacion de contenido.'))

    return story


def _build_ai(ai: dict) -> list:
    story = []
    story.append(HLine())
    story.append(_sec_title('Analisis de Inteligencia Artificial (IA)', C_ACCENT))

    fraud_color = ai.get('fraud_color', 'green')
    ai_col = C_SUCCESS if fraud_color == 'green' else (
        C_WARNING if fraud_color == 'yellow' else C_DANGER)
    ai_label = (
        'Sin indicios de fraude detectados'      if fraud_color == 'green'  else
        'Posibles indicios de fraude (moderado)' if fraud_color == 'yellow' else
        'Indicios significativos de fraude'
    )
    labels = ai.get('detected_labels') or []
    pairs  = [
        ('Resultado del analisis', ai_label),
        ('Score IA',               str(ai.get('fraud_score', 'No disponible'))),
    ]
    if labels:
        pairs.append(('Indicadores detectados', ', '.join(labels)))

    story.append(_kv_table(pairs))
    return story


# ── Funcion publica ────────────────────────────────────────────────────────────

def generate_pdf(result: dict) -> bytes:
    """Genera el informe PDF de DocVerify y retorna los bytes."""
    buffer = BytesIO()

    frame = Frame(
        MARGIN,
        FTR_H + 0.25*cm,
        CW,
        PH - HDR_H - FTR_H - 0.55*cm,
        leftPadding=0, rightPadding=0,
        topPadding=0.3*cm, bottomPadding=0,
    )
    doc = BaseDocTemplate(
        buffer, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=HDR_H + 0.4*cm,
        bottomMargin=FTR_H + 0.25*cm,
    )
    doc.addPageTemplates([PageTemplate(
        id='main', frames=[frame], onPage=_make_page_fn(result),
    )])

    score    = int(result.get('score') or 0)
    critical = result.get('critical') or []
    warnings = result.get('warnings') or []
    ok_items = result.get('ok') or []
    meta     = result.get('meta') or []
    ai       = result.get('ai_analysis')
    deep     = result.get('deep_analysis')
    content  = result.get('content_analysis')

    story = []

    # ────────────────────────────────────────────────────────────────────────────
    # PAGINA 1: Resumen ejecutivo
    # ────────────────────────────────────────────────────────────────────────────

    story.append(Spacer(1, 0.1*cm))
    story.append(Paragraph('Informe de Verificacion Forense', P_H1))
    story.append(Paragraph(
        f'<font color="#334155"><b>{result.get("filename", "")}</b></font>'
        f'&nbsp;&nbsp;<font color="#94a3b8">'
        f'{result.get("filetype", "")}  &nbsp;  {result.get("filesize", "")}'
        f'</font>',
        _ps(fontSize=9, textColor=C_MUTED, leading=14, spaceAfter=6),
    ))
    story.append(HLine())
    story.append(Spacer(1, 0.2*cm))

    # Score card
    story.append(KeepTogether([ScoreCard(score), Spacer(1, 0.4*cm)]))

    # Resumen en lenguaje simple
    story.append(KeepTogether([
        _sec_title('Resumen Ejecutivo'),
        _summary_box(_exec_summary(score, len(critical), len(warnings), len(ok_items))),
    ]))

    # ────────────────────────────────────────────────────────────────────────────
    # SECCION: Alertas
    # ────────────────────────────────────────────────────────────────────────────

    story.append(HLine())
    story.append(_sec_title('Alertas Criticas', C_DANGER))
    if critical:
        story.append(_alert_table(critical, C_DANGER, C_DANGER_L))
    else:
        story.append(_empty('No se detectaron alertas criticas en este documento.'))

    story.append(Spacer(1, 0.15*cm))
    story.append(_sec_title('Advertencias', C_WARNING))
    if warnings:
        story.append(_alert_table(warnings, C_WARNING, C_WARNING_L))
    else:
        story.append(_empty('No se detectaron advertencias en este documento.'))

    story.append(Spacer(1, 0.15*cm))
    story.append(_sec_title('Verificaciones Correctas', C_SUCCESS))
    if ok_items:
        story.append(_alert_table(ok_items, C_SUCCESS, C_SUCCESS_L))
    else:
        story.append(_empty('No se registraron verificaciones correctas.'))

    # ────────────────────────────────────────────────────────────────────────────
    # SECCION: Analisis estructural profundo
    # ────────────────────────────────────────────────────────────────────────────

    if deep:
        story.extend(_build_deep(deep))
    else:
        story.append(HLine())
        story.append(_sec_title('Analisis Estructural Profundo', C_ACCENT))
        story.append(_empty('Analisis estructural no disponible para este tipo de archivo.'))

    # ────────────────────────────────────────────────────────────────────────────
    # SECCION: Deteccion de manipulacion de contenido
    # ────────────────────────────────────────────────────────────────────────────

    if content:
        story.extend(_build_content(content))
    else:
        story.append(HLine())
        story.append(_sec_title('Deteccion de Manipulacion de Contenido', C_ACCENT))
        story.append(_empty('Analisis de contenido no disponible para este tipo de archivo.'))

    # ────────────────────────────────────────────────────────────────────────────
    # SECCION: Analisis de IA
    # ────────────────────────────────────────────────────────────────────────────

    if ai:
        story.extend(_build_ai(ai))
    else:
        story.append(HLine())
        story.append(_sec_title('Analisis de Inteligencia Artificial (IA)', C_ACCENT))
        story.append(_empty('Analisis de IA no disponible para este documento.'))

    # ────────────────────────────────────────────────────────────────────────────
    # SECCION: Propiedades tecnicas (metadata)
    # ────────────────────────────────────────────────────────────────────────────

    story.append(HLine())
    story.append(_sec_title('Propiedades Tecnicas del Documento'))

    if meta:
        story.append(_kv_table([(m.get('k', ''), m.get('v', '')) for m in meta]))
    else:
        story.append(_empty('No se encontraron propiedades de metadatos en este archivo.'))

    story.append(Spacer(1, 0.5*cm))

    doc.build(story)
    return buffer.getvalue()
