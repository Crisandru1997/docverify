"""
DocVerify — Análisis forense estructural profundo de PDFs.

Técnicas implementadas:
  0. Detección de tipo de documento (previo a todos los análisis)
     Determina si el PDF es escaneado, nativo digital o mixto.
     Ajusta todos los umbrales de análisis según el tipo.

  1. Huella digital binaria del software (coding style forensics)
  2. Análisis de entropía binaria (ajustado por tipo de documento)
  3. Detector de información residual (saves incrementales, objetos huérfanos)
  4. Verificación de consistencia estructural

CALIBRACIÓN DE UMBRALES:
  - Documentos escaneados: entropía alta es NORMAL (imágenes JPEG comprimidas).
    No se descuenta score por entropía en documentos escaneados.
  - "Software no identificado" nunca descuenta puntos.
  - Se descuenta solo ante anomalías reales, no características normales del tipo.
"""
import math
import os
import re
from collections import Counter
from typing import Optional

try:
    import fitz
    _FITZ = True
except ImportError:
    _FITZ = False


# ── Firmas de software ─────────────────────────────────────────────────────────

_SIGNATURES: dict[str, list[bytes]] = {
    "Adobe Acrobat / Distiller": [
        b"Adobe Acrobat", b"Adobe PDF Library", b"Acrobat Distiller", b"PDFMaker",
    ],
    "Microsoft Word / Office": [
        b"Microsoft Office Word", b"Microsoft Word", b"Word.Document", b"wdOutputTypeDocPDF",
    ],
    "LibreOffice / OpenOffice": [b"LibreOffice", b"OpenOffice.org", b"StarOffice"],
    "macOS / Apple (Quartz)":   [b"Mac OS X", b"macOS", b"Quartz PDFContext", b"CoreGraphics"],
    "Google Docs / Chrome":     [b"Skia/", b"Google Docs"],
    "GIMP":                     [b"GIMP"],
    "Foxit":                    [b"Foxit"],
    "iText / iTextSharp":       [b"iText-", b"iTextSharp"],
    "LaTeX / pdfTeX":           [b"pdfTeX", b"LaTeX"],
    "wkhtmltopdf":              [b"wkhtmltopdf"],
    "PDFCreator":               [b"PDFCreator"],
    "ReportLab":                [b"ReportLab"],
    "WeasyPrint":               [b"WeasyPrint"],
    # Aplicaciones de escaneo móvil / físico
    "CamScanner":               [b"CamScanner", b"com.intsig"],
    "Adobe Scan":               [b"Adobe Scan", b"Acrobat Capture"],
    "Microsoft Lens":           [b"Microsoft Lens", b"Office Lens"],
    "HP Smart / HP Scan":       [b"HP Smart", b"HP Scan"],
    "ABBYY FineReader":         [b"ABBYY", b"FineReader", b"Readiris"],
}

_ADOBE_HIGH_BYTE = b"\x25\xe2\xe3\xcf\xd3"  # Comentario de alto-byte de Adobe

# Nombres de apps de escaneo (subconjunto de _SIGNATURES)
_SCANNER_APPS = {"CamScanner", "Adobe Scan", "Microsoft Lens", "HP Smart / HP Scan", "ABBYY FineReader"}


# ── Entropía de Shannon ────────────────────────────────────────────────────────

def _entropy(data: bytes) -> float:
    if len(data) < 4:
        return 0.0
    n = len(data)
    return -sum((c / n) * math.log2(c / n) for c in Counter(data).values() if c > 0)


# ── 0. Detección de tipo de documento ─────────────────────────────────────────

