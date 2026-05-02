"""
DocVerify — Detección de Manipulación de Contenido en PDFs.

Tres señales de manipulación implementadas con PyMuPDF:

  Señal 1 — Mezcla de fuentes en bloques de texto
    Detecta cambios de familia tipográfica dentro de una misma línea,
    especialmente en contenido numérico (montos, fechas, IDs). Basado en
    "PDF glyph positioning forensics font mixing detection".

  Señal 2 — Texto invisible o semioculto
    Busca texto con render mode 3 (vía page.get_texttrace()), color blanco
    sobre fondo blanco, texto fuera de los límites visibles de la página,
    y fuentes con tamaño casi cero.

  Señal 3 — Inconsistencia en capa de texto OCR
    En PDFs con imágenes + texto superpuesto, detecta cambios de fuente
    dentro de la capa OCR que sugieren edición manual post-escaneo.
    Omitida para documentos tipo "scanned" (solo imagen, sin capa editable).
"""
import math
import os
import re
from collections import Counter

try:
    import fitz
    _FITZ = True
except ImportError:
    _FITZ = False


# ── Constantes ─────────────────────────────────────────────────────────────────

MAX_PAGES          = 25     # máximo de páginas analizadas (rendimiento)
SIZE_TOL_STRICT    = 1.5    # puntos — variación permitida en docs nativos
SIZE_TOL_PERMISSIVE = 3.5   # puntos — variación permitida en docs mixtos/escaneados
WHITE_THRESHOLD    = 240    # valor RGB ≥ este en los 3 canales = blanco/casi-blanco

# Patrón de contenido sensible: montos, fechas, IDs, porcentajes
_SENSITIVE = re.compile(r'\d[\d.,/$€%:/-]{1,}|\b\d{4,}\b')

# Sufijos tipográficos a normalizar (para extraer familia base)
_FONT_SUFFIX = re.compile(
    r'[-,+]?(Bold|Italic|BoldItalic|BoldOblique|ItalicBold|Oblique|Regular|'
    r'Medium|Light|Thin|Heavy|Black|Narrow|Condensed|Extended|Display|Mono|'
    r'MT|PS|LT|BT|Roman|Neue|Pro|Web|Sans|Serif).*',
    flags=re.IGNORECASE,
)
# Prefijo de subset embebido: "ABCDEF+"
_SUBSET_PREFIX = re.compile(r'^[A-Z]{6}\+')


def _font_family(name: str) -> str:
    """Normaliza el nombre de fuente a su familia base."""
    n = _SUBSET_PREFIX.sub('', name)    # quita "ABCDEF+"
    n = n.split(',')[0]                  # "Arial,Bold" → "Arial"
    n = _FONT_SUFFIX.sub('', n).strip()  # quita "Bold", "Italic", etc.
    return n or name


def _is_near_white(color: int) -> bool:
    """True si el color RGB es blanco o casi-blanco."""
    r = (color >> 16) & 0xFF
    g = (color >> 8)  & 0xFF
    b =  color        & 0xFF
    return r >= WHITE_THRESHOLD and g >= WHITE_THRESHOLD and b >= WHITE_THRESHOLD


def _bg_color_at(page, span_bbox: tuple) -> tuple[int, int, int]:
    """
    Devuelve el color (r, g, b) del fondo más prominente bajo span_bbox,
    buscando el rectángulo relleno con mayor solapamiento en page.get_drawings().
    Si no se encuentra ninguno, asume blanco (fondo por defecto del PDF).
    """
    try:
        span_rect = fitz.Rect(span_bbox)
        span_area = span_rect.get_area()
        if span_area <= 0:
            return (255, 255, 255)
        best_overlap = 0.0
        best_color: tuple[int, int, int] | None = None
        for d in page.get_drawings():
            fill = d.get("fill")
            if not fill or len(fill) < 3:
                continue
            draw_rect = fitz.Rect(d.get("rect", (0, 0, 0, 0)))
            overlap   = draw_rect & span_rect
            if overlap.is_empty:
                continue
            area = overlap.get_area()
            if area > best_overlap:
                best_overlap = area
                best_color   = (int(fill[0] * 255), int(fill[1] * 255), int(fill[2] * 255))
        return best_color if best_color is not None else (255, 255, 255)
    except Exception:
        return (255, 255, 255)


