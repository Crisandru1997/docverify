import fitz  # PyMuPDF
import hashlib
import os
import re
from datetime import datetime

from .score_calculator import calculate_score, strip_deductions

MONTHS_ES = [
    'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
    'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre',
]

SHORT_MONTHS = [
    'ene', 'feb', 'mar', 'abr', 'may', 'jun',
    'jul', 'ago', 'sep', 'oct', 'nov', 'dic',
]


def _parse_pdf_date(s):
    if not s:
        return None
    s = re.sub(r"^D:", "", s).strip()
    m = re.match(r"(\d{4})(\d{2})(\d{2})(\d{2})(\d{2})(\d{2})", s)
    if m:
        try:
            return datetime(
                int(m.group(1)), int(m.group(2)), int(m.group(3)),
                int(m.group(4)), int(m.group(5)), int(m.group(6)),
            )
        except ValueError:
            return None
    return None


def _fmt_short(dt):
    if not dt:
        return "—"
    return f"{dt.day} {SHORT_MONTHS[dt.month - 1]} {dt.year}, {dt.hour:02d}:{dt.minute:02d}"


def _fmt_es(dt):
    if not dt:
        return "—"
    return f"{dt.day} de {MONTHS_ES[dt.month - 1]} de {dt.year}, {dt.hour:02d}:{dt.minute:02d}"


