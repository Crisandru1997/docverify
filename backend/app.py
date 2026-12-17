import os
import re
import smtplib
import tempfile
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Optional

from dotenv import load_dotenv
load_dotenv()

from flask import Flask, jsonify, redirect, request, send_file
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from supabase import create_client
from werkzeug.utils import secure_filename

from analyzers import analyze_file
from analyzers.content_manipulation import analyze_content_manipulation
from analyzers.deep_forensics import analyze_deep
from analyzers.veryfi_analyzer import analyze_with_veryfi
from comparator import compare_documents
from flow_client import FlowClient
from flow_return import return_url
from pdf_report import generate_pdf

# ── App setup ────────────────────────────────────────────────────────────────

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 42 * 1024 * 1024  # 42 MB — soporta dos archivos de hasta 20 MB cada uno

_origins = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "http://localhost:3000").split(",") if o.strip()]
CORS(app, origins=_origins)

supabase_client = create_client(
    os.environ["SUPABASE_URL"],
    os.environ["SUPABASE_KEY"],
)

limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=[],
    storage_uri="memory://",
)

# ── Constants ─────────────────────────────────────────────────────────────────

ALLOWED_EXTENSIONS = {".pdf", ".docx", ".doc", ".jpg", ".jpeg", ".png", ".tiff", ".tif"}

# Magic byte signatures — validates actual file content, not just extension
_EXT_MAGIC: dict[str, list[bytes]] = {
    ".pdf":  [b"%PDF"],
    ".docx": [b"PK\x03\x04"],
    ".doc":  [b"\xd0\xcf\x11\xe0", b"PK\x03\x04"],
    ".jpg":  [b"\xff\xd8\xff"],
    ".jpeg": [b"\xff\xd8\xff"],
    ".png":  [b"\x89PNG"],
    ".tiff": [b"II*\x00", b"MM\x00*"],
    ".tif":  [b"II*\x00", b"MM\x00*"],
}

UUID_RE = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$")

MONTHLY_LIMIT = 20
ANON_LIMIT    = 3

flow = FlowClient(
    api_key    = os.environ.get("FLOW_API_KEY", ""),
    secret_key = os.environ.get("FLOW_SECRET_KEY", ""),
    sandbox    = os.getenv("FLOW_SANDBOX", "true").lower() == "true",
)
FLOW_PLAN_ID     = os.environ.get("FLOW_PLAN_ID", "")
FRONTEND_URL     = os.environ.get("FRONTEND_URL", "https://www.docverify.cl")
BACKEND_URL      = os.environ.get("BACKEND_URL", "https://docverify-tvvx.onrender.com")
FLOW_API_KEY_SET = bool(os.environ.get("FLOW_API_KEY") and os.environ.get("FLOW_SECRET_KEY"))
PRO_PLAN_PRICE   = 9990   # CLP
PRO_PLAN_DAYS    = 30


# ── Helpers ───────────────────────────────────────────────────────────────────

def _require_auth():
    """Valida el Bearer token via Supabase Auth. Retorna (user_id, None) o (None, response_tuple)."""
    token = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
    if not token:
        return None, (jsonify({"error": "auth_required"}), 401)
    try:
        user_response = supabase_client.auth.get_user(token)
        return user_response.user.id, None
    except Exception:
        return None, (jsonify({"error": "invalid_token"}), 401)


def _check_monthly_limit(user_id: str):
    """Retorna (allowed: bool, reset_date_iso: str)."""
    start = date.today().replace(day=1).isoformat()
    today = date.today()
    if today.month == 12:
        reset = date(today.year + 1, 1, 1)
    else:
        reset = date(today.year, today.month + 1, 1)
    resp = (
        supabase_client.table("analyses")
        .select("id", count="exact")
        .eq("user_id", user_id)
        .gte("created_at", start)
        .execute()
    )
    return (resp.count or 0) < MONTHLY_LIMIT, reset.isoformat()


def _get_client_ip() -> str:
    forwarded = request.headers.get("X-Forwarded-For", "")
    return forwarded.split(",")[0].strip() if forwarded else (request.remote_addr or "unknown")