def _detect_doc_type(raw: bytes, doc) -> dict:
    """
    Detecta si el PDF es 'scanned', 'native' o 'mixed'.
    Resultado influye en todos los umbrales de análisis posteriores.
    """
    # Detectar software de escaneo en el binario
    scanner_software = [
        name for name, patterns in _SIGNATURES.items()
        if name in _SCANNER_APPS and any(p in raw for p in patterns)
    ]

    if doc is None:
        doc_type = "scanned" if scanner_software else "unknown"
        return {
            "type": doc_type,
            "label": _doc_type_label(doc_type),
            "scanner_software": scanner_software,
            "image_ratio": 1.0 if scanner_software else 0.0,
        }

    # Muestrear hasta 6 páginas para no bloquear en documentos grandes
    sample = min(doc.page_count, 6)
    if sample == 0:
        doc_type = "scanned" if scanner_software else "unknown"
        return {
            "type": doc_type,
            "label": _doc_type_label(doc_type),
            "scanner_software": scanner_software,
            "image_ratio": 0.0,
        }

    image_score = 0.0
    for i in range(sample):
        try:
            page = doc[i]
            text  = page.get_text().strip()
            imgs  = page.get_images(full=False)
            has_text   = len(text) > 80
            has_images = len(imgs) > 0
            if has_images and not has_text:
                image_score += 1.0          # imagen pura (escaneada)
            elif has_images and has_text:
                image_score += 0.4          # mixta
            # else: solo texto → 0
        except Exception:
            pass

    image_ratio = image_score / sample

    if scanner_software or image_ratio >= 0.65:
        doc_type = "scanned"
    elif image_ratio >= 0.25:
        doc_type = "mixed"
    else:
        doc_type = "native"

    return {
        "type":             doc_type,
        "label":            _doc_type_label(doc_type),
        "scanner_software": scanner_software,
        "image_ratio":      round(image_ratio, 2),
    }


def _doc_type_label(t: str) -> str:
    return {
        "scanned": "Documento escaneado (imágenes fotográficas)",
        "native":  "Documento nativo digital",
        "mixed":   "Documento mixto (texto digital + imágenes escaneadas)",
    }.get(t, "Tipo no determinado")


# ── 1. Huella binaria del software ────────────────────────────────────────────

def _binary_fingerprint(raw: bytes, meta_producer: str, meta_creator: str, doc_type: str) -> dict:
    detected: list[str] = []
    for name, patterns in _SIGNATURES.items():
        if any(p in raw for p in patterns):
            detected.append(name)
    if _ADOBE_HIGH_BYTE in raw and "Adobe Acrobat / Distiller" not in detected:
        detected.append("Adobe Acrobat (header binario)")

    findings:  list[dict] = []
    deduction: int        = 0
    meta_claim = (meta_producer or meta_creator or "").strip()

    is_all_scanner = detected and all(d in _SCANNER_APPS for d in detected)

    if not detected:
        # Sin huella reconocida — nunca penalizar, solo informar
        if doc_type == "scanned":
            msg = "No se identificó el software de escaneo en el binario, lo cual es normal: muchas apps de escaneo no dejan su marca en el archivo."
        else:
            msg = "No se encontraron marcas de software conocido en el binario del archivo. Puede haber sido generado con una herramienta poco común o personalizada."
        findings.append({
            "level": "ok",
            "label": "Origen del software: no identificado",
            "tech":  "No se detectaron patrones de software conocidos en el binario.",
            "human": msg,
        })
    elif len(detected) == 1:
        findings.append({
            "level": "ok",
            "label": f"Software de origen identificado: {detected[0]}",
            "tech":  f"Patrones binarios exclusivos de {detected[0]} encontrados.",
            "human": f"El archivo tiene la huella interna de {detected[0]}, coherente con un documento generado por ese software.",
        })
    else:
        # Múltiples: para escaneados es normal (scanner + librería PDF)
        if doc_type in ("scanned", "mixed") or is_all_scanner:
            lvl = "ok"
            msg = (
                f"El archivo tiene marcas de {', '.join(detected)}. "
                "Para documentos escaneados esto es habitual: la app de escaneo usa una librería PDF adicional para generar el archivo."
            )
        else:
            lvl = "warning"
            msg = (
                f"El archivo contiene marcas de {', '.join(detected)}. "
                "Puede ser normal si el documento fue creado en una aplicación y luego procesado por otra "
                "(por ejemplo, generado en Word y firmado con Adobe). Por sí solo no indica manipulación."
            )
        findings.append({
            "level": lvl,
            "label": f"Software de origen: {len(detected)} programas detectados",
            "tech":  f"Patrones de {', '.join(detected)} en el binario.",
            "human": msg,
        })

    # Consistencia huella vs. metadata (solo si detectamos algo Y el doc no es escaneado)
    if detected and meta_claim and doc_type != "scanned":
        meta_lower = meta_claim.lower()
        match = any(
            any(word in name.lower() for word in meta_lower.split() if len(word) > 3)
            for name in detected
        )
        if not match:
            deduction += 20
            findings.append({
                "level": "critical",
                "label": "Contradicción: software declarado ≠ software real detectado",
                "tech":  f"Metadata declara '{meta_claim}' pero la huella binaria apunta a: {', '.join(detected)}.",
                "human": (
                    f"La información del archivo dice que fue creado con '{meta_claim}', "
                    "pero los patrones internos del binario corresponden a otro software. "
                    "Esta contradicción puede indicar que los datos del documento fueron modificados para disimular su verdadero origen."
                ),
            })
        else:
            findings.append({
                "level": "ok",
                "label": "El software declarado coincide con la huella interna",
                "tech":  f"Patrones binarios consistentes con '{meta_claim}'.",
                "human": (
                    f"El software indicado en la información del archivo ('{meta_claim}') "
                    "coincide con los patrones internos del binario. Buena señal de autenticidad."
                ),
            })

    return {"detected": detected, "findings": findings, "deduction": deduction}


