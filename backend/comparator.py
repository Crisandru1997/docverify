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


# ── Campos críticos ────────────────────────────────────────────────────────────

_CRITICAL_KEYS = {
    "Autor", "Author", "Última modificación", "Last Modified",
    "Fecha de creación", "Creado", "Páginas", "Firma digital",
    "Firmante", "Signer",
}

# ── Explicaciones humanas por campo ───────────────────────────────────────────

_HUMAN: dict[str, str] = {
    "Hash MD5": (
        "El código único de verificación del archivo cambió, confirmando que los archivos son distintos. "
        "Esto no implica necesariamente manipulación: puede deberse a una firma electrónica, "
        "re-exportación o cambio de metadatos."
    ),
    "Autor": (
        "El autor registrado en el documento es diferente. Si ambas versiones debieran provenir "
        "del mismo origen, esto puede indicar que alguien más generó o editó el archivo."
    ),
    "Última modificación": (
        "La fecha de última modificación cambió. Puede ser normal si el documento fue re-exportado, "
        "pero si no se esperaban cambios, merece verificación."
    ),
    "Fecha de creación": (
        "La fecha de creación es distinta. En un documento auténtico sin regeneración, "
        "esta fecha no debería cambiar. Podría indicar que el archivo fue recreado desde cero."
    ),
    "Firma digital": (
        "El estado de la firma digital difiere entre versiones. Si una versión tiene firma y la otra no, "
        "uno de los documentos podría no ser el original firmado."
    ),
    "Firmante": (
        "El firmante registrado cambió. Verifica qué versión corresponde a la firma legítima del proceso."
    ),
    "Páginas": (
        "El número de páginas es distinto: se agregaron o eliminaron páginas entre versiones. "
        "Este es uno de los cambios más relevantes en un documento formal."
    ),
    "Número de páginas": (
        "Se agregaron o eliminaron páginas entre versiones. "
        "Este es uno de los cambios más significativos en un documento formal."
    ),
    "Aplicación": (
        "El software con que se generó el archivo es diferente. Puede indicar que fue editado "
        "con otra herramienta, lo cual es relevante si el proceso requiere un software específico."
    ),
    "Generado por": (
        "El motor de exportación que produjo el archivo es diferente. "
        "Puede ser normal al actualizar el software, pero es un indicador técnico a registrar."
    ),
    "Contenido de texto": (
        "El texto extraíble del documento cambió. Si se trata del mismo contrato o acuerdo, "
        "cualquier diferencia en el texto debe revisarse con detalle antes de validar el documento."
    ),
    "Score de autenticidad": (
        "El índice de confianza forense es distinto entre versiones. "
        "Un score más bajo en la versión 2 indica más inconsistencias técnicas que en la versión original."
    ),
}

_HUMAN_GENERIC = {
    "critical": (
        "Este cambio es relevante y puede indicar una edición o regeneración del documento. "
        "Verifica el origen de ambas versiones antes de validarlas."
    ),
    "warning": (
        "Esta diferencia es menor pero vale la pena registrarla. "
        "En documentos formales, cualquier cambio no esperado merece atención."
    ),
    "ok": (
        "Este elemento es igual en ambas versiones, lo cual es una señal positiva de consistencia."
    ),
}


def _human_for(field: str, change_type: str) -> str:
    return _HUMAN.get(field) or _HUMAN_GENERIC.get(change_type, "")


# ── Contexto del veredicto ─────────────────────────────────────────────────────

