import os
from typing import Optional

# Mapeo de tipos de fraude Veryfi → labels, descripciones y deductions
FRAUD_TYPE_MAP = {
    "ai_generated": {
        "label": "Documento generado con IA",
        "desc": "Las características visuales y técnicas son consistentes con contenido generado por inteligencia artificial, no con un documento original.",
        "deduction": 30,
        "severity": "critical",
    },
    "digital_tampering": {
        "label": "Manipulación digital detectada",
        "desc": "Se encontraron modificaciones digitales en el documento, típicas de software de retoque de imágenes.",
        "deduction": 25,
        "severity": "critical",
    },
    "screenshot": {
        "label": "Captura de pantalla detectada",
        "desc": "El documento parece ser una captura de pantalla de un documento digital, no el archivo original.",
        "deduction": 20,
        "severity": "critical",
    },
    "lcd_photo": {
        "label": "Fotografía de pantalla LCD",
        "desc": "El documento parece haber sido fotografiado desde una pantalla, no es un original físico ni digital.",
        "deduction": 20,
        "severity": "critical",
    },
    "handwritten_characters": {
        "label": "Escritura manual en campos clave",
        "desc": "Se detectó escritura a mano en campos importantes del documento, lo que puede indicar alteraciones sobre un documento impreso.",
        "deduction": 10,
        "severity": "warning",
    },
    "fraudulent_pdf": {
        "label": "Estructura PDF sospechosa",
        "desc": "La estructura interna del PDF presenta patrones asociados con documentos fraudulentos.",
        "deduction": 25,
        "severity": "critical",
    },
    "not_a_document": {
        "label": "No es un documento válido",
        "desc": "El archivo no presenta las características de un documento legítimo.",
        "deduction": 15,
        "severity": "warning",
    },
}


def analyze_with_veryfi(file_path: str) -> Optional[dict]:
    """
    Llama a la API de Veryfi para detección de fraude/IA.
    Devuelve None si las credenciales no están configuradas o si ocurre un error.
    """
    import sys

    client_id     = os.getenv("VERYFI_CLIENT_ID")
    client_secret = os.getenv("VERYFI_CLIENT_SECRET")
    username      = os.getenv("VERYFI_USERNAME")
    api_key       = os.getenv("VERYFI_API_KEY")

    if not all([client_id, client_secret, username, api_key]):
        print("[Veryfi] Credenciales no configuradas — análisis de IA omitido.", file=sys.stderr)
        return None

    try:
        from veryfi import Client
        client = Client(client_id, client_secret, username, api_key)
        data = client.process_document(
            file_path,
            categories=[],
            delete_after_processing=True,
            max_pages_to_process=1,
        )
        print(f"[Veryfi] Respuesta recibida. fraud={data.get('meta', {}).get('fraud')}", file=sys.stderr)
    except Exception as exc:
        print(f"[Veryfi] Error al llamar la API: {type(exc).__name__}", file=sys.stderr)
        return None

    meta        = data.get("meta", {})
    fraud       = meta.get("fraud", {})
    fraud_types = fraud.get("types", [])
    fraud_score = float(fraud.get("score", 0.0))
    fraud_color = fraud.get("color", "green")

    new_critical = []
    new_warnings = []
    detected_labels = []

    for ftype in fraud_types:
        info = FRAUD_TYPE_MAP.get(ftype)
        if not info:
            continue
        item = {"label": info["label"], "desc": info["desc"], "deduction": info["deduction"]}
        detected_labels.append(info["label"])
        if info["severity"] == "critical":
            new_critical.append(item)
        else:
            new_warnings.append(item)

    return {
        "fraud_color":      fraud_color,
        "fraud_score":      fraud_score,
        "fraud_types":      fraud_types,
        "detected_labels":  detected_labels,
        "new_critical":     new_critical,
        "new_warnings":     new_warnings,
    }