def _check_anon_limit(ip: str):
    """Retorna (allowed: bool, None). Fail-open si la BD no responde."""
    try:
        resp = (
            supabase_client.table("anon_usage")
            .select("count")
            .eq("ip", ip)
            .maybe_single()
            .execute()
        )
        current = resp.data["count"] if (resp and resp.data) else 0
        return current < ANON_LIMIT, None
    except Exception:
        return True, None


def _increment_anon_usage(ip: str) -> None:
    try:
        supabase_client.rpc("increment_anon_usage", {"p_ip": ip}).execute()
    except Exception:
        app.logger.exception("anon usage increment failed for ip=%s", ip)


def _valid_magic(stream, ext: str) -> bool:
    """Check that the first bytes match the declared file extension."""
    header = stream.read(8)
    stream.seek(0)
    return any(header[: len(sig)] == sig for sig in _EXT_MAGIC.get(ext, []))


def _merge_deep(result: dict, deep: Optional[dict]) -> dict:
    """Integra los resultados del análisis estructural profundo en el resultado principal."""
    result["deep_analysis"] = deep
    if not deep:
        return result
    deduction = deep.get("score_deduction", 0)
    if deduction:
        result["score"] = max(0, result["score"] - deduction)
    return result


def _merge_content(result: dict, content: Optional[dict]) -> dict:
    """Integra los resultados de detección de manipulación de contenido."""
    result["content_analysis"] = content
    if not content:
        return result
    deduction = content.get("score_deduction", 0)
    if deduction:
        result["score"] = max(0, result["score"] - deduction)
    return result


def _merge_veryfi(result: dict, veryfi: Optional[dict]) -> dict:
    if not veryfi:
        result["ai_analysis"] = None
        return result

    new_critical = veryfi["new_critical"]
    new_warnings = veryfi["new_warnings"]

    if new_critical or new_warnings:
        result["critical"] = [{"label": i["label"], "desc": i["desc"]} for i in new_critical] + result["critical"]
        result["warnings"] = [{"label": i["label"], "desc": i["desc"]} for i in new_warnings] + result["warnings"]
        deduction = sum(i["deduction"] for i in new_critical) + sum(i["deduction"] for i in new_warnings)
        result["score"] = max(0, result["score"] - deduction)

    result["ai_analysis"] = {
        "fraud_color":      veryfi["fraud_color"],
        "fraud_score":      veryfi["fraud_score"],
        "detected_labels":  veryfi["detected_labels"],
    }
    return result


# ── Security headers (all responses) ─────────────────────────────────────────

@app.after_request
def set_security_headers(response):
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
    response.headers["Referrer-Policy"] = "no-referrer"
    return response


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/upload", methods=["POST"])
@limiter.limit("10 per minute; 60 per hour")
def upload():
    raw_token = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
    is_anon = not bool(raw_token)
    user_id = None
    ip = None

    if not is_anon:
        user_id, err = _require_auth()
        if err:
            return err
        if not _is_pro(user_id):
            allowed, reset_date = _check_monthly_limit(user_id)
            if not allowed:
                return jsonify({"error": "limit_reached", "reset_date": reset_date}), 429
    else:
        ip = _get_client_ip()
        allowed, _ = _check_anon_limit(ip)
        if not allowed:
            return jsonify({"error": "anon_limit_reached"}), 429

    if "file" not in request.files:
        return jsonify({"error": "No se recibió ningún archivo"}), 400

    f = request.files["file"]
    if not f.filename:
        return jsonify({"error": "Nombre de archivo vacío"}), 400

    # Sanitize filename to prevent path traversal
    safe_name = secure_filename(f.filename)
    if not safe_name:
        return jsonify({"error": "Nombre de archivo inválido"}), 400

    ext = os.path.splitext(safe_name)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return jsonify({"error": f"Tipo de archivo no soportado: {ext}"}), 415

    # Validate magic bytes — extension alone is not enough
    if not _valid_magic(f.stream, ext):
        return jsonify({"error": "El contenido del archivo no corresponde a su extensión"}), 415

    file_id = str(uuid.uuid4())

    with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp:
        f.save(tmp.name)
        tmp_path = tmp.name

    try:
        with ThreadPoolExecutor(max_workers=4) as executor:
            fut_main    = executor.submit(analyze_file, tmp_path, safe_name)
            fut_veryfi  = executor.submit(analyze_with_veryfi, tmp_path)
            fut_deep    = executor.submit(analyze_deep, tmp_path, safe_name, None)
            fut_content = executor.submit(analyze_content_manipulation, tmp_path, safe_name, None)

        result  = fut_main.result()
        veryfi  = fut_veryfi.result()
        deep    = fut_deep.result()
        content = fut_content.result()
        result  = _merge_veryfi(result, veryfi)
        result  = _merge_deep(result, deep)
        result  = _merge_content(result, content)

        supabase_client.table("analyses").insert({"id": file_id, "user_id": user_id, **result}).execute()
    except Exception:
        app.logger.exception("Analysis failed for file_id=%s", file_id)
        os.unlink(tmp_path)
        return jsonify({"error": "Error interno durante el análisis. Intenta nuevamente."}), 500

    os.unlink(tmp_path)

    if is_anon:
        _increment_anon_usage(ip)

    return jsonify({"id": file_id})


