"""
DocVerify — Informe PDF formal y estructurado.
Usa solo Table, Paragraph y Spacer de ReportLab.
Sin Flowables custom: imposible que los elementos se superpongan.
Requiere: reportlab>=4.0
"""
from io import BytesIO

from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate, Frame, KeepTogether,
    PageTemplate, Paragraph, Spacer,
    Table, TableStyle,
)

# ── Colores ────────────────────────────────────────────────────────────────────

C_WHITE    = HexColor('#ffffff')
C_LIGHT    = HexColor('#f5f5f5')   # fondo alterno de filas
C_BORDER   = HexColor('#cccccc')
C_TEXT     = HexColor('#111111')   # texto principal
C_MUTED    = HexColor('#666666')
C_ACCENT   = HexColor('#1a56db')   # azul formal
C_SUCCESS  = HexColor('#166534')
C_WARN     = HexColor('#92400e')
C_DANGER   = HexColor('#991b1b')
C_SUC_BG   = HexColor('#f0fdf4')
C_WARN_BG  = HexColor('#fffbeb')
C_DNG_BG   = HexColor('#fef2f2')
C_DARK     = HexColor('#1e293b')   # header

PW, PH  = A4
MARGIN  = 2.0 * cm
HDR_H   = 1.5 * cm
FTR_H   = 1.1 * cm
CW      = PW - 2 * MARGIN         # 453 pt


# ── Estilos de parrafo ─────────────────────────────────────────────────────────

def _ps(name='_', **kw):
    base = dict(fontName='Helvetica', fontSize=10, textColor=C_TEXT,
                leading=15, spaceBefore=0, spaceAfter=0)
    base.update(kw)
    return ParagraphStyle(name, **base)

S_TITLE   = _ps('title', fontName='Helvetica-Bold', fontSize=18, leading=24,
                 textColor=C_TEXT, spaceAfter=4)
S_SEC     = _ps('sec', fontName='Helvetica-Bold', fontSize=12, leading=17,
                 textColor=C_TEXT)
S_BODY    = _ps('body', fontSize=10, leading=15, textColor=C_TEXT)
S_SMALL   = _ps('small', fontSize=8.5, leading=13, textColor=C_MUTED)
S_BOLD9   = _ps('b9', fontName='Helvetica-Bold', fontSize=9, leading=14, textColor=C_TEXT)
S_REG9    = _ps('r9', fontSize=9, leading=14, textColor=C_MUTED)


# ── Primitivos de tabla ────────────────────────────────────────────────────────