# ── 2. Entropía binaria ────────────────────────────────────────────────────────

def _entropy_analysis(raw: bytes, doc, doc_type: str) -> dict:
    """
    Analiza la distribución de bytes del archivo.
    Para documentos escaneados: entropía alta es normal (imágenes JPEG).
    Para documentos nativos: entropía alta puede ser señal de contenido oculto.
    """
    findings:  list[dict] = []
    deduction: int        = 0
    overall = _entropy(raw)

    if doc_type == "scanned":
        # Escaneados: JPEG tiene entropía ~7.5-7.9 por definición. Es normal.
        findings.append({
            "level": "ok",
            "label": f"Complejidad alta esperada en documento escaneado ({overall:.2f} bits/byte)",
            "tech":  f"Entropía global: {overall:.2f}/8.00 bits/byte. Normal en PDFs con imágenes JPEG.",
            "human": (
                "El archivo tiene una distribución de bytes densa, lo cual es completamente normal "
                "en documentos escaneados: las fotografías comprimidas en JPEG siempre generan alta complejidad binaria."
            ),
        })
        # Para escaneados tampoco analizamos streams (todos serán imágenes JPEG con alta entropía)
        return {"overall_entropy": round(overall, 3), "findings": findings, "deduction": 0}

    if doc_type == "mixed":
        warn_threshold = 7.5   # Más permisivo por las imágenes
        stream_thresh  = 7.85
        stream_ratio   = 0.5   # 50% de streams deben ser extremos para advertir
        glob_deduct    = 4
        stream_deduct  = 5
    else:
        # Nativo digital: umbrales estrictos
        warn_threshold = 7.2
        stream_thresh  = 7.8
        stream_ratio   = 0.3
        glob_deduct    = 6
        stream_deduct  = 8

    if overall > warn_threshold:
        deduction += glob_deduct
        findings.append({
            "level": "warning",
            "label": f"Distribución de bytes inusualmente alta ({overall:.2f} bits/byte)",
            "tech":  f"Entropía global: {overall:.2f}/8.00 bits/byte. Umbral para doc {doc_type}: {warn_threshold}.",
            "human": (
                "El archivo tiene una distribución de bytes más uniforme de lo esperado para un documento generado digitalmente. "
                "Puede indicar que contiene contenido fuertemente comprimido o potencialmente encriptado."
            ),
        })
    else:
        findings.append({
            "level": "ok",
            "label": f"Distribución de bytes normal ({overall:.2f} bits/byte)",
            "tech":  f"Entropía global: {overall:.2f}/8.00 bits/byte. Rango esperado para doc {doc_type}.",
            "human": "La distribución de bytes del archivo es normal para un documento digital. No hay señales de contenido encriptado u oculto.",
        })

    # Análisis por stream
    if doc is not None:
        high_ent, total_streams = 0, 0
        try:
            for xref in range(1, doc.xref_length()):
                if not doc.xref_is_stream(xref):
                    continue
                total_streams += 1
                try:
                    raw_stream = doc.xref_stream_raw(xref)
                    if raw_stream and len(raw_stream) > 64 and _entropy(raw_stream) > stream_thresh:
                        high_ent += 1
                except Exception:
                    pass
        except Exception:
            pass

        if total_streams > 0:
            ratio = high_ent / total_streams if total_streams > 0 else 0
            if high_ent > 0 and ratio > stream_ratio:
                deduction += stream_deduct
                findings.append({
                    "level": "warning",
                    "label": f"{high_ent} de {total_streams} secciones con complejidad inusualmente alta",
                    "tech":  f"{high_ent}/{total_streams} streams con entropía >{stream_thresh} (ratio: {ratio:.0%}).",
                    "human": (
                        f"{high_ent} secciones internas del archivo tienen una distribución de bytes "
                        "casi perfectamente aleatoria incluso en su forma comprimida. "
                        "Esto puede indicar contenido doblemente cifrado dentro de secciones que no deberían estarlo."
                    ),
                })
            else:
                findings.append({
                    "level": "ok",
                    "label": f"Complejidad interna de secciones: normal ({total_streams} analizadas)",
                    "tech":  f"Ningún stream supera el umbral de {stream_thresh} bits/byte de forma significativa.",
                    "human": f"Las {total_streams} secciones internas del archivo tienen complejidad normal. Sin indicios de contenido oculto en ninguna de ellas.",
                })

    return {"overall_entropy": round(overall, 3), "findings": findings, "deduction": deduction}