@app.route("/result/<file_id>", methods=["GET"])
def get_result(file_id):
    if not UUID_RE.match(file_id):
        return jsonify({"error": "ID inválido"}), 400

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
    if not UUID_RE.match(file_id):
        return jsonify({"error": "ID inválido"}), 400

    try:
        row = supabase_client.table("analyses").select("*").eq("id", file_id).single().execute()
        result = row.data
    except Exception:
        result = None

    if result is None:
        return jsonify({"error": "Resultado no encontrado"}), 404

    try:
        pdf_bytes = generate_pdf(result)
    except Exception:
        app.logger.exception("PDF generation failed for file_id=%s", file_id)
        return jsonify({"error": "Error al generar el informe PDF"}), 500

    safe_name = secure_filename(result.get("filename", "documento").rsplit(".", 1)[0] or "documento")

    from flask import Response
    response = Response(
        pdf_bytes,
        mimetype="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="docverify-{safe_name}.pdf"',
            "Content-Length": str(len(pdf_bytes)),
        },
    )
    return response


# ── Compare route ─────────────────────────────────────────────────────────────

@app.route("/compare", methods=["POST"])
@limiter.limit("5 per minute; 30 per hour")
def compare():
    user_id, err = _require_auth()
    if err:
        return err
    if not _is_pro(user_id):
        return jsonify({"error": "pro_required"}), 403

    if "file1" not in request.files or "file2" not in request.files:
        return jsonify({"error": "Se requieren dos archivos (file1 y file2)"}), 400

    f1 = request.files["file1"]
    f2 = request.files["file2"]

    # Validar ambos archivos
    validated = []
    for label, fobj in [("file1", f1), ("file2", f2)]:
        if not fobj.filename:
            return jsonify({"error": f"{label}: nombre de archivo vacío"}), 400
        safe = secure_filename(fobj.filename)
        ext  = os.path.splitext(safe)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            return jsonify({"error": f"{label}: tipo no soportado ({ext})"}), 415
        if not _valid_magic(fobj.stream, ext):
            return jsonify({"error": f"{label}: contenido no coincide con la extensión"}), 415
        validated.append((safe, ext, fobj))

    tmp_paths = []
    try:
        tmps = []
        for safe, ext, fobj in validated:
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=ext)
            fobj.save(tmp.name)
            tmp.close()
            tmp_paths.append(tmp.name)
            tmps.append((safe, tmp.name))

        (name1, path1), (name2, path2) = tmps

        with ThreadPoolExecutor(max_workers=4) as ex:
            fut1    = ex.submit(analyze_file, path1, name1)
            fut2    = ex.submit(analyze_file, path2, name2)
            futd1   = ex.submit(analyze_deep, path1, name1, None)
            futd2   = ex.submit(analyze_deep, path2, name2, None)
        result1 = fut1.result()
        result2 = fut2.result()
        deep1   = futd1.result()
        deep2   = futd2.result()

        comparison = compare_documents(path1, name1, path2, name2, result1, result2)

        # Consistencia de software entre versiones
        soft1 = set(deep1["detected_software"]) if deep1 else set()
        soft2 = set(deep2["detected_software"]) if deep2 else set()
        if soft1 and soft2 and soft1 != soft2:
            only1 = soft1 - soft2
            only2 = soft2 - soft1
            comparison["software_consistency"] = {
                "match":  False,
                "soft1":  list(soft1),
                "soft2":  list(soft2),
                "only1":  list(only1),
                "only2":  list(only2),
                "label":  "Software diferente detectado entre versiones",
                "human":  (
                    f"La versión 1 tiene la huella binaria de {', '.join(only1)} "
                    f"mientras que la versión 2 muestra patrones de {', '.join(only2)}. "
                    "Si ambas versiones debieran provenir del mismo proceso, "
                    "esta diferencia puede indicar que una de ellas fue generada o editada con un software distinto."
                ),
            }
        elif soft1 and soft2 and soft1 == soft2:
            comparison["software_consistency"] = {
                "match":  True,
                "soft1":  list(soft1),
                "soft2":  list(soft2),
                "label":  "Misma huella de software en ambas versiones",
                "human":  f"Ambos documentos tienen la huella binaria de {', '.join(soft1)}, lo que sugiere que fueron generados por el mismo software.",
            }
        else:
            comparison["software_consistency"] = None

    except Exception:
        app.logger.exception("compare failed")
        return jsonify({"error": "Error interno durante la comparación"}), 500
    finally:
        for p in tmp_paths:
            try:
                os.unlink(p)
            except OSError:
                pass

    return jsonify(comparison)


