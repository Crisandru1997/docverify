import os
import tempfile
import uuid
from concurrent.futures import ThreadPoolExecutor

from dotenv import load_dotenv
load_dotenv()

from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
from supabase import create_client

from analyzers import analyze_file
from analyzers.veryfi_analyzer import analyze_with_veryfi

app = Flask(__name__)

_origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")]
CORS(app, origins=_origins)

supabase_client = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_KEY"],
)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc", ".jpg", ".jpeg", ".png", ".tiff", ".tif"}


def _merge_veryfi(result: dict, veryfi: dict | None) -> dict:
    """
    Integra los hallazgos de Veryfi en el resultado existente.
    Agrega alertas al principio para que sean visibles primero y
    ajusta el score restando las deducciones correspondientes.
    """
    if not veryfi:
        result["ai_analysis"] = None
        return result

    new_critical = veryfi["new_critical"]
    new_warnings = veryfi["new_warnings"]

    if new_critical or new_warnings:
        # Insertar alertas de Veryfi al principio de cada lista
        result["critical"] = [{"label": i["label"], "desc": i["desc"]} for i in new_critical] + result["critical"]
        result["warnings"] = [{"label": i["label"], "desc": i["desc"]} for i in new_warnings] + result["warnings"]
        # Ajustar score sumando las deducciones de Veryfi
        deduction = sum(i["deduction"] for i in new_critical) + sum(i["deduction"] for i in new_warnings)
        result["score"] = max(0, result["score"] - deduction)

    result["ai_analysis"] = {
        "fraud_color":      veryfi["fraud_color"],
        "fraud_score":      veryfi["fraud_score"],
        "detected_labels":  veryfi["detected_labels"],
    }
    return result


@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return jsonify({"error": "No se recibió ningún archivo"}), 400

    f = request.files["file"]
    if not f.filename:
        return jsonify({"error": "Nombre de archivo vacío"}), 400

    ext = os.path.splitext(f.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({"error": f"Tipo de archivo no soportado: {ext}"}), 415

    file_id = str(uuid.uuid4())

    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        f.save(tmp.name)
        tmp_path = tmp.name

    try:
        # Ejecutar análisis principal y Veryfi en paralelo
        with ThreadPoolExecutor(max_workers=2) as executor:
            fut_main   = executor.submit(analyze_file, tmp_path, f.filename)
            fut_veryfi = executor.submit(analyze_with_veryfi, tmp_path)

        result = fut_main.result()
        veryfi = fut_veryfi.result()
        result = _merge_veryfi(result, veryfi)

        supabase_client.table("analyses").insert({"id": file_id, **result}).execute()
    except Exception as e:
        os.unlink(tmp_path)
        return jsonify({"error": f"Error durante el análisis: {str(e)}"}), 500

    os.unlink(tmp_path)
    return jsonify({"id": file_id})


@app.route("/result/<file_id>", methods=["GET"])
def get_result(file_id):
    try:
        row = supabase_client.table("analyses").select("*").eq("id", file_id).single().execute()
        result = row.data
    except Exception:
        result = None

    if result is None:
        return jsonify({"error": "Resultado no encontrado"}), 404
    return jsonify(result)


@app.route("/report/<file_id>", methods=["GET"])
def get_report(file_id):
    try:
        row = supabase_client.table("analyses").select("*").eq("id", file_id).single().execute()
        result = row.data
    except Exception:
        result = None

    if result is None:
        return jsonify({"error": "Resultado no encontrado"}), 404

    lines = [
        "=" * 60,
        "INFORME DOCVERIFY — VERIFICACIÓN FORENSE DE DOCUMENTOS",
        "=" * 60,
        f"Archivo:     {result['filename']}",
        f"Tipo:        {result['filetype']}",
        f"Tamaño:      {result['filesize']}",
        f"Analizado:   {result['scanned']}",
        f"Score:       {result['score']}/100",
        "",
    ]

    if result["critical"]:
        lines.append("ALERTAS CRÍTICAS")
        lines.append("-" * 40)
        for item in result["critical"]:
            lines.append(f"  ✗ {item['label']}")
            lines.append(f"    {item['desc']}")
        lines.append("")

    if result["warnings"]:
        lines.append("ADVERTENCIAS")
        lines.append("-" * 40)
        for item in result["warnings"]:
            lines.append(f"  ⚠ {item['label']}")
            lines.append(f"    {item['desc']}")
        lines.append("")

    if result["ok"]:
        lines.append("VERIFICACIONES CORRECTAS")
        lines.append("-" * 40)
        for item in result["ok"]:
            lines.append(f"  ✓ {item['label']}")
        lines.append("")

    if result["meta"]:
        lines.append("PROPIEDADES DEL DOCUMENTO")
        lines.append("-" * 40)
        for m in result["meta"]:
            lines.append(f"  {m['k']:30s} {m['v']}")
        lines.append("")

    report_text = "\n".join(lines)

    tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".txt", mode="w", encoding="utf-8")
    tmp.write(report_text)
    tmp.close()

    safe_name = result["filename"].rsplit(".", 1)[0]
    return send_file(
        tmp.name,
        as_attachment=True,
        download_name=f"docverify-{safe_name}.txt",
        mimetype="text/plain",
    )


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_ENV") == "development", port=5001)