# ── 3. Información residual ────────────────────────────────────────────────────

def _residual_analysis(raw: bytes, doc, doc_type: str) -> dict:
    findings:  list[dict] = []
    deduction: int        = 0
    eof_count = raw.count(b"%%EOF")

    if eof_count == 0:
        findings.append({
            "level": "warning",
            "label": "Estructura de fin de archivo faltante",
            "tech":  "No se encontró el marcador %%EOF estándar.",
            "human": "El archivo no tiene el marcador estándar de fin de documento. Puede ser un archivo incompleto o dañado.",
        })
        deduction += 5
    elif eof_count == 1:
        findings.append({
            "level": "ok",
            "label": "Sin versiones anteriores dentro del archivo",
            "tech":  "1 marcador %%EOF: sin revisiones incrementales.",
            "human": "El documento tiene una sola capa de contenido, sin versiones anteriores guardadas dentro. Condición más limpia posible.",
        })
    elif eof_count <= 4:
        findings.append({
            "level": "ok" if doc_type == "scanned" else "warning",
            "label": f"{eof_count} versiones guardadas dentro del archivo",
            "tech":  f"{eof_count} marcadores %%EOF: {eof_count} capas de guardado incremental.",
            "human": (
                f"El archivo contiene {eof_count} capas de guardado. "
                "Esto es normal en documentos que han sido firmados electrónicamente o revisados varias veces: "
                "cada firma o revisión agrega una capa, pero el contenido anterior sigue presente en el archivo."
            ),
        })
    else:
        # Más de 4 capas: inusual pero no necesariamente malicioso
        deduction += 8
        findings.append({
            "level": "warning",
            "label": f"Historial extenso: {eof_count} versiones acumuladas",
            "tech":  f"{eof_count} marcadores %%EOF: número alto de saves incrementales.",
            "human": (
                f"El archivo acumula {eof_count} versiones guardadas, lo cual es inusualmente alto. "
                "Cada versión anterior sigue presente dentro del archivo. "
                "Puede indicar un historial extenso de ediciones o procesamiento automatizado repetido."
            ),
        })

    # Formato de tabla de referencias — solo informativo, sin penalización
    has_xref_stream = b"/XRef" in raw[:4096]
    if has_xref_stream:
        findings.append({
            "level": "ok",
            "label": "Organización interna: formato actual",
            "tech":  "El PDF usa cross-reference streams (PDF 1.5+).",
            "human": "El archivo usa el formato interno moderno para organizar sus objetos, consistente con software actual.",
        })
    else:
        has_xref_table = bool(re.search(rb"\nxref\s*\n|\r\nxref\r\n|\rxref\r", raw))
        if has_xref_table:
            findings.append({
                "level": "ok",
                "label": "Organización interna: formato clásico",
                "tech":  "El PDF usa tabla xref tradicional.",
                "human": "El archivo usa el formato clásico de organización interna, normal en documentos más antiguos o con compatibilidad amplia.",
            })

    # Objetos huérfanos — umbral ajustado según tipo de documento
    # Los documentos complejos (formularios, firmas múltiples) tienen más objetos nulos normalmente
    orphan_threshold = 40 if doc_type == "scanned" else 30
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
                if pct > orphan_threshold:
                    deduction += 6
                    findings.append({
                        "level": "warning",
                        "label": f"Elementos internos sin uso: {orphans} de {total_xref - 1}",
                        "tech":  f"{orphans} objetos ({pct:.0f}%) son nulos o inactivos. Umbral: {orphan_threshold}%.",
                        "human": (
                            f"El {pct:.0f}% de las estructuras internas del archivo no están en uso activo. "
                            "Estas pueden ser versiones anteriores de contenido que fue reemplazado, "
                            "o datos eliminados visualmente que siguen presentes en el binario."
                        ),
                    })
        except Exception:
            pass

    return {"eof_count": eof_count, "findings": findings, "deduction": deduction}


