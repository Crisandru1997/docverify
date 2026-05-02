"""
DocVerify — Informe PDF formal.
Usa SOLO: Paragraph, HRFlowable, Table plana y Spacer.
Sin Flowables custom, sin tablas anidadas.
Requiere: reportlab>=4.0
"""
from io import BytesIO

from reportlab.lib.colors import HexColor, white
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    BaseDocTemplate, Frame, HRFlowable,
    KeepTogether, PageTemplate,
    Paragraph, Spacer, Table, TableStyle,
)

# ── Colores ────────────────────────────────────────────────────────────────────

_W   = '#ffffff'
_L   = '#f4f4f4'   # fila alterna
_BD  = '#cccccc'   # borde
_TXT = '#111111'
_MUT = '#555555'
_BLU = '#1a4db3'   # encabezados de sección
_GRN = '#14532d'   # éxito
_AMB = '#78350f'   # advertencia
_RED = '#7f1d1d'   # crítico
_GRN_BG = '#f0fdf4'
_AMB_BG = '#fffbeb'
_RED_BG = '#fef2f2'

_C_DARK  = HexColor('#1e293b')   # header
_C_ACCENT = HexColor('#1a4db3')
_C_WHITE  = HexColor('#ffffff')
_C_BG     = HexColor('#f8f8f8')
_C_BORDER = HexColor('#cccccc')

# ── Dimensiones ────────────────────────────────────────────────────────────────

PW, PH  = A4
MARGIN  = 2.2 * cm
HDR_H   = 1.5 * cm
FTR_H   = 1.1 * cm
CW      = PW - 2 * MARGIN        # ancho del área de contenido


# ── Estilos de párrafo ─────────────────────────────────────────────────────────

def _ps(name, **kw):
    base = dict(fontName='Helvetica', fontSize=10, textColor=HexColor(_TXT),
                leading=15, spaceBefore=0, spaceAfter=0)
    base.update(kw)
    return ParagraphStyle(name, **base)

S_DOC_TITLE = _ps('doc_title',
    fontName='Helvetica-Bold', fontSize=16, leading=20,
    textColor=HexColor(_TXT), spaceAfter=3)

S_FILE_INFO = _ps('file_info',
    fontSize=9, leading=13, textColor=HexColor(_MUT))

S_SEC = _ps('sec',
    fontName='Helvetica-Bold', fontSize=11, leading=15,
    textColor=HexColor(_BLU), spaceBefore=4, spaceAfter=4)

S_BODY = _ps('body',
    fontSize=10, leading=16, textColor=HexColor(_TXT))

S_MUTED = _ps('muted',
    fontSize=9, leading=14, textColor=HexColor(_MUT),
    spaceBefore=2, spaceAfter=2)

S_TBL_KEY = _ps('tblk',
    fontName='Helvetica-Bold', fontSize=9, leading=14,
    textColor=HexColor(_MUT))

S_TBL_VAL = _ps('tblv',
    fontSize=9, leading=14, textColor=HexColor(_TXT))

S_FIND_TXT = _ps('findtxt',
    fontSize=9, leading=14, textColor=HexColor(_TXT))


# ── Línea horizontal nativa ────────────────────────────────────────────────────

def _hr(color=_BD, thickness=0.5, space=4):
    return HRFlowable(
        width='100%', thickness=thickness,
        color=HexColor(color),
        spaceAfter=space, spaceBefore=space,
    )


# ── Score: párrafo simple, sin tabla ──────────────────────────────────────────

def _score_color(score):
    if score >= 75: return _GRN, 'CONFIABLE'
    if score >= 50: return _AMB, 'REVISION RECOMENDADA'
    return _RED, 'NO CONFIABLE'

def _score_paragraphs(score: int) -> list:
    col, label = _score_color(score)
    desc = (
        'No se detectaron anomalias significativas en los indicadores forenses analizados.'
        if score >= 75 else
        'Se detectaron inconsistencias en metadatos o estructura que merecen revision.'
        if score >= 50 else
        'Multiples indicadores de posible manipulacion o alteracion detectados.'
    )
    return [
        Paragraph(
            f'<font size="30" color="{col}"><b>{score}</b></font>'
            f'<font size="13" color="{_MUT}"> / 100</font>'
            f'&nbsp;&nbsp;&nbsp;'
            f'<font size="11" color="{col}"><b>{label}</b></font>',
            _ps('score_line', leading=36),
        ),
        Spacer(1, 6),
        Paragraph(desc, S_MUTED),
    ]