def _hline() -> Table:
    """Linea horizontal usando tabla de una fila sin contenido."""
    t = Table([['']], colWidths=[CW])
    t.setStyle(TableStyle([
        ('LINEBELOW',     (0, 0), (-1, -1), 0.5, C_BORDER),
        ('TOPPADDING',    (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ('LEFTPADDING',   (0, 0), (-1, -1), 0),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 0),
    ]))
    return t


def _spacer(h: float = 0.3) -> Spacer:
    return Spacer(1, h * cm)


def _section_title(text: str, color=C_TEXT) -> Table:
    """Titulo de seccion con franja de color a la izquierda."""
    p = Paragraph(f'<b>{text}</b>', _ps(fontName='Helvetica-Bold', fontSize=12,
                                         leading=17, textColor=color))
    t = Table([[p]], colWidths=[CW])
    t.setStyle(TableStyle([
        ('LINEBEFORE',    (0, 0), (0, -1), 3, color),
        ('LEFTPADDING',   (0, 0), (-1, -1), 10),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 8),
        ('TOPPADDING',    (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('BACKGROUND',    (0, 0), (-1, -1), C_LIGHT),
        ('BOX',           (0, 0), (-1, -1), 0.5, C_BORDER),
    ]))
    return t


def _notice(text: str) -> Table:
    """Mensaje cuando una seccion no tiene datos."""
    p = Paragraph(text, _ps(fontSize=9, textColor=C_MUTED, leading=14))
    t = Table([[p]], colWidths=[CW])
    t.setStyle(TableStyle([
        ('LEFTPADDING',   (0, 0), (-1, -1), 12),
        ('TOPPADDING',    (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    return t


# ── Score card (solo Tablas) ───────────────────────────────────────────────────

def _score_card(score: int) -> Table:
    if score >= 75:
        col, bg, label = C_SUCCESS, C_SUC_BG, 'Confiable'
    elif score >= 50:
        col, bg, label = C_WARN,    C_WARN_BG, 'Revision recomendada'
    else:
        col, bg, label = C_DANGER,  C_DNG_BG,  'No confiable'

    desc = (
        'No se detectaron anomalias significativas en el documento.' if score >= 75 else
        'Se detectaron inconsistencias que requieren revision.' if score >= 50 else
        'Indicios significativos de posible manipulacion o alteracion.'
    )

    # Columna izquierda: numero grande
    score_p = Paragraph(
        f'<font size="38" color="#{col.hexval()}"><b>{score}</b></font>'
        f'<font size="13" color="#{C_MUTED.hexval()}"> / 100</font>',
        _ps(leading=46),
    )

    # Columna derecha: badge + descripcion
    badge_p = Paragraph(
        f'<font size="9" color="#{col.hexval()}"><b>{label}</b></font>',
        _ps(leading=14),
    )
    badge_inner = Table([[badge_p]], colWidths=[CW * 0.55])
    badge_inner.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), bg),
        ('BOX',           (0, 0), (-1, -1), 0.6, col),
        ('LEFTPADDING',   (0, 0), (-1, -1), 8),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 8),
        ('TOPPADDING',    (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))

    right_inner = Table(
        [[badge_inner], [Paragraph(desc, _ps(fontSize=9, textColor=C_MUTED, leading=13))]],
        colWidths=[CW * 0.62],
    )
    right_inner.setStyle(TableStyle([
        ('TOPPADDING',    (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
        ('LEFTPADDING',   (0, 0), (-1, -1), 0),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 0),
    ]))

    # Tabla exterior de 2 columnas
    outer = Table([[score_p, right_inner]], colWidths=[CW * 0.30, CW * 0.70])
    outer.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), C_WHITE),
        ('BOX',           (0, 0), (-1, -1), 0.8, C_BORDER),
        ('LINEBEFORE',    (0, 0), (0, -1),  5,   col),
        ('VALIGN',        (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING',   (0, 0), (0, -1),  14),
        ('RIGHTPADDING',  (0, 0), (0, -1),  10),
        ('TOPPADDING',    (0, 0), (-1, -1), 14),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 14),
        ('LEFTPADDING',   (1, 0), (1, -1),  12),
        ('RIGHTPADDING',  (1, 0), (1, -1),  14),
    ]))
    return outer


# ── Tabla de alertas ───────────────────────────────────────────────────────────

def _alert_table(items: list, txt_col, bg_col) -> Table:
    rows = []
    for i, it in enumerate(items):
        row_bg = bg_col if i % 2 == 0 else C_WHITE
        label  = str(it.get('label', ''))
        desc   = str(it.get('desc', label))
        rows.append([
            Paragraph(f'<b>{label}</b>',
                      _ps(fontName='Helvetica-Bold', fontSize=9,
                          textColor=txt_col, leading=14)),
            Paragraph(desc, _ps(fontSize=9, textColor=C_TEXT, leading=14)),
        ])
    tbl = Table(rows, colWidths=[CW * 0.35, CW * 0.65])
    style = [
        ('LEFTPADDING',   (0, 0), (-1, -1), 10),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 10),
        ('TOPPADDING',    (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('LINEBELOW',     (0, 0), (-1, -2), 0.4, C_BORDER),
        ('LINEAFTER',     (0, 0), (0, -1),  0.4, C_BORDER),
        ('BOX',           (0, 0), (-1, -1), 0.5, C_BORDER),
    ]
    for i in range(len(rows)):
        bg = bg_col if i % 2 == 0 else C_WHITE
        style.append(('BACKGROUND', (0, i), (-1, i), bg))
    tbl.setStyle(TableStyle(style))
    return tbl


# ── Tabla clave-valor con filas alternadas ─────────────────────────────────────

def _kv_table(pairs: list) -> Table:
    rows = []
    for k, v in pairs:
        rows.append([
            Paragraph(str(k), _ps(fontName='Helvetica-Bold', fontSize=9,
                                   textColor=C_MUTED, leading=14)),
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
                       C_LIGHT if i % 2 == 0 else C_WHITE))
    tbl.setStyle(TableStyle(style))
    return tbl


# ── Tabla de hallazgos forenses ────────────────────────────────────────────────

def _findings_table(findings: list) -> Table:
    rows = []
    for f in findings:
        level = f.get('level', 'ok')
        col   = C_DANGER if level == 'critical' else C_WARN if level == 'warning' else C_SUCCESS
        tag   = '!!' if level == 'critical' else '!' if level == 'warning' else 'OK'
        rows.append([
            Paragraph(f'<b>{tag}</b>',
                      _ps(fontName='Helvetica-Bold', fontSize=8,
                          textColor=col, leading=13)),
            Paragraph(f.get('human', f.get('label', '')),
                      _ps(fontSize=9, textColor=C_TEXT, leading=14)),
        ])
    tbl = Table(rows, colWidths=[CW * 0.07, CW * 0.93])
    tbl.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), C_LIGHT),
        ('LEFTPADDING',   (0, 0), (-1, -1), 8),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 8),
        ('TOPPADDING',    (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('LINEBELOW',     (0, 0), (-1, -2), 0.3, C_BORDER),
        ('BOX',           (0, 0), (-1, -1), 0.5, C_BORDER),
    ]))
    return tbl