# ── 4. Consistencia estructural ────────────────────────────────────────────────

def _structural_consistency(raw: bytes, doc, meta_pages: Optional[str]) -> dict:
    findings:  list[dict] = []
    deduction: int        = 0

    if doc is None:
        return {"findings": [], "deduction": 0}

    # Versión PDF en header vs. características usadas
    m = re.match(rb"%PDF-(\d+\.\d+)", raw[:20])
    header_ver = m.group(1).decode() if m else None

    if header_ver:
        if b"/XRef" in raw[:4096] and header_ver < "1.5":
            deduction += 10
            findings.append({
                "level": "critical",
                "label": f"Versión del formato incompatible con su propio contenido (PDF {header_ver})",
                "tech":  f"Header: PDF {header_ver}. Usa XRef streams que requieren 1.5+.",
                "human": (
                    f"El archivo declara ser formato PDF versión {header_ver}, "
                    "pero usa características que solo existen en versiones más modernas. "
                    "Esta contradicción puede indicar que la versión fue modificada manualmente."
                ),
            })
        else:
            findings.append({
                "level": "ok",
                "label": f"Versión del formato compatible con su contenido (PDF {header_ver})",
                "tech":  f"Header: PDF {header_ver}. Características usadas compatibles.",
                "human": f"La versión del formato PDF declarada ({header_ver}) es coherente con lo que usa internamente.",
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
                    "label": f"El número de páginas declarado no coincide con el real ({declared} ≠ {actual_pages})",
                    "tech":  f"Metadata: {declared} páginas. Estructura real: {actual_pages} páginas.",
                    "human": (
                        f"La información del archivo dice que tiene {declared} páginas, "
                        f"pero en realidad tiene {actual_pages}. "
                        "Esta discrepancia es una señal de alerta grave: indica que la información del documento fue alterada."
                    ),
                })
            else:
                findings.append({
                    "level": "ok",
                    "label": f"Número de páginas verificado: {actual_pages} páginas",
                    "tech":  f"Metadata y estructura: {actual_pages} páginas. Consistente.",
                    "human": "El número de páginas que figura en la información del documento coincide exactamente con la estructura real.",
                })
    except Exception:
        pass

    # Estado de cifrado
    try:
        if b"/Encrypt" in raw and not doc.is_encrypted:
            deduction += 5
            findings.append({
                "level": "warning",
                "label": "Rastros de protección anterior encontrados",
                "tech":  "/Encrypt presente en binario pero is_encrypted = False.",
                "human": (
                    "El archivo tiene señales internas de que en algún momento tuvo protección por contraseña, "
                    "pero actualmente no la tiene. Puede indicar que la protección fue removida sin limpiar completamente el archivo."
                ),
            })
        elif b"/Encrypt" not in raw:
            findings.append({
                "level": "ok",
                "label": "Sin protección por contraseña — estado limpio",
                "tech":  "No se encontró /Encrypt en el binario.",
                "human": "El archivo no tiene ni ha tenido protección por contraseña. Estado completamente limpio.",
            })
    except Exception:
        pass

    # Object Streams: /N declarado vs. objetos reales
    obj_stm_anomalies = 0
    try:
        for xref in range(1, doc.xref_length()):
            try:
                if doc.xref_get_key(xref, "Type") != "/ObjStm":
                    continue
                declared_n_str = doc.xref_get_key(xref, "N")
                if not declared_n_str:
                    continue
                declared_n = int(declared_n_str)
                stream_data = doc.xref_stream(xref)
                if stream_data:
                    obj_refs = re.findall(rb"\d+\s+\d+\s+", stream_data[:4096])
                    if abs(len(obj_refs) - declared_n) > max(2, declared_n * 0.2):
                        obj_stm_anomalies += 1
            except Exception:
                pass
    except Exception:
        pass

    if obj_stm_anomalies > 0:
        deduction += min(obj_stm_anomalies * 8, 16)  # cap en 16
        findings.append({
            "level": "critical",
            "label": f"Organización interna del archivo: {obj_stm_anomalies} contenedor{'es' if obj_stm_anomalies > 1 else ''} con estructura anómala",
            "tech":  f"{obj_stm_anomalies} Object Streams con /N declarado ≠ objetos reales.",
            "human": (
                f"{obj_stm_anomalies} contenedor{'es' if obj_stm_anomalies > 1 else ''} interno{'s' if obj_stm_anomalies > 1 else ''} del archivo "
                "declaran tener un número de elementos diferente al que realmente contienen. "
                "Esta anomalía puede indicar un intento de ocultar objetos adicionales dentro de secciones comprimidas."
            ),
        })
    elif not doc.is_encrypted:
        findings.append({
            "level": "ok",
            "label": "Organización interna del archivo: sin anomalías",
            "tech":  "Object Streams revisados con /N consistentes.",
            "human": "Los contenedores internos del archivo declaran correctamente su contenido. No hay anomalías estructurales.",
        })

    return {"findings": findings, "deduction": deduction}