def analyze_pdf(file_path, filename):
    doc = fitz.open(file_path)
    meta = doc.metadata or {}

    file_size = os.path.getsize(file_path)
    with open(file_path, "rb") as f:
        md5 = hashlib.md5(f.read()).hexdigest()

    create_dt = _parse_pdf_date(meta.get("creationDate", ""))
    mod_dt = _parse_pdf_date(meta.get("modDate", ""))

    author = meta.get("author", "").strip()
    creator = meta.get("creator", "").strip()
    producer = meta.get("producer", "").strip()
    subject = meta.get("subject", "").strip()
    pdf_version = doc.pdf_version() if hasattr(doc, "pdf_version") else None

    page_count = len(doc)

    # --- Detect digital signatures ---
    has_signature = False
    signer_name = ""
    try:
        for page in doc:
            for widget in page.widgets() or []:
                if widget.field_type == fitz.PDF_WIDGET_TYPE_SIGNATURE:
                    has_signature = True
                    val = widget.field_value or ""
                    if val and isinstance(val, str):
                        signer_name = val
    except Exception:
        pass

    # --- Detect OCG / hidden layers ---
    try:
        ocgs = doc.get_ocgs() or {}
        hidden_layer_count = sum(1 for v in ocgs.values() if not v.get("on", True))
        total_layers = len(ocgs)
    except Exception:
        hidden_layer_count = 0
        total_layers = 0

    # --- Detect incremental saves (possible tamper indicator) ---
    raw_bytes = open(file_path, "rb").read()
    incremental_saves = raw_bytes.count(b"%%EOF") - 1

    critical = []
    warnings = []
    ok = []

    # Modification after signature
    if has_signature and create_dt and mod_dt:
        delta = (mod_dt - create_dt).total_seconds()
        if delta > 3600:
            hours = int(delta / 3600)
            critical.append({
                "label": "Modificación posterior a la firma",
                "desc": (
                    f"La fecha de modificación es {hours} hora(s) posterior a la creación del documento firmado. "
                    "El documento pudo haber sido alterado después de firmarse."
                ),
                "deduction": 30,
            })
        else:
            ok.append({
                "label": "Sin modificación post-firma",
                "desc": "No se detectaron cambios significativos después de la firma electrónica.",
            })

    # Hidden layers
    if hidden_layer_count > 0:
        critical.append({
            "label": "Capas de objetos ocultos detectadas",
            "desc": (
                f"Se detectaron {hidden_layer_count} capa(s) oculta(s) en el PDF. "
                "Esto puede indicar que se ocultó contenido original antes de imprimir o firmar."
            ),
            "deduction": 20,
        })
    elif total_layers > 0:
        ok.append({
            "label": "Capas visibles",
            "desc": f"El documento contiene {total_layers} capa(s), todas visibles.",
        })

    # Author vs signer mismatch
    if has_signature and author and signer_name:
        author_norm = author.lower().replace(".", "").replace(" ", "")
        signer_norm = signer_name.lower().replace(".", "").replace(" ", "")
        if author_norm != signer_norm and not (author_norm in signer_norm or signer_norm in author_norm):
            warnings.append({
                "label": "Autor no coincide con firmante",
                "desc": (
                    f'El campo "Author" del PDF ({author}) no coincide con el nombre del '
                    f"firmante digital registrado ({signer_name})."
                ),
                "deduction": 15,
            })
        else:
            ok.append({
                "label": "Autor coincide con firmante",
                "desc": f"El autor del documento ({author}) coincide con el firmante registrado.",
            })

    # Incremental saves (potential tampering)
    if incremental_saves > 0:
        warnings.append({
            "label": "Guardados incrementales detectados",
            "desc": (
                f"Se encontraron {incremental_saves} guardado(s) incremental(es). "
                "Cada guardado puede representar una edición posterior a la creación original."
            ),
            "deduction": 12,
        })

    # Software inconsistency
    if creator and producer:
        creator_lower = creator.lower()
        producer_lower = producer.lower()
        is_word = "word" in creator_lower or "microsoft" in creator_lower
        is_pdfa = "pdf/a" in subject.lower() if subject else False
        if is_word and is_pdfa:
            warnings.append({
                "label": "Versión de software inconsistente",
                "desc": (
                    f"El documento declara ser PDF/A, un formato que {creator} no genera de forma nativa. "
                    "Posible conversión o modificación posterior."
                ),
                "deduction": 10,
            })

    # Date sanity
    if create_dt and mod_dt:
        if mod_dt < create_dt:
            warnings.append({
                "label": "Fecha de modificación anterior a creación",
                "desc": (
                    f"La fecha de modificación ({_fmt_short(mod_dt)}) es anterior a la de creación "
                    f"({_fmt_short(create_dt)}), lo cual es imposible y sugiere manipulación de metadatos."
                ),
                "deduction": 20,
            })
        else:
            ok.append({
                "label": "Coherencia de fechas",
                "desc": "La fecha de modificación es posterior o igual a la de creación.",
            })

    # Missing author
    if not author:
        warnings.append({
            "label": "Campo de autor vacío",
            "desc": "El campo 'Author' no está definido en los metadatos del documento.",
            "deduction": 5,
        })
    else:
        ok.append({"label": "Autor registrado", "desc": f"Autor del documento: {author}."})

    # Hash integrity (always OK — we just computed it)
    ok.append({
        "label": "Integridad del archivo",
        "desc": f"Hash MD5 calculado correctamente: {md5[:8]}…",
    })

    # Structure
    ok.append({
        "label": "Estructura PDF válida",
        "desc": "PyMuPDF abrió el documento sin errores estructurales.",
    })

    from .score_calculator import calculate_score, strip_deductions

    score = calculate_score(critical, warnings)

    # --- Metadata list ---
    meta_list = []
    if author:
        meta_list.append({"k": "Autor", "v": author})
    if creator:
        meta_list.append({"k": "Aplicación", "v": creator})
    if producer:
        meta_list.append({"k": "Generado por", "v": producer})
    if create_dt:
        meta_list.append({"k": "Fecha de creación", "v": _fmt_short(create_dt)})
    if mod_dt:
        meta_list.append({"k": "Última modificación", "v": _fmt_short(mod_dt)})
    if pdf_version:
        meta_list.append({"k": "Versión PDF", "v": str(pdf_version)})
    meta_list.append({"k": "Páginas", "v": str(page_count)})
    if subject:
        meta_list.append({"k": "Asunto", "v": subject})
    meta_list.append({"k": "Cifrado", "v": "Sí" if doc.is_encrypted else "No"})
    meta_list.append({"k": "Firma digital", "v": "Sí" if has_signature else "No"})
    if has_signature and signer_name:
        meta_list.append({"k": "Firmante", "v": signer_name})
    meta_list.append({"k": "Capas ocultas", "v": str(hidden_layer_count)})
    meta_list.append({"k": "Guardados incrementales", "v": str(max(0, incremental_saves))})
    meta_list.append({"k": "Tamaño", "v": f"{file_size / 1048576:.1f} MB"})

    # --- Raw table ---
    raw = [
        {"f": "File:FileName",         "v": filename,                          "s": "Sistema"},
        {"f": "File:FileSize",          "v": f"{file_size:,} bytes",            "s": "Sistema"},
        {"f": "File:MD5",               "v": md5,                               "s": "hashlib"},
        {"f": "PDF:PDFVersion",         "v": str(pdf_version) if pdf_version else "—", "s": "PyMuPDF"},
        {"f": "PDF:PageCount",          "v": str(page_count),                   "s": "PyMuPDF"},
        {"f": "PDF:Encrypted",          "v": str(doc.is_encrypted),             "s": "PyMuPDF"},
        {"f": "PDF:HiddenLayers",       "v": str(hidden_layer_count),           "s": "PyMuPDF"},
        {"f": "PDF:IncrementalSaves",   "v": str(max(0, incremental_saves)),    "s": "PyMuPDF"},
        {"f": "XMP:Creator",            "v": author or "—",                     "s": "XMP"},
        {"f": "XMP:CreatorTool",        "v": creator or "—",                    "s": "XMP"},
        {"f": "XMP:Producer",           "v": producer or "—",                   "s": "XMP"},
        {"f": "XMP:CreateDate",         "v": meta.get("creationDate", "—"),     "s": "XMP"},
        {"f": "XMP:ModifyDate",         "v": meta.get("modDate", "—"),          "s": "XMP"},
        {"f": "Signatures:Present",     "v": str(has_signature),                "s": "PyMuPDF"},
        {"f": "Signatures:SignerName",  "v": signer_name or "—",               "s": "PyMuPDF"},
    ]

    now = datetime.now()
    scanned = f"{now.day} de {MONTHS_ES[now.month - 1]} de {now.year}, {now.hour:02d}:{now.minute:02d}"

    return {
        "filename": filename,
        "filesize": f"{file_size / 1048576:.1f} MB",
        "filetype": "PDF",
        "pages": page_count,
        "score": score,
        "scanned": scanned,
        "critical": strip_deductions(critical),
        "warnings": strip_deductions(warnings),
        "ok": ok,
        "meta": meta_list,
        "raw": raw,
    }