# ── Tabla clave-valor plana ────────────────────────────────────────────────────

def _kv(pairs: list) -> Table:
    rows = []
    for i, (k, v) in enumerate(pairs):
        rows.append([
            Paragraph(str(k), S_TBL_KEY),
            Paragraph(str(v), S_TBL_VAL),
        ])
    t = Table(rows, colWidths=[CW * 0.40, CW * 0.60])
    style = [
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING',   (0, 0), (-1, -1), 8),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 8),
        ('TOPPADDING',    (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LINEBELOW',     (0, 0), (-1, -2), 0.3, HexColor(_BD)),
        ('BOX',           (0, 0), (-1, -1), 0.5, HexColor(_BD)),
    ]
    for i in range(len(rows)):
        style.append(('BACKGROUND', (0, i), (-1, i),
                       HexColor(_L) if i % 2 == 0 else HexColor(_W)))
    t.setStyle(TableStyle(style))
    return t


# ── Tabla de alertas plana ─────────────────────────────────────────────────────

def _alert_tbl(items: list, lbl_color: str, row_bg: str) -> Table:
    rows = []
    for i, it in enumerate(items):
        label = str(it.get('label', ''))
        desc  = str(it.get('desc', label))
        bg    = HexColor(row_bg) if i % 2 == 0 else HexColor(_W)
        rows.append([
            Paragraph(f'<b>{label}</b>',
                      _ps(f'al{i}', fontName='Helvetica-Bold', fontSize=9,
                          leading=14, textColor=HexColor(lbl_color))),
            Paragraph(desc, S_TBL_VAL),
        ])
    t = Table(rows, colWidths=[CW * 0.36, CW * 0.64])
    style = [
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING',   (0, 0), (-1, -1), 8),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 8),
        ('TOPPADDING',    (0, 0), (-1, -1), 7),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
        ('LINEBELOW',     (0, 0), (-1, -2), 0.3, HexColor(_BD)),
        ('LINEAFTER',     (0, 0), (0, -1),  0.3, HexColor(_BD)),
        ('BOX',           (0, 0), (-1, -1), 0.5, HexColor(_BD)),
    ]
    for i in range(len(rows)):
        bg = HexColor(row_bg) if i % 2 == 0 else HexColor(_W)
        style.append(('BACKGROUND', (0, i), (-1, i), bg))
    t.setStyle(TableStyle(style))
    return t


# ── Tabla de hallazgos forenses ────────────────────────────────────────────────

def _findings_tbl(findings: list) -> Table:
    rows = []
    for f in findings:
        level = f.get('level', 'ok')
        col   = _RED if level == 'critical' else _AMB if level == 'warning' else _GRN
        tag   = '!!' if level == 'critical' else '!' if level == 'warning' else 'OK'
        rows.append([
            Paragraph(f'<b>{tag}</b>',
                      _ps(f'ft{id(f)&0xfff}', fontName='Helvetica-Bold',
                          fontSize=8, leading=13,
                          textColor=HexColor(col))),
            Paragraph(f.get('human', f.get('label', '')), S_FIND_TXT),
        ])
    t = Table(rows, colWidths=[CW * 0.07, CW * 0.93])
    t.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), HexColor(_L)),
        ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING',   (0, 0), (-1, -1), 8),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 8),
        ('TOPPADDING',    (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('LINEBELOW',     (0, 0), (-1, -2), 0.3, HexColor(_BD)),
        ('BOX',           (0, 0), (-1, -1), 0.5, HexColor(_BD)),
    ]))
    return t


# ── Header y footer por página ─────────────────────────────────────────────────

