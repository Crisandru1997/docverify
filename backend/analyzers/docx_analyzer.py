import hashlib
import os
from datetime import datetime

from docx import Document
from .score_calculator import calculate_score, strip_deductions

MONTHS_ES = [
    'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
    'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre',
]

SHORT_MONTHS = [
    'ene', 'feb', 'mar', 'abr', 'may', 'jun',
    'jul', 'ago', 'sep', 'oct', 'nov', 'dic',
]


def _fmt_short(dt):
    if not dt:
        return "—"
    return f"{dt.day} {SHORT_MONTHS[dt.month - 1]} {dt.year}, {dt.hour:02d}:{dt.minute:02d}"


def analyze_docx(file_path, filename):
    import zipfile
    # ZIP bomb protection: reject if uncompressed content exceeds 100 MB
    with zipfile.ZipFile(file_path) as z:
        if sum(i.file_size for i in z.infolist()) > 100 * 1024 * 1024:
            raise ValueError("Archivo demasiado grande al descomprimir")

    doc = Document(file_path)
    props = doc.core_properties

    file_size = os.path.getsize(file_path)
    with open(file_path, "rb") as f:
        md5 = hashlib.md5(f.read()).hexdigest()

    author = (props.author or "").strip()
    last_modified_by = (props.last_modified_by or "").strip()
    created = props.created          # datetime or None
    modified = props.modified        # datetime or None
    revision = props.revision        # int or None
    app_name = (getattr(props, "identifier", "") or "").strip()

    # Try reading app name from settings
    try:
        from docx.oxml.ns import qn
        app_el = doc.element.find(
            ".//{http://schemas.openxmlformats.org/officeDocument/2006/extended-properties}Application"
        )
        app_name = app_el.text.strip() if app_el is not None else app_name
    except Exception:
        pass

    critical = []
    warnings = []
    ok = []

    # Author vs last modifier mismatch
    if author and last_modified_by:
        a_norm = author.lower().strip()
        m_norm = last_modified_by.lower().strip()
        if a_norm != m_norm and a_norm not in m_norm and m_norm not in a_norm:
            warnings.append({
                "label": "Último editor distinto al autor",
                "desc": (
                    f'El campo "Author" ({author}) no coincide con quien realizó la última '
                    f"modificación ({last_modified_by}). El documento pudo haber sido editado por otra persona."
                ),
                "deduction": 12,
            })
        else:
            ok.append({
                "label": "Autor consistente",
                "desc": f"El autor y el último editor coinciden: {author}.",
            })

    # Missing author
    if not author:
        warnings.append({
            "label": "Campo de autor vacío",
            "desc": "El campo 'Author' no está definido en las propiedades del documento.",
            "deduction": 5,
        })
    else:
        ok.append({"label": "Autor registrado", "desc": f"Autor: {author}."})

    # Date consistency
    if created and modified:
        if modified < created:
            critical.append({
                "label": "Fecha de modificación anterior a creación",
                "desc": (
                    f"La fecha de modificación ({_fmt_short(modified)}) es anterior a la fecha "
                    f"de creación ({_fmt_short(created)}), lo que indica manipulación de metadatos."
                ),
                "deduction": 25,
            })
        else:
            delta_days = (modified - created).days
            if delta_days > 365:
                warnings.append({
                    "label": "Brecha temporal inusual",
                    "desc": (
                        f"Han pasado {delta_days} días entre la creación y la última modificación. "
                        "Esto puede ser normal, pero merece revisión."
                    ),
                    "deduction": 8,
                })
            else:
                ok.append({
                    "label": "Coherencia de fechas",
                    "desc": f"Creado el {_fmt_short(created)}, modificado el {_fmt_short(modified)}.",
                })

    # High revision count
    if revision is not None:
        try:
            rev_int = int(revision)
            if rev_int > 100:
                warnings.append({
                    "label": "Alto número de revisiones",
                    "desc": (
                        f"El documento registra {rev_int} revisiones. Un número excesivamente alto "
                        "puede indicar ediciones repetidas o inconsistencias en el historial."
                    ),
                    "deduction": 8,
                })
            else:
                ok.append({
                    "label": "Historial de revisiones",
                    "desc": f"El documento tiene {rev_int} revisión(es) registradas.",
                })
        except (TypeError, ValueError):
            pass

    # Hash integrity
    ok.append({
        "label": "Integridad del archivo",
        "desc": f"Hash MD5 calculado: {md5[:8]}…",
    })
    ok.append({
        "label": "Estructura DOCX válida",
        "desc": "python-docx abrió el documento sin errores estructurales.",
    })

    score = calculate_score(critical, warnings)

    meta_list = []
    if author:
        meta_list.append({"k": "Autor", "v": author})
    if last_modified_by:
        meta_list.append({"k": "Último editor", "v": last_modified_by})
    if app_name:
        meta_list.append({"k": "Aplicación", "v": app_name})
    if created:
        meta_list.append({"k": "Fecha de creación", "v": _fmt_short(created)})
    if modified:
        meta_list.append({"k": "Última modificación", "v": _fmt_short(modified)})
    if revision is not None:
        meta_list.append({"k": "Revisiones", "v": str(revision)})
    meta_list.append({"k": "Tamaño", "v": f"{file_size / 1048576:.1f} MB"})

    raw = [
        {"f": "File:FileName",              "v": filename,                      "s": "Sistema"},
        {"f": "File:FileSize",              "v": f"{file_size:,} bytes",        "s": "Sistema"},
        {"f": "File:MD5",                   "v": md5,                           "s": "hashlib"},
        {"f": "CoreProperties:Author",      "v": author or "—",                 "s": "python-docx"},
        {"f": "CoreProperties:LastModBy",   "v": last_modified_by or "—",       "s": "python-docx"},
        {"f": "CoreProperties:Created",     "v": str(created) if created else "—", "s": "python-docx"},
        {"f": "CoreProperties:Modified",    "v": str(modified) if modified else "—", "s": "python-docx"},
        {"f": "CoreProperties:Revision",    "v": str(revision) if revision is not None else "—", "s": "python-docx"},
        {"f": "AppProperties:Application",  "v": app_name or "—",              "s": "python-docx"},
    ]

    now = datetime.now()
    scanned = f"{now.day} de {MONTHS_ES[now.month - 1]} de {now.year}, {now.hour:02d}:{now.minute:02d}"

    return {
        "filename": filename,
        "filesize": f"{file_size / 1048576:.1f} MB",
        "filetype": "DOCX",
        "pages": 1,
        "score": score,
        "scanned": scanned,
        "critical": strip_deductions(critical),
        "warnings": strip_deductions(warnings),
        "ok": ok,
        "meta": meta_list,
        "raw": raw,
    }
