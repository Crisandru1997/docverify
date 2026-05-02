"""
DocVerify — Lógica de comparación entre dos versiones de un documento.
"""
import difflib
import hashlib
import os


def _md5(path: str) -> str:
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def _extract_text(path: str, ext: str) -> str:
    """Extrae texto plano del documento. Limita a 100 000 chars para no saturar memoria."""
    try:
        if ext == ".pdf":
            import fitz  # PyMuPDF
            doc = fitz.open(path)
            txt = "\n".join(page.get_text() for page in doc)
            return txt[:100_000]
        if ext in (".docx", ".doc"):
            from docx import Document
            doc = Document(path)
            txt = "\n".join(p.text for p in doc.paragraphs)
            return txt[:100_000]
    except Exception:
        pass
    return ""


# Campos con peso "crítico" cuando cambian
_CRITICAL_KEYS = {
    "Autor", "Author", "Última modificación", "Last Modified",
    "Fecha de creación", "Creado", "Páginas", "Firma digital",
    "Firmante", "Signer",
}


def compare_documents(
    path1: str, name1: str,
    path2: str, name2: str,
    result1: dict, result2: dict,
) -> dict:
    """
    Compara dos documentos ya analizados y devuelve un dict estructurado
    con veredicto, lista de cambios y diff de metadata.
    """
    changes: list[dict] = []

    hash1 = _md5(path1)
    hash2 = _md5(path2)

    # ── Idénticos a nivel binario → fin inmediato ──
    if hash1 == hash2:
        return {
            "verdict":       "none",
            "verdict_label": "Sin cambios relevantes",
            "changes": [{
                "type":  "ok",
                "field": "Hash MD5",
                "v1":    hash1[:16] + "…",
                "v2":    hash2[:16] + "…",
                "desc":  "Los archivos son idénticos a nivel binario. No se detectaron modificaciones.",
            }],
            "metadata_diff":   [],
            "text_changed":    False,
            "text_similarity": 1.0,
            "file1": {"name": name1, "size": result1.get("filesize", ""), "hash": hash1},
            "file2": {"name": name2, "size": result2.get("filesize", ""), "hash": hash2},
        }

    # Hash distinto → primer cambio crítico
    changes.append({
        "type":  "critical",
        "field": "Hash MD5",
        "v1":    hash1[:16] + "…",
        "v2":    hash2[:16] + "…",
        "desc":  "Los archivos difieren a nivel binario: el contenido cambió entre versiones.",
    })

    # ── Metadata diff ──
    meta1 = {m["k"]: m["v"] for m in (result1.get("meta") or [])}
    meta2 = {m["k"]: m["v"] for m in (result2.get("meta") or [])}
    all_keys = sorted(set(meta1) | set(meta2))

    metadata_diff: list[dict] = []
    for key in all_keys:
        v1 = meta1.get(key, "—")
        v2 = meta2.get(key, "—")
        changed = v1 != v2
        metadata_diff.append({"key": key, "v1": v1, "v2": v2, "changed": changed})
        if changed:
            sev = "critical" if key in _CRITICAL_KEYS else "warning"
            changes.append({
                "type":  sev,
                "field": key,
                "v1":    v1,
                "v2":    v2,
                "desc":  f'El campo "{key}" cambió entre las dos versiones.',
            })

    # ── Páginas ──
    p1, p2 = result1.get("pages"), result2.get("pages")
    if p1 is not None and p2 is not None and p1 != p2:
        changes.append({
            "type":  "critical",
            "field": "Número de páginas",
            "v1":    str(p1),
            "v2":    str(p2),
            "desc":  f"El número de páginas cambió de {p1} a {p2}.",
        })

    # ── Score diff ──
    s1, s2 = result1.get("score", 0), result2.get("score", 0)
    if abs(s1 - s2) >= 15:
        changes.append({
            "type":  "warning",
            "field": "Score de autenticidad",
            "v1":    f"{s1}/100",
            "v2":    f"{s2}/100",
            "desc":  f"El score de autenticidad varió significativamente ({s1} → {s2}).",
        })

    # ── Texto diff ──
    ext1 = os.path.splitext(name1)[1].lower()
    ext2 = os.path.splitext(name2)[1].lower()
    text1 = _extract_text(path1, ext1)
    text2 = _extract_text(path2, ext2)

    text_similarity = 1.0
    text_changed = False

    if text1 and text2:
        ratio = difflib.SequenceMatcher(None, text1, text2, autojunk=False).ratio()
        text_similarity = round(ratio, 4)
        text_changed = ratio < 0.99
        if ratio < 0.85:
            changes.append({
                "type":  "critical",
                "field": "Contenido de texto",
                "v1":    f"{len(text1):,} caracteres",
                "v2":    f"{len(text2):,} caracteres",
                "desc":  f"El contenido de texto cambió significativamente (similitud {ratio:.0%}).",
            })
        elif ratio < 0.99:
            changes.append({
                "type":  "warning",
                "field": "Contenido de texto",
                "v1":    f"{len(text1):,} caracteres",
                "v2":    f"{len(text2):,} caracteres",
                "desc":  f"Se detectaron cambios menores en el texto (similitud {ratio:.0%}).",
            })
        else:
            changes.append({
                "type":  "ok",
                "field": "Contenido de texto",
                "v1":    f"{len(text1):,} caracteres",
                "v2":    f"{len(text2):,} caracteres",
                "desc":  "El contenido de texto es prácticamente idéntico.",
            })

    # ── Veredicto ──
    n_crit = sum(1 for c in changes if c["type"] == "critical")
    n_warn = sum(1 for c in changes if c["type"] == "warning")

    # El hash diff ya suma 1 crítico; si solo ese cambió → minor
    if n_crit >= 3 or (n_crit >= 2 and text_similarity < 0.95):
        verdict, verdict_label = "significant", "Cambios significativos detectados"
    elif n_crit >= 2 or (n_crit >= 1 and n_warn >= 2):
        verdict, verdict_label = "minor", "Modificaciones menores"
    else:
        verdict, verdict_label = "minor", "Modificaciones menores"

    return {
        "verdict":         verdict,
        "verdict_label":   verdict_label,
        "changes":         changes,
        "metadata_diff":   [d for d in metadata_diff if d["changed"]],
        "text_changed":    text_changed,
        "text_similarity": text_similarity,
        "file1": {"name": name1, "size": result1.get("filesize", ""), "hash": hash1},
        "file2": {"name": name2, "size": result2.get("filesize", ""), "hash": hash2},
    }