# ── Subscription helpers ──────────────────────────────────────────────────────

def _get_or_create_flow_customer(user_id: str, email: str, name: str) -> dict:
    row = (
        supabase_client.table("subscriptions")
        .select("flow_customer_id")
        .eq("user_id", user_id)
        .maybe_single()
        .execute()
    )
    if row and row.data and row.data.get("flow_customer_id"):
        return {"customerId": row.data["flow_customer_id"]}

    customer = flow.create_customer(name=name, email=email, external_id=user_id)
    supabase_client.table("subscriptions").upsert(
        {"user_id": user_id, "flow_customer_id": customer["customerId"], "plan": "free", "status": "inactive"},
        on_conflict="user_id",
    ).execute()
    return customer


def _is_pro(user_id: str) -> bool:
    try:
        row = (
            supabase_client.table("subscriptions")
            .select("plan,status,current_period_end")
            .eq("user_id", user_id)
            .maybe_single()
            .execute()
        )
        if not (row and row.data):
            return False
        d = row.data
        if d.get("plan") != "pro" or d.get("status") != "active":
            return False
        # Verificar que no haya vencido
        period_end = d.get("current_period_end")
        if period_end:
            try:
                end_dt = datetime.fromisoformat(period_end.replace("Z", "+00:00"))
                if end_dt.replace(tzinfo=None) < datetime.utcnow():
                    # Vencido — actualizar a expired automáticamente
                    supabase_client.table("subscriptions").update(
                        {"status": "expired", "updated_at": date.today().isoformat()}
                    ).eq("user_id", user_id).execute()
                    return False
            except Exception:
                pass
        return True
    except Exception:
        return False


# ── Subscription routes ───────────────────────────────────────────────────────

