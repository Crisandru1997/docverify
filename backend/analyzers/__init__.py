import os

from .pdf_analyzer import analyze_pdf
from .docx_analyzer import analyze_docx
from .image_analyzer import analyze_image


def analyze_file(file_path, filename):
    ext = os.path.splitext(filename)[1].lower()
    if ext == ".pdf":
        return analyze_pdf(file_path, filename)
    elif ext in (".docx", ".doc"):
        return analyze_docx(file_path, filename)
    elif ext in (".jpg", ".jpeg", ".png", ".tiff", ".tif"):
        return analyze_image(file_path, filename)
    else:
        return {
            "filename": filename,
            "filesize": f"{os.path.getsize(file_path) / 1048576:.1f} MB",
            "filetype": ext.lstrip(".").upper(),
            "pages": 0,
            "score": 50,
            "scanned": "—",
            "critical": [],
            "warnings": [{"label": "Tipo de archivo no soportado", "desc": f"No hay un analizador específico para archivos {ext}."}],
            "ok": [],
            "meta": [],
            "raw": [],
        }