# ── Caja de resumen ejecutivo ──────────────────────────────────────────────────

def _summary_box(text: str) -> Table:
    p = Paragraph(text, _ps(fontSize=10, textColor=C_TEXT, leading=16))
    t = Table([[p]], colWidths=[CW])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), HexColor('#eff6ff')),
        ('BOX',           (0, 0), (-1, -1), 0.8, C_ACCENT),
        ('LINEBEFORE',    (0, 0), (0, -1),  3,   C_ACCENT),
        ('LEFTPADDING',   (0, 0), (-1, -1), 14),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 14),
        ('TOPPADDING',    (0, 0), (-1, -1), 12),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
    ]))
    return t


# ── Header y footer por pagina ─────────────────────────────────────────────────

def _make_page_fn(result: dict):
    raw_fname = result.get('filename', 'Documento')
    fname     = raw_fname if len(raw_fname) <= 60 else raw_fname[:57] + '...'
    scanned   = result.get('scanned', '')

    def on_page(canvas, doc):
        canvas.saveState()

        # Fondo blanco
        canvas.setFillColor(C_WHITE)
        canvas.rect(0, 0, PW, PH, fill=1, stroke=0)

        # Header
        canvas.setFillColor(C_DARK)
        canvas.rect(0, PH - HDR_H, PW, HDR_H, fill=1, stroke=0)

        canvas.setFillColor(C_ACCENT)
        canvas.rect(0, PH - 2.5, PW, 2.5, fill=1, stroke=0)

        logo_y = PH - HDR_H + 0.36 * cm
        canvas.setFillColor(C_ACCENT)
        canvas.setFont('Helvetica-Bold', 11)
        canvas.drawString(MARGIN, logo_y, 'Doc')
        canvas.setFillColor(white)
        canvas.drawString(MARGIN + 0.62 * cm, logo_y, 'Verify')

        canvas.setFillColor(HexColor('#94a3b8'))
        canvas.setFont('Helvetica', 8)
        canvas.drawCentredString(PW / 2, logo_y + 1, fname)

        canvas.setFillColor(HexColor('#64748b'))
        canvas.setFont('Helvetica', 7.5)
        canvas.drawRightString(PW - MARGIN, logo_y + 1, scanned)

        # Footer
        canvas.setFillColor(HexColor('#f8fafc'))
        canvas.rect(0, 0, PW, FTR_H, fill=1, stroke=0)
        canvas.setStrokeColor(C_BORDER)
        canvas.setLineWidth(0.4)
        canvas.line(MARGIN, FTR_H, PW - MARGIN, FTR_H)

        canvas.setFillColor(C_MUTED)
        canvas.setFont('Helvetica', 6.5)
        canvas.drawString(
            MARGIN, FTR_H - 0.38 * cm,
            'Este analisis es orientativo y no tiene valor legal certificado. '
            'Para efectos legales recurra a un perito forense certificado.',
        )

        canvas.setFillColor(HexColor('#374151'))
        canvas.setFont('Helvetica', 7)
        canvas.drawCentredString(
            PW / 2, 0.22 * cm,
            'Generado por DocVerify  \xb7  docverify.cl  \xb7  Desarrollado por CristianDev',
        )

        canvas.setFillColor(C_TEXT)
        canvas.setFont('Helvetica-Bold', 8)
        canvas.drawRightString(PW - MARGIN, FTR_H - 0.38 * cm, f'Pagina {doc.page}')

        canvas.restoreState()

    return on_page


# ── Resumen ejecutivo en texto ─────────────────────────────────────────────────