@app.route("/subscription/start", methods=["POST"])
def subscription_start():
    token = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
    if not token:
        return jsonify({"error": "auth_required"}), 401
    try:
        user_resp = supabase_client.auth.get_user(token)
        user = user_resp.user
    except Exception:
        return jsonify({"error": "invalid_token"}), 401

    if not FLOW_API_KEY_SET:
        return jsonify({"error": "Flow no configurado"}), 503

    try:
        # Pago único: /payment/create (no requiere contrato de cargo automático)
        order_id = f"docverify-pro-{user.id[:8]}-{uuid.uuid4().hex[:8]}"
        result   = flow.create_payment(
            commerce_order   = order_id,
            subject          = "DocVerify Plan Pro - 1 mes",
            amount           = PRO_PLAN_PRICE,
            email            = user.email,
            url_confirmation = f"{BACKEND_URL}/flow/webhook",
            url_return       = f"{BACKEND_URL}/subscription/return",
        )
        # Guardar order_id para vincularlo al usuario cuando llegue el webhook
        supabase_client.table("subscriptions").upsert(
            {
                "user_id":               user.id,
                "flow_subscription_id":  order_id,
                "plan":                  "free",
                "status":                "pending_payment",
                "updated_at":            date.today().isoformat(),
            },
            on_conflict="user_id",
        ).execute()
        return jsonify({"redirect_url": f"{result['url']}?token={result['token']}"})
    except Exception:
        app.logger.exception("subscription_start failed")
        return jsonify({"error": "Error al iniciar suscripción"}), 500


@app.route("/subscription/confirm", methods=["POST"])
def subscription_confirm():
    token = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
    if not token:
        return jsonify({"error": "auth_required"}), 401
    try:
        user_resp = supabase_client.auth.get_user(token)
        user_id   = user_resp.user.id
    except Exception:
        return jsonify({"error": "invalid_token"}), 401

    data       = request.get_json(silent=True) or {}
    flow_token = data.get("token")
    if not flow_token:
        return jsonify({"error": "token requerido"}), 400

    try:
        payment = flow.get_payment_status(flow_token)
        if payment.get("status") != 2:  # 2 = pagado
            return jsonify({"error": "Pago no completado"}), 400

        period_end = (datetime.utcnow() + timedelta(days=PRO_PLAN_DAYS)).isoformat()
        supabase_client.table("subscriptions").upsert(
            {
                "user_id":            user_id,
                "plan":               "pro",
                "status":             "active",
                "current_period_end": period_end,
                "updated_at":         date.today().isoformat(),
            },
            on_conflict="user_id",
        ).execute()
        try:
            order_ref = payment.get("commerceOrder", "")
            existing  = (
                supabase_client.table("payments")
                .select("id")
                .eq("flow_order", order_ref)
                .maybe_single()
                .execute()
            )
            if not (existing and existing.data):
                supabase_client.table("payments").insert({
                    "user_id":     user_id,
                    "amount":      PRO_PLAN_PRICE,
                    "currency":    "CLP",
                    "status":      "paid",
                    "description": "DocVerify Plan Pro — 1 mes",
                    "flow_order":  order_ref,
                }).execute()
        except Exception:
            pass
        return jsonify({"plan": "pro"})
    except Exception:
        app.logger.exception("subscription_confirm failed")
        return jsonify({"error": "Error al confirmar suscripción"}), 500


@app.route("/subscription/cancel", methods=["POST"])
def subscription_cancel():
    token = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
    if not token:
        return jsonify({"error": "auth_required"}), 401
    try:
        user_resp = supabase_client.auth.get_user(token)
        user_id   = user_resp.user.id
    except Exception:
        return jsonify({"error": "invalid_token"}), 401

    try:
        row = (
            supabase_client.table("subscriptions")
            .select("flow_subscription_id")
            .eq("user_id", user_id)
            .maybe_single()
            .execute()
        )
        sub_id = row and row.data and row.data.get("flow_subscription_id")
        if sub_id:
            try:
                flow.cancel_subscription(sub_id)
            except Exception:
                pass  # Puede no ser un subscription ID real — ignorar

        # Siempre persiste la cancelación en Supabase
        supabase_client.table("subscriptions").update(
            {"status": "cancelled", "updated_at": date.today().isoformat()}
        ).eq("user_id", user_id).execute()
        return jsonify({"cancelled": True})
    except Exception:
        app.logger.exception("subscription_cancel failed")
        return jsonify({"error": "Error al cancelar suscripción"}), 500


