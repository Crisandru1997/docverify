import hashlib
import os
from datetime import datetime

from PIL import Image
from PIL.ExifTags import TAGS, GPSTAGS

Image.MAX_IMAGE_PIXELS = 50_000_000  # ~7000×7000 — bloquea decompression bombs
from .score_calculator import calculate_score, strip_deductions

MONTHS_ES = [
    'enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio',
    'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre',
]

EDITING_SOFTWARE = [
    "photoshop", "gimp", "lightroom", "capture one", "snapseed",
    "affinity", "pixelmator", "darktable", "rawtherapee",
]


def _fmt_exif_date(s):
    if not s:
        return "—"
    try:
        dt = datetime.strptime(s.split(".")[0], "%Y:%m:%d %H:%M:%S")
        SHORT = ['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic']
        return f"{dt.day} {SHORT[dt.month - 1]} {dt.year}, {dt.hour:02d}:{dt.minute:02d}"
    except ValueError:
        return s


def _get_exif(img):
    try:
        raw = img._getexif()
        if not raw:
            return {}
        return {TAGS.get(tag_id, str(tag_id)): val for tag_id, val in raw.items()}
    except Exception:
        return {}


def analyze_image(file_path, filename):
    img = Image.open(file_path)
    exif = _get_exif(img)

    file_size = os.path.getsize(file_path)
    with open(file_path, "rb") as f:
        md5 = hashlib.md5(f.read()).hexdigest()

    make = str(exif.get("Make", "")).strip()
    model = str(exif.get("Model", "")).strip()
    software = str(exif.get("Software", "")).strip()
    dt_original = str(exif.get("DateTimeOriginal", "")).strip()
    dt_modified = str(exif.get("DateTime", "")).strip()
    gps_info = exif.get("GPSInfo", {})

    critical = []
    warnings = []
    ok = []

    # Missing EXIF entirely
    if not exif:
        warnings.append({
            "label": "Metadatos EXIF ausentes",
            "desc": (
                "La imagen no contiene metadatos EXIF. Esto puede indicar que fueron eliminados "
                "deliberadamente o que la imagen fue generada/editada con herramientas que no preservan EXIF."
            ),
            "deduction": 12,
        })
    else:
        ok.append({"label": "EXIF presente", "desc": "La imagen contiene metadatos EXIF."})

    # Camera info
    if not make and not model:
        warnings.append({
            "label": "Sin información de cámara",
            "desc": "No se encontró marca ni modelo de cámara. Las fotos auténticas suelen contener esta información.",
            "deduction": 8,
        })
    else:
        ok.append({
            "label": "Información de cámara",
            "desc": f"{make} {model}".strip() + " registrado en EXIF.",
        })

    # Editing software
    if software and any(s in software.lower() for s in EDITING_SOFTWARE):
        warnings.append({
            "label": "Editada con software de retoque",
            "desc": (
                f"La imagen fue procesada con '{software}'. Esto puede indicar modificaciones "
                "posteriores a la captura original."
            ),
            "deduction": 15,
        })
    elif software:
        ok.append({"label": "Software registrado", "desc": f"La imagen registra el software: {software}."})

    # Date inconsistency
    if dt_original and dt_modified:
        try:
            fmt = "%Y:%m:%d %H:%M:%S"
            orig_dt = datetime.strptime(dt_original, fmt)
            mod_dt = datetime.strptime(dt_modified, fmt)
            delta = (mod_dt - orig_dt).total_seconds()
            if delta > 300:
                hours = int(delta / 3600)
                mins = int((delta % 3600) / 60)
                desc = f"{hours}h {mins}m" if hours > 0 else f"{mins} min"
                warnings.append({
                    "label": "Imagen modificada después de la captura",
                    "desc": (
                        f"La fecha DateTime ({_fmt_exif_date(dt_modified)}) es {desc} posterior a "
                        f"DateTimeOriginal ({_fmt_exif_date(dt_original)}), sugiriendo edición post-captura."
                    ),
                    "deduction": 12,
                })
            else:
                ok.append({
                    "label": "Fechas EXIF consistentes",
                    "desc": "Las fechas de captura y modificación EXIF son coherentes.",
                })
        except ValueError:
            pass
    elif not dt_original and not dt_modified:
        warnings.append({
            "label": "Sin fecha de captura",
            "desc": "No se encontró fecha de captura (DateTimeOriginal) en los metadatos EXIF.",
            "deduction": 6,
        })

    # GPS info
    if gps_info:
        ok.append({"label": "Geolocalización presente", "desc": "La imagen contiene datos GPS."})

    # Hash
    ok.append({"label": "Integridad del archivo", "desc": f"Hash MD5: {md5[:8]}…"})

    score = calculate_score(critical, warnings)

    meta_list = []
    if make:
        meta_list.append({"k": "Cámara (marca)", "v": make})
    if model:
        meta_list.append({"k": "Modelo", "v": model})
    if software:
        meta_list.append({"k": "Software", "v": software})
    if dt_original:
        meta_list.append({"k": "Fecha de captura", "v": _fmt_exif_date(dt_original)})
    if dt_modified:
        meta_list.append({"k": "Fecha de modificación", "v": _fmt_exif_date(dt_modified)})
    meta_list.append({"k": "Formato", "v": img.format or filename.split(".")[-1].upper()})
    meta_list.append({"k": "Dimensiones", "v": f"{img.width}×{img.height} px"})
    meta_list.append({"k": "Modo de color", "v": img.mode})
    meta_list.append({"k": "GPS", "v": "Sí" if gps_info else "No"})
    meta_list.append({"k": "Tamaño", "v": f"{file_size / 1048576:.1f} MB"})

    raw = [
        {"f": "File:FileName",          "v": filename,                              "s": "Sistema"},
        {"f": "File:FileSize",          "v": f"{file_size:,} bytes",                "s": "Sistema"},
        {"f": "File:MD5",               "v": md5,                                   "s": "hashlib"},
        {"f": "EXIF:Make",              "v": make or "—",                           "s": "Pillow"},
        {"f": "EXIF:Model",             "v": model or "—",                          "s": "Pillow"},
        {"f": "EXIF:Software",          "v": software or "—",                       "s": "Pillow"},
        {"f": "EXIF:DateTimeOriginal",  "v": dt_original or "—",                    "s": "Pillow"},
        {"f": "EXIF:DateTime",          "v": dt_modified or "—",                    "s": "Pillow"},
        {"f": "Image:Format",           "v": img.format or "—",                     "s": "Pillow"},
        {"f": "Image:Width",            "v": str(img.width),                        "s": "Pillow"},
        {"f": "Image:Height",           "v": str(img.height),                       "s": "Pillow"},
        {"f": "Image:Mode",             "v": img.mode,                              "s": "Pillow"},
        {"f": "GPS:Present",            "v": str(bool(gps_info)),                   "s": "Pillow"},
    ]

    now = datetime.now()
    scanned = f"{now.day} de {MONTHS_ES[now.month - 1]} de {now.year}, {now.hour:02d}:{now.minute:02d}"

    return {
        "filename": filename,
        "filesize": f"{file_size / 1048576:.1f} MB",
        "filetype": (img.format or filename.split(".")[-1]).upper(),
        "pages": 1,
        "score": score,
        "scanned": scanned,
        "critical": strip_deductions(critical),
        "warnings": strip_deductions(warnings),
        "ok": ok,
        "meta": meta_list,
        "raw": raw,
    }