# ── API pública ────────────────────────────────────────────────────────────────

def analyze_deep(path: str, filename: str, analysis_result: Optional[dict] = None) -> Optional[dict]:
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

    # Metadata del análisis previo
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
    meta_pages    = meta_dict.get("Páginas")

    # ── Paso 0: Detectar tipo de documento ──
    doc_info = _detect_doc_type(raw, doc)
    doc_type = doc_info["type"]

    # ── Ejecutar los 4 análisis con el tipo detectado ──
    fp   = _binary_fingerprint(raw, meta_producer, meta_creator, doc_type)
    ent  = _entropy_analysis(raw, doc, doc_type)
    res  = _residual_analysis(raw, doc, doc_type)
    cons = _structural_consistency(raw, doc, meta_pages)

    if doc:
        try:
            doc.close()
        except Exception:
            pass

    total_deduction = min(
        fp["deduction"] + ent["deduction"] + res["deduction"] + cons["deduction"],
        35,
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
        "verdict":           verdict,
        "verdict_label":     verdict_label,
        "score_deduction":   total_deduction,
        "overall_entropy":   ent["overall_entropy"],
        "detected_software": fp["detected"],
        "eof_count":         res["eof_count"],
        "doc_type":          doc_type,
        "doc_type_label":    doc_info["label"],
        "findings":          all_findings,
    }