def _exec_summary(score: int, n_crit: int, n_warn: int, n_ok: int) -> str:
    if score >= 75:
        return (
            f'El documento <b>no presenta anomalias detectables</b> en los indicadores '
            f'forenses analizados. Score: <b>{score} / 100</b>. '
            f'Se verificaron correctamente {n_ok} '
            f'indicador{"es" if n_ok != 1 else ""}. '
            'Puede usarse con confianza razonable para tramites y validaciones.'
        )
    if score >= 50:
        total = n_crit + n_warn
        return (
            f'El documento presenta <b>{total} '
            f'inconsistencia{"s" if total != 1 else ""}</b> '
            f'en sus metadatos o estructura. Score: <b>{score} / 100</b>. '
            'Se recomienda revisar las alertas detalladas antes de usar el documento '
            'en tramites oficiales o como respaldo contractual.'
        )
    return (
        f'El documento <b>presenta indicios de posible manipulacion o alteracion</b>. '
        f'Se detectaron <b>{n_crit} '
        f'alerta{"s" if n_crit != 1 else ""} critica{"s" if n_crit != 1 else ""}</b> '
        f'y <b>{n_warn} advertencia{"s" if n_warn != 1 else ""}</b>. '
        f'Score: <b>{score} / 100</b>. '
        'No se recomienda usar este documento sin una verificacion pericial adicional.'
    )


# ── Secciones opcionales ───────────────────────────────────────────────────────

def _build_deep(deep: dict) -> list:
    story = []
    story.append(_spacer(0.4))
    story.append(_section_title('Analisis Estructural Profundo', C_ACCENT))
    story.append(_spacer(0.2))

    doc_type   = deep.get('doc_type_label') or deep.get('doc_type') or 'No detectado'
    software   = ', '.join(deep.get('detected_software') or []) or 'No identificado'
    entropy    = float(deep.get('overall_entropy') or 0)
    eof_cnt    = int(deep.get('eof_count') or 1)
    deduction  = int(deep.get('score_deduction') or 0)
    complexity = 'Alta' if entropy > 7.2 else 'Normal' if entropy > 5.5 else 'Baja'
    prev_ver   = max(0, eof_cnt - 1)

    story.append(_kv_table([
        ('Tipo de documento',       doc_type),
        ('Veredicto forense',        deep.get('verdict_label', 'Sin datos')),
        ('Software identificado',    software),
        ('Complejidad del archivo',  complexity),
        ('Versiones anteriores en el archivo',
         f'{prev_ver}' if prev_ver else 'Ninguna'),
        ('Efecto en el score',
         f'Reduce {deduction} puntos' if deduction else 'Sin deduccion'),
    ]))

    findings = deep.get('findings') or []
    if findings:
        story.append(_spacer(0.25))
        story.append(Paragraph(
            'Hallazgos del analisis estructural:',
            _ps(fontName='Helvetica-Bold', fontSize=10, textColor=C_TEXT,
                leading=15, spaceAfter=4),
        ))
        story.append(_spacer(0.1))
        story.append(_findings_table(findings))
    else:
        story.append(_spacer(0.1))
        story.append(_notice('No se detectaron hallazgos en el analisis estructural.'))

    return story