def _color_distance(text_color: int, bg: tuple[int, int, int]) -> float:
    """
    Distancia euclidiana en espacio RGB entre el color del texto y el del fondo.
    Máximo teórico ≈ 441 (negro vs blanco).
    Valores < 50 indican contraste prácticamente nulo (texto invisible).
    """
    tr = (text_color >> 16) & 0xFF
    tg = (text_color >> 8)  & 0xFF
    tb =  text_color        & 0xFF
    br, bg_g, bb = bg
    return math.sqrt((tr - br) ** 2 + (tg - bg_g) ** 2 + (tb - bb) ** 2)


def _quick_doc_type(doc) -> str:
    """Detección rápida de tipo de documento para ajustar umbrales."""
    if doc is None:
        return "native"
    sample = min(doc.page_count, 5)
    img_score = 0.0
    for i in range(sample):
        try:
            page  = doc[i]
            text  = page.get_text().strip()
            imgs  = page.get_images(full=False)
            if imgs and len(text) < 80:
                img_score += 1.0
            elif imgs:
                img_score += 0.35
        except Exception:
            pass
    ratio = img_score / sample if sample else 0
    if ratio >= 0.65:
        return "scanned"
    if ratio >= 0.25:
        return "mixed"
    return "native"


# ── Señal 1: Mezcla de fuentes ─────────────────────────────────────────────────

def _signal_font_mixing(doc, doc_type: str) -> dict:
    """
    Detecta cambios de familia tipográfica dentro de la misma línea.
    Para documentos escaneados, usa umbral muy permisivo (OCR genera variaciones).
    """
    findings:   list[dict] = []
    deduction:  int        = 0

    is_scanned  = doc_type == "scanned"
    size_tol    = SIZE_TOL_PERMISSIVE if doc_type in ("scanned", "mixed") else SIZE_TOL_STRICT

    # Contador para no saturar con el mismo problema en todo el doc
    crit_count = 0
    warn_count = 0

    for page_idx in range(min(doc.page_count, MAX_PAGES)):
        try:
            page   = doc[page_idx]
            blocks = page.get_text("dict")["blocks"]

            for block in blocks:
                if block.get("type") != 0:
                    continue
                for line in block.get("lines", []):
                    spans = [s for s in line.get("spans", []) if s.get("text", "").strip()]
                    if len(spans) < 2:
                        continue

                    families   = [_font_family(s["font"]) for s in spans]
                    sizes      = [s["size"] for s in spans]
                    line_text  = "".join(s["text"] for s in spans)

                    unique_fam = set(families)
                    size_range = max(sizes) - min(sizes) if sizes else 0

                    has_multi  = len(unique_fam) > 1
                    has_size   = size_range > size_tol

                    if not has_multi and not has_size:
                        continue

                    # Escaneados: solo reportar si es muy extremo
                    if is_scanned and len(unique_fam) <= 2 and size_range <= 4.5:
                        continue

                    is_sensitive = bool(_SENSITIVE.search(line_text))
                    preview      = line_text.strip()[:70]

                    if has_multi and is_sensitive and crit_count < 8:
                        crit_count += 1
                        deduction  += 12
                        findings.append({
                            "level":      "critical",
                            "page":       page_idx + 1,
                            "line_text":  preview,
                            "fonts":      list(unique_fam),
                            "is_numeric": True,
                            "human": (
                                f"Página {page_idx + 1} — Línea con números o montos que usa fuentes distintas "
                                f"dentro de la misma línea: «{preview}». "
                                "Este es uno de los patrones más frecuentes cuando alguien reemplaza un valor "
                                "copiando y pegando texto de otro documento: la fuente original y la nueva son distintas."
                            ),
                        })
                    elif (has_multi or has_size) and warn_count < 6:
                        warn_count += 1
                        deduction  += 4
                        fonts_str  = ", ".join(list(unique_fam)[:3])
                        findings.append({
                            "level":      "warning",
                            "page":       page_idx + 1,
                            "line_text":  preview,
                            "fonts":      list(unique_fam),
                            "is_numeric": is_sensitive,
                            "human": (
                                f"Página {page_idx + 1} — La línea «{preview}» "
                                f"combina {'fuentes distintas' if has_multi else 'tamaños distintos'} "
                                f"({fonts_str}). Puede ser edición manual de un fragmento de texto."
                            ),
                        })
        except Exception:
            pass

    return {
        "count":           len(findings),
        "findings":        findings,
        "score_deduction": min(deduction, 22),
    }


# ── Señal 2: Texto invisible / semioculto ─────────────────────────────────────