def _make_page_fn(result: dict):
    raw = result.get('filename', 'Documento')
    fname = raw if len(raw) <= 60 else raw[:57] + '...'
    date_str = result.get('scanned', '')

    def on_page(canvas, doc):
        canvas.saveState()

        # Fondo blanco
        canvas.setFillColor(_C_WHITE)
        canvas.rect(0, 0, PW, PH, fill=1, stroke=0)

        # ── Header ──────────────────────────────────────────────────────────
        canvas.setFillColor(_C_DARK)
        canvas.rect(0, PH - HDR_H, PW, HDR_H, fill=1, stroke=0)

        canvas.setFillColor(_C_ACCENT)
        canvas.rect(0, PH - 3, PW, 3, fill=1, stroke=0)

        y = PH - HDR_H + 0.38 * cm
        canvas.setFillColor(_C_ACCENT)
        canvas.setFont('Helvetica-Bold', 11)
        canvas.drawString(MARGIN, y, 'Doc')
        canvas.setFillColor(white)
        canvas.drawString(MARGIN + 0.63 * cm, y, 'Verify')

        canvas.setFillColor(HexColor('#94a3b8'))
        canvas.setFont('Helvetica', 7.5)
        canvas.drawCentredString(PW / 2, y + 1, fname)

        canvas.setFillColor(HexColor('#64748b'))
        canvas.setFont('Helvetica', 7.5)
        canvas.drawRightString(PW - MARGIN, y + 1, date_str)

        # ── Footer ──────────────────────────────────────────────────────────
        canvas.setFillColor(_C_BG)
        canvas.rect(0, 0, PW, FTR_H, fill=1, stroke=0)
        canvas.setStrokeColor(_C_BORDER)
        canvas.setLineWidth(0.4)
        canvas.line(MARGIN, FTR_H, PW - MARGIN, FTR_H)

        canvas.setFillColor(HexColor('#666666'))
        canvas.setFont('Helvetica', 6.5)
        canvas.drawString(
            MARGIN, FTR_H - 0.40 * cm,
            'Este analisis es orientativo y no tiene valor legal certificado. '
            'Para efectos legales recurra a un perito forense certificado.',
        )
        canvas.drawCentredString(
            PW / 2, 0.22 * cm,
            'Generado por DocVerify  \xb7  docverify.cl  \xb7  Desarrollado por CristianDev',
        )
        canvas.setFillColor(HexColor('#111111'))
        canvas.setFont('Helvetica-Bold', 8)
        canvas.drawRightString(PW - MARGIN, FTR_H - 0.40 * cm, f'Pagina {doc.page}')

        canvas.restoreState()

    return on_page


# ── Texto de resumen ejecutivo ─────────────────────────────────────────────────

def _exec_summary(score, n_crit, n_warn, n_ok) -> str:
    if score >= 75:
        return (
            f'El documento <b>no presenta anomalias detectables</b> en los indicadores '
            f'forenses analizados. Puntuacion: <b>{score}/100</b>. '
            f'Se verificaron correctamente {n_ok} '
            f'indicador{"es" if n_ok != 1 else ""}. '
            'Puede usarse con confianza para tramites y validaciones.'
        )
    if score >= 50:
        total = n_crit + n_warn
        return (
            f'El documento presenta <b>{total} '
            f'inconsistencia{"s" if total != 1 else ""}</b> '
            f'en sus metadatos o estructura interna. Puntuacion: <b>{score}/100</b>. '
            'Se recomienda revisar las alertas antes de usar este documento '
            'en tramites oficiales o como respaldo contractual.'
        )
    return (
        f'El documento <b>presenta indicios de posible manipulacion o alteracion</b>. '
        f'Se detectaron <b>{n_crit} '
        f'alerta{"s" if n_crit != 1 else ""} critica{"s" if n_crit != 1 else ""}</b> '
        f'y <b>{n_warn} advertencia{"s" if n_warn != 1 else ""}</b>. '
        f'Puntuacion: <b>{score}/100</b>. '
        'No se recomienda usar este documento sin verificacion pericial adicional.'
    )


# ── Secciones ──────────────────────────────────────────────────────────────────

def _sec(number: str, title: str, color=_BLU) -> Paragraph:
    return Paragraph(
        f'<font color="{color}"><b>{number}. {title}</b></font>',
        S_SEC,
    )


def _notice(msg: str) -> Paragraph:
    return Paragraph(msg, S_MUTED)


def _deep_section(deep: dict, num: str) -> list:
    story: list = [Spacer(1, 0.1 * cm), _sec(num, 'Analisis Estructural Profundo')]

    doc_type   = deep.get('doc_type_label') or deep.get('doc_type') or 'No detectado'
    software   = ', '.join(deep.get('detected_software') or []) or 'No identificado'
    entropy    = float(deep.get('overall_entropy') or 0)
    eof_cnt    = int(deep.get('eof_count') or 1)
    deduction  = int(deep.get('score_deduction') or 0)
    complexity = 'Alta' if entropy > 7.2 else 'Normal' if entropy > 5.5 else 'Baja'
    prev_ver   = max(0, eof_cnt - 1)

    story.append(Spacer(1, 4))
    story.append(_kv([
        ('Tipo de documento',      doc_type),
        ('Veredicto forense',       deep.get('verdict_label', 'Sin datos')),
        ('Software identificado',   software),
        ('Complejidad del archivo', complexity),
        ('Versiones previas',
         str(prev_ver) if prev_ver else 'Ninguna'),
        ('Efecto en puntuacion',
         f'Reduce {deduction} puntos' if deduction else 'Sin deduccion'),
    ]))

    findings = deep.get('findings') or []
    if findings:
        story.append(Spacer(1, 6))
        story.append(Paragraph('Hallazgos:', S_MUTED))
        story.append(Spacer(1, 3))
        story.append(_findings_tbl(findings))
    else:
        story.append(Spacer(1, 4))
        story.append(_notice('Sin hallazgos en el analisis estructural.'))

    return story


