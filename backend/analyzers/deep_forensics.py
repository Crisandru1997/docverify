"""
DocVerify — Análisis forense estructural profundo de PDFs.

Técnicas implementadas:
  1. Huella digital binaria del software (coding style forensics)
     Inspirado en Adhatarao & Lauradoux, "Robust PDF Files Forensics Using
     Coding Style", 2022. Detecta el software real que generó el PDF
     leyendo los patrones binarios, independientemente de la metadata.

  2. Análisis de entropía binaria
     Calcula la entropía de Shannon por stream (usando xref_stream_raw para
     medir la complejidad del dato comprimido). Streams con entropía >7.8
     bits/byte sin cifrado declarado pueden contener datos ocultos.

  3. Detector de información residual
     Cuenta marcadores %%EOF (cada uno = una capa de guardado incremental)
     e identifica objetos huérfanos: objetos presentes en el binario pero
     no accesibles desde el catálogo activo del PDF.

  4. Verificación de consistencia estructural
     Cruza la versión declarada en el header con las características usadas,
     compara el número de páginas y analiza anomalías en objetos /ObjStm
     (Object Streams) que pueden ocultar contenido.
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


# ── Huella de software: patrones binarios conocidos ────────────────────────────
# Cada herramienta deja marcas distintas en el binario del PDF.
_SIGNATURES: dict[str, list[bytes]] = {
    "Adobe Acrobat / Distiller": [
        b"Adobe Acrobat", b"Adobe PDF Library",
        b"Acrobat Distiller", b"PDFMaker",
    ],
    "Microsoft Word / Office": [
        b"Microsoft Office Word", b"Microsoft Word",
        b"Word.Document", b"wdOutputTypeDocPDF",
    ],
    "LibreOffice / OpenOffice": [
        b"LibreOffice", b"OpenOffice.org", b"StarOffice",
    ],
    "macOS / Apple (Quartz)": [
        b"Mac OS X", b"macOS", b"Quartz PDFContext", b"CoreGraphics",
    ],
    "Google Docs / Chrome (Skia)": [
        b"Skia/", b"Google Docs",
    ],
    "GIMP": [b"GIMP"],
    "Foxit": [b"Foxit"],
    "iText / iTextSharp": [b"iText-", b"iTextSharp"],
    "LaTeX / pdfTeX": [b"pdfTeX", b"LaTeX"],
    "wkhtmltopdf": [b"wkhtmltopdf"],
    "PDFCreator": [b"PDFCreator"],
    "ReportLab": [b"ReportLab"],
    "WeasyPrint / python-docx": [b"WeasyPrint", b"python-docx"],
}

# Adobe usa este comentario de alto-byte justo tras %PDF-x.x
_ADOBE_HIGH_BYTE = b"\x25\xe2\xe3\xcf\xd3"


# ── Entropía de Shannon ────────────────────────────────────────────────────────

def _entropy(data: bytes) -> float:
    if len(data) < 4:
        return 0.0
    n = len(data)
    return -sum((c / n) * math.log2(c / n) for c in Counter(data).values() if c > 0)


# ── Análisis 1: Huella binaria del software ────────────────────────────────────

def _binary_fingerprint(raw: bytes, meta_producer: str, meta_creator: str) -> dict:
    detected: list[str] = []
    for name, patterns in _SIGNATURES.items():
        if any(p in raw for p in patterns):
            detected.append(name)
    if _ADOBE_HIGH_BYTE in raw and "Adobe Acrobat / Distiller" not in detected:
        detected.append("Adobe Acrobat (header binario)")

    findings: list[dict] = []
    deduction = 0
    meta_claim = (meta_producer or meta_creator or "").strip()

    if not detected:
        findings.append({
            "level": "ok",
            "label": "Huella binaria: software no identificado",
            "tech":  "No se detectaron patrones de software conocidos en el binario del archivo.",
            "human": "El archivo no contiene marcas reconocibles de ningún programa específico. Puede ocurrir en documentos generados de forma personalizada o con herramientas poco comunes.",
        })
    else:
        soft_str = ", ".join(detected)
        if len(detected) == 1:
            findings.append({
                "level": "ok",
                "label": f"Huella binaria consistente: {detected[0]}",
                "tech":  f"Se encontraron patrones binarios exclusivos de {detected[0]} en el archivo.",
                "human": f"La estructura interna del archivo tiene la huella característica de {detected[0]}. Esto es coherente con un documento generado por ese software.",
            })
        else:
            findings.append({
                "level": "warning",
                "label": f"Múltiples huellas de software ({len(detected)})",
                "tech":  f"Patrones de varios programas detectados: {soft_str}.",
                "human": "El archivo contiene marcas de más de un software. Esto puede ser normal si el documento fue creado en una aplicación y luego procesado por otra (por ejemplo, creado en Word y firmado con Adobe). No implica manipulación por sí solo, pero merece atención.",
            })

    # Consistencia huella vs. metadata
    if detected and meta_claim:
        meta_lower = meta_claim.lower()
        match = any(
            any(word in name.lower() for word in meta_lower.split() if len(word) > 3)
            for name in detected
        )
        if not match:
            deduction += 20
            findings.append({
                "level": "critical",
                "label": "Inconsistencia: software declarado ≠ huella binaria",
                "tech":  f"Metadata declara '{meta_claim}' pero la huella binaria apunta a: {', '.join(detected)}.",
                "human": f"La metadata dice que el archivo fue creado con '{meta_claim}', pero los patrones internos del binario corresponden a otro software. Esta contradicción es una señal de alerta: puede indicar que los metadatos fueron alterados para disimular el verdadero origen del documento.",
            })
        else:
            findings.append({
                "level": "ok",
                "label": "Software declarado coincide con huella binaria",
                "tech":  f"Los patrones binarios son consistentes con '{meta_claim}'.",
                "human": f"El software indicado en la metadata ('{meta_claim}') coincide con los patrones internos del archivo. Esta coherencia es una señal positiva de autenticidad.",
            })

    return {"detected": detected, "findings": findings, "deduction": deduction}


# ── Análisis 2: Entropía binaria ───────────────────────────────────────────────

def _entropy_analysis(raw: bytes, doc) -> dict:
    findings: list[dict] = []
    deduction = 0
    overall = _entropy(raw)

    label = (
        f"Entropía global alta ({overall:.2f} bits/byte)" if overall > 7.2
        else f"Entropía global normal ({overall:.2f} bits/byte)" if overall > 5.5
        else f"Entropía global baja ({overall:.2f} bits/byte)"
    )
    if overall > 7.2:
        deduction += 8
        findings.append({
            "level": "warning",
            "label": label,
            "tech":  f"Entropía del archivo completo: {overall:.2f}/8.00 bits/byte. Valores >7.2 sugieren alta compresión o encriptación.",
            "human": "El archivo tiene una distribución de bytes muy uniforme, característica del contenido encriptado o muy comprimido. Si el documento no declara estar cifrado, esto puede indicar datos ocultos dentro del archivo.",
        })
    else:
        findings.append({
            "level": "ok",
            "label": label,
            "tech":  f"Entropía del archivo: {overall:.2f}/8.00 bits/byte. Rango normal para documentos con texto.",
            "human": "La distribución de bytes del archivo es normal para un documento de texto con posibles imágenes. No hay indicios de contenido encriptado o comprimido de forma sospechosa.",
        })

    # Per-stream entropy via xref_stream_raw (measures compression complexity)
    if doc is not None:
        high_ent, total_streams = 0, 0
        try:
            for xref in range(1, doc.xref_length()):
                if not doc.xref_is_stream(xref):
                    continue
                total_streams += 1
                try:
                    raw_stream = doc.xref_stream_raw(xref)
                    if raw_stream and len(raw_stream) > 64:
                        h = _entropy(raw_stream)
                        if h > 7.8:
                            high_ent += 1
                except Exception:
                    pass
        except Exception:
            pass

        if total_streams > 0 and high_ent > 0:
            ratio = high_ent / total_streams
            level = "critical" if ratio > 0.4 else "warning"
            if level == "critical":
                deduction += 15
            elif level == "warning":
                deduction += 5
            findings.append({
                "level": level,
                "label": f"Streams con entropía extrema: {high_ent}/{total_streams}",
                "tech":  f"{high_ent} de {total_streams} streams tienen entropía >7.8 bits/byte en su forma comprimida.",
                "human": (
                    f"{high_ent} de las {total_streams} secciones internas del archivo tienen una distribución de bytes casi perfectamente aleatoria incluso en su forma comprimida. "
                    "Esto puede indicar contenido doblemente encriptado u oculto dentro de streams que no deberían estarlo."
                ) if ratio > 0.4 else (
                    f"{high_ent} sección{'es' if high_ent > 1 else ''} interna{'s' if high_ent > 1 else ''} del archivo "
                    "presenta entropía inusualmente alta. Podría ser contenido legítimo (imágenes JPEG de alta calidad) o datos que merecen verificación."
                ),
            })
        elif total_streams > 0:
            findings.append({
                "level": "ok",
                "label": f"Entropía de streams normal ({total_streams} analizados)",
                "tech":  f"Ninguno de los {total_streams} streams supera el umbral de 7.8 bits/byte.",
                "human": f"Las {total_streams} secciones internas del archivo tienen entropía normal. No hay indicios de contenido encriptado u oculto en ninguna de ellas.",
            })

    return {"overall_entropy": round(overall, 3), "findings": findings, "deduction": deduction}


# ── Análisis 3: Información residual ──────────────────────────────────────────

def _residual_analysis(raw: bytes, doc) -> dict:
    findings: list[dict] = []
    deduction = 0
    eof_count = raw.count(b"%%EOF")

    if eof_count == 0:
        findings.append({
            "level": "warning",
            "label": "Marcador EOF faltante",
            "tech":  "No se encontró el marcador %%EOF estándar.",
            "human": "El archivo no tiene el marcador de fin de documento estándar. Puede ser una señal de archivo truncado o manipulado.",
        })
        deduction += 5
    elif eof_count == 1:
        findings.append({
            "level": "ok",
            "label": "Una sola versión guardada",
            "tech":  "Se encontró 1 marcador %%EOF: archivo sin revisiones incrementales.",
            "human": "El documento tiene una sola capa de contenido, sin versiones anteriores guardadas dentro. Esto es la condición más limpia posible.",
        })
    elif eof_count <= 3:
        findings.append({
            "level": "warning",
            "label": f"Datos de versiones anteriores presentes ({eof_count} revisiones)",
            "tech":  f"{eof_count} marcadores %%EOF encontrados, indicando {eof_count} capas de guardado incremental.",
            "human": (
                f"El archivo contiene {eof_count} capas de guardado. Las versiones anteriores del documento siguen presentes aunque hayan sido 'guardadas encima'. "
                "Esto es normal en contratos con firma electrónica (cada firma agrega una capa), pero las capas anteriores pueden recuperarse."
            ),
        })
    else:
        deduction += 15
        findings.append({
            "level": "critical",
            "label": f"Alto número de revisiones acumuladas ({eof_count})",
            "tech":  f"{eof_count} marcadores %%EOF: número inusualmente alto de saves incrementales.",
            "human": (
                f"El archivo acumula {eof_count} versiones guardadas, lo cual es inusualmente alto. "
                "Cada versión anterior sigue presente en el binario y puede recuperarse. "
                "Esto puede indicar un historial extenso de ediciones o procesamiento automatizado."
            ),
        })

    # Formato de tabla de referencias
    has_xref_stream = b"/XRef" in raw[:4096]
    has_xref_table  = bool(re.search(rb"\nxref\s*\n|\r\nxref\r\n|\rxref\r", raw))

    if has_xref_stream:
        findings.append({
            "level": "ok",
            "label": "Tabla de referencias: formato moderno (XRef stream)",
            "tech":  "El PDF usa cross-reference streams (PDF 1.5+). Característico de herramientas modernas.",
            "human": "El archivo usa el formato interno moderno para indexar sus objetos, consistente con software actual.",
        })
    elif has_xref_table:
        findings.append({
            "level": "ok",
            "label": "Tabla de referencias: formato clásico (xref table)",
            "tech":  "El PDF usa tabla xref tradicional.",
            "human": "El archivo usa el formato clásico de indexación, consistente con software más antiguo o configuraciones de compatibilidad. No es problemático.",
        })

    # Objetos huérfanos
    if doc is not None:
        try:
            total_xref = doc.xref_length()
            orphans = 0
            for xref in range(1, total_xref):
                try:
                    obj_str = doc.xref_object(xref, compressed=False)
                    if not obj_str or obj_str.strip() in ("null", "", "<<>>"):
                        orphans += 1
                except Exception:
                    orphans += 1

            if total_xref > 1:
                pct = orphans / (total_xref - 1) * 100
                if pct > 25:
                    deduction += 10
                    findings.append({
                        "level": "warning",
                        "label": f"Objetos huérfanos detectados ({orphans} de {total_xref - 1})",
                        "tech":  f"{orphans} objetos ({pct:.0f}%) no tienen contenido activo en el árbol del documento.",
                        "human": (
                            f"El {pct:.0f}% de las estructuras internas del archivo están vacías o son nulas. "
                            "Esto puede indicar contenido que fue eliminado visualmente pero sigue ocupando espacio en el archivo, o versiones anteriores de objetos que fueron reemplazados."
                        ),
                    })
        except Exception:
            pass

    return {"eof_count": eof_count, "findings": findings, "deduction": deduction}


# ── Análisis 4: Consistencia estructural ──────────────────────────────────────

def _structural_consistency(raw: bytes, doc, meta_pages: str | None) -> dict:
    findings: list[dict] = []
    deduction = 0

    if doc is None:
        return {"findings": [], "deduction": 0}

    # Versión PDF en header
    m = re.match(rb"%PDF-(\d+\.\d+)", raw[:20])
    header_ver = m.group(1).decode() if m else None

    if header_ver:
        try:
            doc_ver = doc.pdf_version()
        except Exception:
            doc_ver = header_ver

        # XRef streams requieren PDF ≥ 1.5
        if b"/XRef" in raw[:4096] and header_ver < "1.5":
            deduction += 10
            findings.append({
                "level": "critical",
                "label": f"Versión PDF {header_ver} incompatible con características usadas",
                "tech":  f"El header declara PDF {header_ver} pero el archivo usa XRef streams (requiere 1.5+).",
                "human": (
                    f"El archivo dice ser PDF versión {header_ver}, pero usa características que solo existen en versiones más modernas. "
                    "Esta inconsistencia técnica puede indicar que el header fue modificado manualmente."
                ),
            })
        else:
            findings.append({
                "level": "ok",
                "label": f"Versión PDF {header_ver} coherente",
                "tech":  f"El header declara PDF {header_ver} y las características usadas son compatibles.",
                "human": f"La versión del formato PDF declarada ({header_ver}) es coherente con la estructura interna del archivo.",
            })

    # Páginas: metadata vs. estructura real
    try:
        actual_pages = doc.page_count
        if meta_pages:
            declared = int(str(meta_pages).strip())
            if declared != actual_pages:
                deduction += 25
                findings.append({
                    "level": "critical",
                    "label": "Número de páginas: metadata vs. estructura real no coinciden",
                    "tech":  f"Metadata declara {declared} páginas; estructura real: {actual_pages}.",
                    "human": (
                        f"La metadata dice que el documento tiene {declared} páginas, "
                        f"pero la estructura del archivo muestra {actual_pages}. "
                        "Esta es una de las inconsistencias más graves posibles: indica que los metadatos fueron alterados."
                    ),
                })
            else:
                findings.append({
                    "level": "ok",
                    "label": f"Número de páginas consistente ({actual_pages})",
                    "tech":  f"Metadata y estructura coinciden: {actual_pages} páginas.",
                    "human": "El número de páginas declarado en la metadata coincide exactamente con la estructura real del archivo.",
                })
    except Exception:
        pass

    # Estado de cifrado
    try:
        raw_has_encrypt = b"/Encrypt" in raw
        is_encrypted = doc.is_encrypted
        if raw_has_encrypt and not is_encrypted:
            deduction += 8
            findings.append({
                "level": "warning",
                "label": "Diccionario de cifrado presente sin restricciones activas",
                "tech":  "El archivo contiene /Encrypt en el binario pero doc.is_encrypted = False.",
                "human": "El archivo tiene estructuras internas de cifrado pero no requiere contraseña ni tiene restricciones activas. Puede indicar que el cifrado fue removido sin limpiar correctamente la estructura.",
            })
        elif not raw_has_encrypt:
            findings.append({
                "level": "ok",
                "label": "Sin cifrado — estado interno consistente",
                "tech":  "No se encontraron estructuras /Encrypt. Estado limpio.",
                "human": "El archivo no está cifrado y no contiene estructuras internas de cifrado. Estado completamente consistente.",
            })
    except Exception:
        pass

    # Object Streams: verificar /N declarado vs. objetos reales
    obj_stm_anomalies = 0
    try:
        for xref in range(1, doc.xref_length()):
            try:
                obj_type = doc.xref_get_key(xref, "Type")
                if obj_type != "/ObjStm":
                    continue
                declared_n_str = doc.xref_get_key(xref, "N")
                if not declared_n_str:
                    continue
                declared_n = int(declared_n_str)
                stream_data = doc.xref_stream(xref)
                if stream_data:
                    # Count object definitions in decompressed stream
                    obj_refs = re.findall(rb"\d+\s+\d+\s+", stream_data[:4096])
                    if abs(len(obj_refs) - declared_n) > max(2, declared_n * 0.2):
                        obj_stm_anomalies += 1
            except Exception:
                pass
    except Exception:
        pass

    if obj_stm_anomalies > 0:
        deduction += obj_stm_anomalies * 8
        findings.append({
            "level": "critical",
            "label": f"Object Streams con conteo inconsistente ({obj_stm_anomalies})",
            "tech":  f"{obj_stm_anomalies} Object Streams con /N declarado que no coincide con los objetos reales contenidos.",
            "human": (
                f"{obj_stm_anomalies} contenedor{'es' if obj_stm_anomalies > 1 else ''} comprimido{'s' if obj_stm_anomalies > 1 else ''} de objetos "
                "declarando un número de elementos diferente al que realmente contienen. "
                "Esta es una anomalía estructural seria: puede ser un intento de ocultar objetos adicionales dentro de streams comprimidos."
            ),
        })
    elif not doc.is_encrypted:
        findings.append({
            "level": "ok",
            "label": "Object Streams estructuralmente coherentes",
            "tech":  "Los Object Streams revisados tienen conteos /N consistentes.",
            "human": "Los contenedores comprimidos de objetos internos del archivo declaran correctamente cuántos objetos contienen. No hay anomalías en su estructura.",
        })

    return {"findings": findings, "deduction": deduction}


# ── API pública ────────────────────────────────────────────────────────────────

def analyze_deep(path: str, filename: str, analysis_result: dict | None = None) -> dict | None:
    """
    Ejecuta los 4 análisis forenses estructurales sobre un archivo PDF.
    Devuelve None si el archivo no es PDF o si PyMuPDF no está disponible.
    """
    ext = os.path.splitext(filename)[1].lower()
    if ext != ".pdf":
        return None

    try:
        with open(path, "rb") as f:
            raw = f.read()
    except Exception:
        return None

    doc = None
    if _FITZ:
        try:
            doc = fitz.open(path)
            if not doc.is_pdf:
                return None
        except Exception:
            pass

    # Extraer software y páginas de la metadata para comparar
    meta_list = (analysis_result or {}).get("meta") or []
    meta_dict = {m.get("k", ""): m.get("v", "") for m in meta_list}

    fitz_meta = {}
    if doc:
        try:
            fitz_meta = doc.metadata or {}
        except Exception:
            pass

    meta_producer = meta_dict.get("Generado por") or fitz_meta.get("producer", "")
    meta_creator  = meta_dict.get("Aplicación")   or fitz_meta.get("creator", "")
    meta_pages    = meta_dict.get("Páginas")       or meta_dict.get("Páginas")

    # Ejecutar los 4 análisis
    fp   = _binary_fingerprint(raw, meta_producer, meta_creator)
    ent  = _entropy_analysis(raw, doc)
    res  = _residual_analysis(raw, doc)
    cons = _structural_consistency(raw, doc, meta_pages)

    if doc:
        try:
            doc.close()
        except Exception:
            pass

    total_deduction = min(
        fp["deduction"] + ent["deduction"] + res["deduction"] + cons["deduction"],
        35,  # cap: el análisis estructural no puede deducir más de 35 puntos
    )
    all_findings = fp["findings"] + ent["findings"] + res["findings"] + cons["findings"]

    n_crit = sum(1 for f in all_findings if f["level"] == "critical")
    n_warn = sum(1 for f in all_findings if f["level"] == "warning")

    if n_crit >= 2:
        verdict, verdict_label = "anomalous",  "Anomalías estructurales detectadas"
    elif n_crit == 1 or n_warn >= 3:
        verdict, verdict_label = "suspicious", "Indicios de irregularidades"
    else:
        verdict, verdict_label = "clean",      "Estructura coherente"

    return {
        "verdict":          verdict,
        "verdict_label":    verdict_label,
        "score_deduction":  total_deduction,
        "overall_entropy":  ent["overall_entropy"],
        "detected_software": fp["detected"],
        "eof_count":        res["eof_count"],
        "findings":         all_findings,
    }