def _signal_invisible_text(doc) -> dict:
    """
    Detecta texto que no es visible para el lector pero existe en el archivo.
    Usa page.get_texttrace() para render mode 3 (invisible) y
    page.get_text("dict") para color blanco y texto fuera de límites.
    """
    findings:        list[dict] = []
    deduction:       int        = 0
    pages_affected:  set[int]   = set()

    for page_idx in range(min(doc.page_count, MAX_PAGES)):
        try:
            page      = doc[page_idx]
            page_rect = page.rect

            # ── Método A: render mode 3 via get_texttrace() ──
            try:
                for trace_span in page.get_texttrace():
                    if trace_span.get("type") != 3:  # 3 = invisible render mode
                        continue
                    chars = trace_span.get("chars", [])
                    text  = "".join(chr(c["c"]) for c in chars if 31 < c["c"] < 65536).strip()
                    if not text or len(text) < 2:
                        continue
                    pages_affected.add(page_idx + 1)
                    findings.append({
                        "level": "critical",
                        "page":  page_idx + 1,
                        "text_preview": text[:60],
                        "reason": "render mode invisible (texto que no se muestra al imprimir ni al ver)",
                        "human": (
                            f"Página {page_idx + 1} — Se detectó texto invisible con modo de renderizado oculto: "
                            f"«{text[:50]}». Este texto existe dentro del archivo pero no aparece al verlo o imprimirlo. "
                            "Es una técnica usada para ocultar información o manipular el contenido indexable del documento."
                        ),
                    })
            except Exception:
                pass  # get_texttrace puede no estar disponible en todas las versiones

            # ── Método B: color blanco y texto fuera de límites ──
            for block in page.get_text("dict").get("blocks", []):
                if block.get("type") != 0:
                    continue
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        text = span.get("text", "").strip()
                        if not text or len(text) < 2:
                            continue

                        color  = span.get("color", 0)
                        size   = span.get("size", 12)
                        origin = span.get("origin", (0, 0))
                        reason = None

                        if _is_near_white(color):
                            # Solo alertar si el texto no contrasta con su fondo real.
                            # Blanco sobre negro/azul/verde oscuro = visible = no alertar.
                            bg = _bg_color_at(page, span.get("bbox", (0, 0, 0, 0)))
                            if _color_distance(color, bg) >= 50:
                                continue
                            reason = "texto de color muy similar al fondo (prácticamente invisible)"

                        elif (origin[0] < page_rect.x0 - 15 or
                              origin[0] > page_rect.x1 + 15 or
                              origin[1] < page_rect.y0 - 15 or
                              origin[1] > page_rect.y1 + 15):
                            reason = "texto ubicado fuera del área visible de la página"

                        elif size < 0.5:
                            reason = f"fuente con tamaño casi cero ({size:.2f}pt)"

                        if reason:
                            pages_affected.add(page_idx + 1)
                            findings.append({
                                "level": "critical",
                                "page":  page_idx + 1,
                                "text_preview": text[:60],
                                "reason": reason,
                                "human": (
                                    f"Página {page_idx + 1} — Texto oculto detectado: «{text[:45]}». "
                                    f"Está oculto porque tiene {reason}. "
                                    "Aunque no se ve, este texto existe en el archivo y puede usarse "
                                    "para manipular búsquedas, auditorías automáticas o análisis de IA."
                                ),
                            })
        except Exception:
            pass

    deduction = min(len(pages_affected) * 15, 30)

    return {
        "count":           len(findings),
        "pages_affected":  sorted(pages_affected),
        "findings":        findings[:12],  # tope para no saturar
        "score_deduction": deduction,
    }


# ── Señal 3: Inconsistencia en capa OCR ───────────────────────────────────────