def _content_section(content: dict, num: str) -> list:
    story: list = [Spacer(1, 0.1 * cm), _sec(num, 'Deteccion de Manipulacion de Contenido')]

    deduction = int(content.get('score_deduction') or 0)
    story.append(Spacer(1, 4))
    story.append(_kv([
        ('Veredicto',          content.get('verdict_label', 'Sin datos')),
        ('Efecto en puntuacion', f'Reduce {deduction} puntos' if deduction else 'Sin deduccion'),
    ]))

    all_f = (
        list((content.get('font_mixing')     or {}).get('findings', []))
        + list((content.get('invisible_text') or {}).get('findings', []))
        + list((content.get('ocr_layer')      or {}).get('findings', []))
    )

    if all_f:
        rows = []
        for f in all_f:
            col = _RED if f.get('level') == 'critical' else _AMB
            rows.append([
                Paragraph(f'<b>Pag.{f.get("page","?")}</b>',
                          _ps(f'cp{id(f)&0xfff}', fontName='Helvetica-Bold',
                              fontSize=8, leading=13,
                              textColor=HexColor(col))),
                Paragraph(f.get('human', ''), S_FIND_TXT),
            ])
        t = Table(rows, colWidths=[CW * 0.10, CW * 0.90])
        t.setStyle(TableStyle([
            ('BACKGROUND',    (0, 0), (-1, -1), HexColor(_L)),
            ('VALIGN',        (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING',   (0, 0), (-1, -1), 8),
            ('RIGHTPADDING',  (0, 0), (-1, -1), 8),
            ('TOPPADDING',    (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LINEBELOW',     (0, 0), (-1, -2), 0.3, HexColor(_BD)),
            ('BOX',           (0, 0), (-1, -1), 0.5, HexColor(_BD)),
        ]))
        story.append(Spacer(1, 4))
        story.append(t)
    else:
        story.append(Spacer(1, 4))
        story.append(_notice('Sin indicios de manipulacion de contenido.'))

    return story


def _ai_section(ai: dict, num: str) -> list:
    story: list = [Spacer(1, 0.1 * cm), _sec(num, 'Analisis de Inteligencia Artificial')]

    fc = ai.get('fraud_color', 'green')
    label = (
        'Sin indicios de fraude'                 if fc == 'green'  else
        'Posibles indicios de fraude (moderado)' if fc == 'yellow' else
        'Indicios significativos de fraude'
    )
    labels = ai.get('detected_labels') or []
    pairs  = [
        ('Resultado',    label),
        ('Score IA',     str(ai.get('fraud_score', 'No disponible'))),
    ]
    if labels:
        pairs.append(('Indicadores', ', '.join(labels)))

    story.append(Spacer(1, 4))
    story.append(_kv(pairs))
    return story


# ── Función pública ────────────────────────────────────────────────────────────

def generate_pdf(result: dict) -> bytes:
    """Genera el informe PDF de DocVerify y retorna los bytes."""
    buf = BytesIO()

    frame = Frame(
        MARGIN,
        FTR_H + 0.25 * cm,
        CW,
        PH - HDR_H - FTR_H - 0.5 * cm,
        leftPadding=0, rightPadding=0,
        topPadding=0.3 * cm, bottomPadding=0,
    )
    doc = BaseDocTemplate(
        buf, pagesize=A4,
        leftMargin=MARGIN, rightMargin=MARGIN,
        topMargin=HDR_H + 0.4 * cm,
        bottomMargin=FTR_H + 0.25 * cm,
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

    s = []  # story

    # ── Encabezado del documento ───────────────────────────────────────────────
    s.append(Paragraph('INFORME DE VERIFICACION FORENSE', S_DOC_TITLE))
    s.append(Spacer(1, 2))
    s.append(Paragraph(
        f'{result.get("filename", "")}  &nbsp;·&nbsp;  '
        f'{result.get("filetype", "")}  &nbsp;·&nbsp;  '
        f'{result.get("filesize", "")}',
        S_FILE_INFO,
    ))
    s.append(Spacer(1, 8))
    s.append(_hr(thickness=1.0, color=_BLU))
    s.append(Spacer(1, 4))

    # ── Puntuación de autenticidad ─────────────────────────────────────────────
    s.append(Paragraph('<b>PUNTUACION DE AUTENTICIDAD</b>', S_SEC))
    s.append(Spacer(1, 4))
    s.extend(_score_paragraphs(score))
    s.append(Spacer(1, 8))
    s.append(_hr())
    s.append(Spacer(1, 4))

    # ── Resumen ejecutivo ──────────────────────────────────────────────────────
    s.append(Paragraph('<b>RESUMEN EJECUTIVO</b>', S_SEC))
    s.append(Spacer(1, 4))
    s.append(Paragraph(
        _exec_summary(score, len(critical), len(warnings), len(ok_items)),
        S_BODY,
    ))
    s.append(Spacer(1, 10))
    s.append(_hr())

    # ── Sección 1: Alertas críticas ────────────────────────────────────────────
    s.append(Spacer(1, 0.1 * cm))
    s.append(_sec('1', 'Alertas Criticas', _RED))
    s.append(Spacer(1, 4))
    if critical:
        s.append(_alert_tbl(critical, _RED, _RED_BG))
    else:
        s.append(_notice('No se detectaron alertas criticas en este documento.'))

    # ── Sección 2: Advertencias ────────────────────────────────────────────────
    s.append(Spacer(1, 0.25 * cm))
    s.append(_sec('2', 'Advertencias', _AMB))
    s.append(Spacer(1, 4))
    if warnings:
        s.append(_alert_tbl(warnings, _AMB, _AMB_BG))
    else:
        s.append(_notice('No se detectaron advertencias en este documento.'))

    # ── Sección 3: Verificaciones correctas ───────────────────────────────────
    s.append(Spacer(1, 0.25 * cm))
    s.append(_sec('3', 'Verificaciones Correctas', _GRN))
    s.append(Spacer(1, 4))
    if ok_items:
        s.append(_alert_tbl(ok_items, _GRN, _GRN_BG))
    else:
        s.append(_notice('No se registraron verificaciones correctas.'))

    s.append(Spacer(1, 10))
    s.append(_hr())

    # ── Sección 4: Análisis estructural ───────────────────────────────────────
    if deep:
        s.extend(_deep_section(deep, '4'))
    else:
        s.append(Spacer(1, 0.1 * cm))
        s.append(_sec('4', 'Analisis Estructural Profundo'))
        s.append(Spacer(1, 4))
        s.append(_notice('Analisis estructural no disponible para este tipo de archivo.'))

    s.append(Spacer(1, 10))
    s.append(_hr())

    # ── Sección 5: Manipulación de contenido ──────────────────────────────────
    if content:
        s.extend(_content_section(content, '5'))
    else:
        s.append(Spacer(1, 0.1 * cm))
        s.append(_sec('5', 'Deteccion de Manipulacion de Contenido'))
        s.append(Spacer(1, 4))
        s.append(_notice('Analisis de contenido no disponible para este tipo de archivo.'))

    s.append(Spacer(1, 10))
    s.append(_hr())

    # ── Sección 6: Análisis de IA ──────────────────────────────────────────────
    if ai:
        s.extend(_ai_section(ai, '6'))
    else:
        s.append(Spacer(1, 0.1 * cm))
        s.append(_sec('6', 'Analisis de Inteligencia Artificial'))
        s.append(Spacer(1, 4))
        s.append(_notice('Analisis de IA no disponible para este documento.'))

    s.append(Spacer(1, 10))
    s.append(_hr())

    # ── Sección 7: Propiedades técnicas ───────────────────────────────────────
    s.append(Spacer(1, 0.1 * cm))
    s.append(_sec('7', 'Propiedades Tecnicas del Documento'))
    s.append(Spacer(1, 4))
    if meta:
        s.append(_kv([(m.get('k', ''), m.get('v', '')) for m in meta]))
    else:
        s.append(_notice('No se encontraron propiedades de metadatos en este archivo.'))

    s.append(Spacer(1, 0.5 * cm))

    doc.build(s)
    return buf.getvalue()