@app.route("/subscription/status", methods=["GET"])
def subscription_status():
    token = request.headers.get("Authorization", "").removeprefix("Bearer ").strip()
    if not token:
        return jsonify({"error": "auth_required"}), 401
    try:
        user_resp = supabase_client.auth.get_user(token)
        user_id   = user_resp.user.id
    except Exception:
        return jsonify({"error": "invalid_token"}), 401

    try:
        row = (
            supabase_client.table("subscriptions")
            .select("plan,status,current_period_end")
            .eq("user_id", user_id)
            .maybe_single()
            .execute()
        )
        if row.data:
            return jsonify(row.data)
        return jsonify({"plan": "free", "status": "inactive", "current_period_end": None})
    except Exception:
        return jsonify({"plan": "free", "status": "inactive", "current_period_end": None})


@app.route("/subscription/return", methods=["GET", "POST"])
def subscription_return():
    """Flow redirige aquí (POST) tras el pago. Convertimos a GET hacia el frontend."""
    token = request.values.get("token", "")
    return redirect(return_url(FRONTEND_URL, token), code=302)


@app.route("/flow/webhook", methods=["POST"])
def flow_webhook():
    wh_token = request.form.get("token")
    if not wh_token:
        return "", 400
    try:
        payment = flow.get_payment_status(wh_token)
        if payment.get("status") == 2:  # 2 = pagado exitosamente
            order_id = payment.get("commerceOrder", "")
            if order_id:
                period_end = (datetime.utcnow() + timedelta(days=PRO_PLAN_DAYS)).isoformat()
                supabase_client.table("subscriptions").update(
                    {
                        "plan":               "pro",
                        "status":             "active",
                        "current_period_end": period_end,
                        "updated_at":         date.today().isoformat(),
                    }
                ).eq("flow_subscription_id", order_id).execute()
                # Registrar pago solo si no existe ya (evita duplicados con /confirm)
                try:
                    existing = (
                        supabase_client.table("payments")
                        .select("id")
                        .eq("flow_order", order_id)
                        .maybe_single()
                        .execute()
                    )
                    if not (existing and existing.data):
                        sub_row = (
                            supabase_client.table("subscriptions")
                            .select("user_id")
                            .eq("flow_subscription_id", order_id)
                            .maybe_single()
                            .execute()
                        )
                        if sub_row and sub_row.data:
                            supabase_client.table("payments").insert({
                                "user_id":     sub_row.data["user_id"],
                                "amount":      PRO_PLAN_PRICE,
                                "currency":    "CLP",
                                "status":      "paid",
                                "description": "DocVerify Plan Pro — 1 mes",
                                "flow_order":  order_id,
                            }).execute()
                except Exception:
                    pass
    except Exception:
        app.logger.exception("flow webhook error")
    return "", 200


@app.route("/support/contact", methods=["POST"])
@limiter.limit("5 per hour")
def support_contact():
    data    = request.get_json(silent=True) or {}
    name    = str(data.get("name",    "")).strip()[:100]
    email   = str(data.get("email",   "")).strip()[:200]
    subject = str(data.get("subject", "")).strip()[:200]
    message = str(data.get("message", "")).strip()[:2000]

    if not name or not email or not message:
        return jsonify({"error": "Nombre, email y mensaje son requeridos"}), 400

    # Guardar en Supabase
    try:
        supabase_client.table("contact_messages").insert({
            "name": name, "email": email, "subject": subject, "message": message,
        }).execute()
    except Exception:
        app.logger.exception("contact_messages insert failed")

    # Enviar email si SMTP está configurado
    smtp_user     = os.environ.get("SMTP_USER", "")
    smtp_pass     = os.environ.get("SMTP_PASS", "")
    contact_email = os.environ.get("CONTACT_EMAIL", "contacto@cristiandev.cl")

    if smtp_user and smtp_pass:
        try:
            msg = MIMEMultipart("alternative")
            msg["From"]    = smtp_user
            msg["To"]      = contact_email
            msg["Subject"] = f"[DocVerify Soporte] {subject or 'Consulta sin asunto'}"
            body = f"De: {name} <{email}>\n\n{message}"
            msg.attach(MIMEText(body, "plain", "utf-8"))
            with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
        except Exception:
            app.logger.exception("support email send failed")

    return jsonify({"ok": True})


@app.route("/healthz", methods=["GET"])
def healthz():
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(debug=os.getenv("FLASK_ENV") == "development", port=5001)