def _signal_ocr_layer(doc) -> dict:
    """
    Detecta edición manual de la capa de texto OCR en PDFs con imágenes.
    Un documento escaneado+OCR legítimo usa una fuente consistente en toda
    la capa de texto. Cambios de fuente dentro de esa capa sugieren edición.
    """
    findings:        list[dict] = []
    deduction:       int        = 0
    ocr_pages:       list[int]  = []

    for page_idx in range(min(doc.page_count, MAX_PAGES)):
        try:
            page = doc[page_idx]

            # Necesitamos imágenes en la página para que sea relevante
            img_infos = page.get_image_info()
            if not img_infos:
                continue

            img_bboxes = [fitz.Rect(i["bbox"]) for i in img_infos if i.get("bbox")]
            if not img_bboxes:
                continue

            # Reunir spans de texto que se superponen a imágenes
            ocr_spans: list[dict] = []
            for block in page.get_text("dict").get("blocks", []):
                if block.get("type") != 0:
                    continue
                for line in block.get("lines", []):
                    for span in line.get("spans", []):
                        text = span.get("text", "").strip()
                        if not text:
                            continue
                        span_rect = fitz.Rect(span["bbox"])
                        # Comprobar si el span se superpone con alguna imagen
                        if any(not (img_bbox & span_rect).is_empty for img_bbox in img_bboxes):
                            ocr_spans.append(span)

            if len(ocr_spans) < 6:
                continue  # Muy pocos spans para análisis confiable

            ocr_pages.append(page_idx + 1)

            # Analizar consistencia de fuentes dentro de la capa OCR
            families    = [_font_family(s["font"]) for s in ocr_spans]
            sizes       = [round(s["size"], 1) for s in ocr_spans]
            fam_counter = Counter(families)
            dominant    = fam_counter.most_common(1)[0][0]
            minority    = [f for f in families if f != dominant]

            size_range  = max(sizes) - min(sizes) if sizes else 0

            # Fuentes distintas en capa OCR con mismo tamaño = edición manual
            if len(set(families)) > 1 and size_range < 1.5:
                minority_texts = [
                    s["text"][:30] for s in ocr_spans
                    if _font_family(s["font"]) != dominant
                ][:4]
                deduction += 18
                findings.append({
                    "level": "critical",
                    "page":  page_idx + 1,
                    "dominant_font":  dominant,
                    "minority_fonts": list(set(minority)),
                    "text_examples":  minority_texts,
                    "human": (
                        f"Página {page_idx + 1} — La capa de texto superpuesta sobre la imagen usa "
                        f"{len(set(families))} fuentes diferentes del mismo tamaño. "
                        f"La fuente principal es '{dominant}', pero fragmentos como "
                        f"«{' / '.join(minority_texts[:2])}» usan fuentes distintas. "
                        "En un documento escaneado auténtico, la capa OCR usa una sola fuente. "
                        "La mezcla de fuentes indica que parte del texto fue reemplazado manualmente."
                    ),
                })

        except Exception:
            pass

    return {
        "ocr_pages_detected": ocr_pages,
        "count":              len(findings),
        "findings":           findings,
        "score_deduction":    min(deduction, 25),
    }


# ── API pública ────────────────────────────────────────────────────────────────

def analyze_content_manipulation(
    path: str,
    filename: str,
    doc_type: str | None = None,
) -> dict | None:
    """
    Analiza el PDF en busca de señales de manipulación de contenido.
    Devuelve None para no-PDFs o si PyMuPDF no está disponible.
    """
    if not _FITZ:
        return None
    if os.path.splitext(filename)[1].lower() != ".pdf":
        return None

    try:
        doc = fitz.open(path)
        if not doc.is_pdf or doc.page_count == 0:
            return None
    except Exception:
        return None

    try:
        # Detectar tipo si no fue provisto
        effective_type = doc_type or _quick_doc_type(doc)

        sig1 = _signal_font_mixing(doc, effective_type)
        sig2 = _signal_invisible_text(doc)
        # Señal 3 omitida para docs puramente escaneados (no aplica)
        if effective_type == "scanned":
            sig3 = {"count": 0, "findings": [], "score_deduction": 0, "ocr_pages_detected": []}
        else:
            sig3 = _signal_ocr_layer(doc)

        total_deduction = min(
            sig1["score_deduction"] + sig2["score_deduction"] + sig3["score_deduction"],
            35,
        )
        has_findings = sig1["count"] > 0 or sig2["count"] > 0 or sig3["count"] > 0

        n_crit = (
            sum(1 for f in sig1["findings"] if f["level"] == "critical")
            + sig2["count"]
            + sum(1 for f in sig3["findings"] if f["level"] == "critical")
        )

        if n_crit >= 2:
            verdict, label = "manipulated", "Señales claras de manipulación de contenido"
        elif n_crit == 1 or has_findings:
            verdict, label = "suspicious",  "Indicios de posible manipulación"
        else:
            verdict, label = "clean",       "Sin indicios de manipulación de contenido"

        return {
            "verdict":        verdict,
            "verdict_label":  label,
            "score_deduction": total_deduction,
            "has_findings":   has_findings,
            "doc_type":       effective_type,
            "font_mixing":    sig1,
            "invisible_text": sig2,
            "ocr_layer":      sig3,
        }

    except Exception:
        return None
    finally:
        try:
            doc.close()
        except Exception:
            pass