def _build_content(content: dict) -> list:
    story = []
    story.append(_spacer(0.4))
    story.append(_section_title('Deteccion de Manipulacion de Contenido', C_ACCENT))
    story.append(_spacer(0.2))

    deduction = int(content.get('score_deduction') or 0)
    story.append(_kv_table([
        ('Veredicto',          content.get('verdict_label', 'Sin datos')),
        ('Efecto en el score', f'Reduce {deduction} puntos' if deduction else 'Sin deduccion'),
    ]))
    story.append(_spacer(0.15))

    all_findings = (
        list((content.get('font_mixing')     or {}).get('findings', []))
        + list((content.get('invisible_text') or {}).get('findings', []))
        + list((content.get('ocr_layer')      or {}).get('findings', []))
    )

    if all_findings:
        rows = []
        for f in all_findings:
            level = f.get('level', 'warning')
            col   = C_DANGER if level == 'critical' else C_WARN
            rows.append([
                Paragraph(f'<b>Pag. {f.get("page", "?")}</b>',
                          _ps(fontName='Helvetica-Bold', fontSize=8,
                              textColor=col, leading=13)),
                Paragraph(f.get('human', ''),
                          _ps(fontSize=9, textColor=C_TEXT, leading=14)),
            ])
        tbl = Table(rows, colWidths=[CW * 0.10, CW * 0.90])
        tbl.setStyle(TableStyle([
            ('BACKGROUND',    (0, 0), (-1, -1), C_LIGHT),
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
        story.append(_notice('No se detectaron indicios de manipulacion de contenido.'))

    return story


def _build_ai(ai: dict) -> list:
    story = []
    story.append(_spacer(0.4))
    story.append(_section_title('Analisis de Inteligencia Artificial', C_ACCENT))
    story.append(_spacer(0.2))

    fraud_color = ai.get('fraud_color', 'green')
    ai_label = (
        'Sin indicios de fraude'                 if fraud_color == 'green'  else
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
        FTR_H + 0.3 * cm,
        CW,
        PH - HDR_H - FTR_H - 0.6 * cm,
        leftPadding=0, rightPadding=0,
        topPadding=0.3 * cm, bottomPadding=0,
    )
    doc = BaseDocTemplate(
        buffer, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=HDR_H + 0.4 * cm,
        bottomMargin=FTR_H + 0.3 * cm,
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

    # ── Encabezado del documento ───────────────────────────────────────────────
    story.append(_spacer(0.1))
    story.append(Paragraph('Informe de Verificacion Forense', S_TITLE))
    story.append(Paragraph(
        f'<b>{result.get("filename", "")}</b>'
        f'&nbsp;&nbsp;<font color="#{C_MUTED.hexval()}">'
        f'{result.get("filetype", "")}  &nbsp;  {result.get("filesize", "")}'
        f'</font>',
        _ps(fontSize=9, textColor=C_MUTED, leading=14, spaceAfter=4),
    ))
    story.append(_spacer(0.2))
    story.append(_hline())
    story.append(_spacer(0.3))

    # ── Score ─────────────────────────────────────────────────────────────────
    story.append(KeepTogether([
        _score_card(score),
        _spacer(0.4),
    ]))

    # ── Resumen ejecutivo ──────────────────────────────────────────────────────
    story.append(KeepTogether([
        Paragraph('<b>Resumen Ejecutivo</b>', S_SEC),
        _spacer(0.15),
        _summary_box(_exec_summary(score, len(critical), len(warnings), len(ok_items))),
    ]))

    # ── Alertas criticas ───────────────────────────────────────────────────────
    story.append(_spacer(0.4))
    story.append(_section_title('Alertas Criticas', C_DANGER))
    story.append(_spacer(0.2))
    if critical:
        story.append(_alert_table(critical, C_DANGER, C_DNG_BG))
    else:
        story.append(_notice('No se detectaron alertas criticas en este documento.'))

    # ── Advertencias ──────────────────────────────────────────────────────────
    story.append(_spacer(0.35))
    story.append(_section_title('Advertencias', C_WARN))
    story.append(_spacer(0.2))
    if warnings:
        story.append(_alert_table(warnings, C_WARN, C_WARN_BG))
    else:
        story.append(_notice('No se detectaron advertencias en este documento.'))

    # ── Verificaciones correctas ───────────────────────────────────────────────
    story.append(_spacer(0.35))
    story.append(_section_title('Verificaciones Correctas', C_SUCCESS))
    story.append(_spacer(0.2))
    if ok_items:
        story.append(_alert_table(ok_items, C_SUCCESS, C_SUC_BG))
    else:
        story.append(_notice('No se registraron verificaciones correctas.'))

    # ── Analisis estructural profundo ──────────────────────────────────────────
    if deep:
        story.extend(_build_deep(deep))
    else:
        story.append(_spacer(0.4))
        story.append(_section_title('Analisis Estructural Profundo', C_ACCENT))
        story.append(_spacer(0.2))
        story.append(_notice('Analisis estructural no disponible para este tipo de archivo.'))

    # ── Deteccion de manipulacion de contenido ─────────────────────────────────
    if content:
        story.extend(_build_content(content))
    else:
        story.append(_spacer(0.4))
        story.append(_section_title('Deteccion de Manipulacion de Contenido', C_ACCENT))
        story.append(_spacer(0.2))
        story.append(_notice('Analisis de contenido no disponible para este tipo de archivo.'))

    # ── Analisis de IA ─────────────────────────────────────────────────────────
    if ai:
        story.extend(_build_ai(ai))
    else:
        story.append(_spacer(0.4))
        story.append(_section_title('Analisis de Inteligencia Artificial', C_ACCENT))
        story.append(_spacer(0.2))
        story.append(_notice('Analisis de IA no disponible para este documento.'))

    # ── Propiedades tecnicas ───────────────────────────────────────────────────
    story.append(_spacer(0.4))
    story.append(_section_title('Propiedades Tecnicas del Documento'))
    story.append(_spacer(0.2))
    if meta:
        story.append(_kv_table([(m.get('k', ''), m.get('v', '')) for m in meta]))
    else:
        story.append(_notice('No se encontraron propiedades de metadatos en este archivo.'))

    story.append(_spacer(0.5))

    doc.build(story)
    return buffer.getvalue()