def _verdict_context(
    text_similarity: float,
    has_text: bool,
    changed_critical_fields: set,
    n_crit: int,
) -> str:
    sim_pct = int(text_similarity * 100)

    # Texto idéntico, solo metadata distinta
    if has_text and text_similarity >= 0.99:
        suspicious = changed_critical_fields & {"Autor", "Firma digital", "Firmante"}
        if suspicious:
            fields_str = " y ".join(suspicious)
            return (
                f"Los archivos difieren técnicamente pero el contenido escrito es el mismo ({sim_pct}% de similitud). "
                f"Sin embargo, los cambios en {fields_str} requieren atención: "
                "verifica que ambas versiones provengan de la fuente correcta."
            )
        return (
            "Los documentos tienen el mismo contenido pero fueron procesados o exportados en momentos distintos. "
            "Esto es normal en contratos con firma electrónica o documentos re-exportados desde la misma fuente."
        )

    # Sin texto disponible para comparar
    if not has_text:
        if n_crit <= 1:
            return (
                "Los archivos son técnicamente distintos pero no fue posible comparar el texto interno. "
                "Las diferencias detectadas son de metadata o formato."
            )
        return (
            "Se detectaron diferencias en múltiples propiedades del documento. "
            "No fue posible comparar el contenido de texto; verifica el origen de ambas versiones."
        )

    # Cambio significativo de texto
    if text_similarity < 0.85:
        return (
            f"Se detectaron modificaciones importantes en el contenido del documento ({sim_pct}% de similitud). "
            "Revisa las diferencias antes de validarlo como versión final o usarlo en un proceso formal."
        )

    # Cambio menor de texto
    if text_similarity < 0.99:
        if n_crit >= 2:
            return (
                f"El documento presenta cambios tanto en el texto ({sim_pct}% de similitud) como en sus propiedades. "
                "La combinación de estos cambios sugiere que la versión 2 fue editada o regenerada."
            )
        return (
            f"Se detectaron pequeñas diferencias en el texto ({sim_pct}% de similitud). "
            "Pueden ser correcciones menores, ajustes de formato o diferencias por re-exportación."
        )

    return (
        "Se detectaron diferencias entre las dos versiones. "
        "Revisa los detalles a continuación para determinar su relevancia."
    )


# ── Función principal ──────────────────────────────────────────────────────────

