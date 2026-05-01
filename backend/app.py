import os
import tempfile
import uuid

from dotenv import load_dotenv
load_dotenv()

from flask import Flask, jsonify, request, send_file
from flask_cors import CORS
from supabase import create_client

from analyzers import analyze_file

app = Flask(__name__)

_origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",")]
CORS(app, origins=_origins)

supabase_client = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_KEY"],
)

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc", ".jpg", ".jpeg", ".png", ".tiff", ".tif"}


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
        result = analyze_file(tmp_path, f.filename)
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