def compare_documents(
    path1: str, name1: str,
    path2: str, name2: str,
    result1: dict, result2: dict,
) -> dict:
    changes: list[dict] = []

    hash1 = _md5(path1)
    hash2 = _md5(path2)

    # ── Idénticos a nivel binario ──
    if hash1 == hash2:
        return {
            "verdict":        "none",
            "verdict_label":  "Sin cambios relevantes",
            "verdict_context": "Los documentos son exactamente iguales. No existe ninguna diferencia entre las dos versiones.",
            "changes": [{
                "type":       "ok",
                "field":      "Hash MD5",
                "v1":         hash1[:16] + "…",
                "v2":         hash2[:16] + "…",
                "desc":       "Los archivos son idénticos a nivel binario. No se detectaron modificaciones.",
                "human_desc": "Ambos archivos producen exactamente el mismo código de verificación, lo que garantiza que no existe ninguna diferencia entre ellos.",
            }],
            "metadata_diff":   [],
            "text_changed":    False,
            "text_similarity": 1.0,
            "file1": {"name": name1, "size": result1.get("filesize", ""), "hash": hash1},
            "file2": {"name": name2, "size": result2.get("filesize", ""), "hash": hash2},
        }

    # ── Hash distinto ──
    changes.append({
        "type":       "critical",
        "field":      "Hash MD5",
        "v1":         hash1[:16] + "…",
        "v2":         hash2[:16] + "…",
        "desc":       "Los archivos difieren a nivel binario: el contenido cambió entre versiones.",
        "human_desc": _human_for("Hash MD5", "critical"),
    })

    # ── Metadata diff ──
    meta1 = {m["k"]: m["v"] for m in (result1.get("meta") or [])}
    meta2 = {m["k"]: m["v"] for m in (result2.get("meta") or [])}
    all_keys = sorted(set(meta1) | set(meta2))
    changed_critical_fields: set[str] = set()

    metadata_diff: list[dict] = []
    for key in all_keys:
        v1 = meta1.get(key, "—")
        v2 = meta2.get(key, "—")
        changed = v1 != v2
        metadata_diff.append({"key": key, "v1": v1, "v2": v2, "changed": changed})
        if changed:
            sev = "critical" if key in _CRITICAL_KEYS else "warning"
            if sev == "critical":
                changed_critical_fields.add(key)
            changes.append({
                "type":       sev,
                "field":      key,
                "v1":         v1,
                "v2":         v2,
                "desc":       f'El campo "{key}" cambió entre las dos versiones.',
                "human_desc": _human_for(key, sev),
            })

    # ── Páginas ──
    p1, p2 = result1.get("pages"), result2.get("pages")
    if p1 is not None and p2 is not None and p1 != p2:
        changes.append({
            "type":       "critical",
            "field":      "Número de páginas",
            "v1":         str(p1),
            "v2":         str(p2),
            "desc":       f"El número de páginas cambió de {p1} a {p2}.",
            "human_desc": _human_for("Número de páginas", "critical"),
        })

    # ── Score diff ──
    s1, s2 = result1.get("score", 0), result2.get("score", 0)
    if abs(s1 - s2) >= 15:
        changes.append({
            "type":       "warning",
            "field":      "Score de autenticidad",
            "v1":         f"{s1}/100",
            "v2":         f"{s2}/100",
            "desc":       f"El score de autenticidad varió significativamente ({s1} → {s2}).",
            "human_desc": _human_for("Score de autenticidad", "warning"),
        })

    # ── Texto diff ──
    ext1 = os.path.splitext(name1)[1].lower()
    ext2 = os.path.splitext(name2)[1].lower()
    text1 = _extract_text(path1, ext1)
    text2 = _extract_text(path2, ext2)

    text_similarity = 1.0
    text_changed    = False
    has_text        = bool(text1 and text2)

    if has_text:
        ratio = difflib.SequenceMatcher(None, text1, text2, autojunk=False).ratio()
        text_similarity = round(ratio, 4)
        text_changed    = ratio < 0.99
        if ratio < 0.85:
            changes.append({
                "type":       "critical",
                "field":      "Contenido de texto",
                "v1":         f"{len(text1):,} caracteres",
                "v2":         f"{len(text2):,} caracteres",
                "desc":       f"El contenido de texto cambió significativamente (similitud {ratio:.0%}).",
                "human_desc": _human_for("Contenido de texto", "critical"),
            })
        elif ratio < 0.99:
            changes.append({
                "type":       "warning",
                "field":      "Contenido de texto",
                "v1":         f"{len(text1):,} caracteres",
                "v2":         f"{len(text2):,} caracteres",
                "desc":       f"Se detectaron cambios menores en el texto (similitud {ratio:.0%}).",
                "human_desc": _human_for("Contenido de texto", "warning"),
            })
        else:
            changes.append({
                "type":       "ok",
                "field":      "Contenido de texto",
                "v1":         f"{len(text1):,} caracteres",
                "v2":         f"{len(text2):,} caracteres",
                "desc":       "El contenido de texto es prácticamente idéntico.",
                "human_desc": (
                    "El texto escrito en ambos documentos es el mismo. "
                    "Las diferencias entre archivos son de naturaleza técnica, no de contenido."
                ),
            })

    # ── Veredicto ──
    n_crit = sum(1 for c in changes if c["type"] == "critical")
    n_warn = sum(1 for c in changes if c["type"] == "warning")

    if n_crit >= 3 or (n_crit >= 2 and text_similarity < 0.95):
        verdict, verdict_label = "significant", "Cambios significativos detectados"
    elif n_crit >= 2 or (n_crit >= 1 and n_warn >= 2):
        verdict, verdict_label = "minor", "Modificaciones menores"
    else:
        verdict, verdict_label = "minor", "Modificaciones menores"

    ctx = _verdict_context(text_similarity, has_text, changed_critical_fields, n_crit)

    return {
        "verdict":         verdict,
        "verdict_label":   verdict_label,
        "verdict_context": ctx,
        "changes":         changes,
        "metadata_diff":   [d for d in metadata_diff if d["changed"]],
        "text_changed":    text_changed,
        "text_similarity": text_similarity,
        "file1": {"name": name1, "size": result1.get("filesize", ""), "hash": hash1},
        "file2": {"name": name2, "size": result2.get("filesize", ""), "hash": hash2},
    }
