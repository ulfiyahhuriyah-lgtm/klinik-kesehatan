from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MAIN_PY = BASE_DIR / "app" / "main.py"
INDEX_HTML = BASE_DIR.parent / "frontend" / "index.html"

# 1. Tulis ulang app/main.py secara utuh dan bersih
main_code = '''import base64
import hashlib
import hmac
import json
import os
import random
import sqlite3
import string
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from pathlib import Path

from starlette.applications import Starlette
from starlette.middleware.cors import CORSMiddleware
from starlette.responses import FileResponse, JSONResponse
from starlette.routing import Route

from app.database import get_db, init_db
from app.seed import hash_password, run_seed

SECRET_KEY = os.environ.get("JWT_SECRET", "klinik-hijau-secret-key-2026")
FRONTEND_INDEX = Path(__file__).resolve().parent.parent.parent / "frontend" / "index.html"

POLI_PREFIX = {
    "Poli Umum": "U",
    "Poli Gigi": "G",
    "Poli Anak": "A",
    "Poli Kandungan": "K",
}

def verify_password(password: str, stored: str) -> bool:
    try:
        salt, digest = stored.split("$", 1)
        check = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000).hex()
        return hmac.compare_digest(check, digest)
    except Exception:
        return False

def create_token(payload: dict) -> str:
    data = dict(payload)
    data["exp"] = int((datetime.utcnow() + timedelta(hours=24)).timestamp())
    raw = json.dumps(data, separators=(",", ":")).encode()
    b64 = base64.urlsafe_b64encode(raw).decode().rstrip("=")
    sig = hmac.new(SECRET_KEY.encode(), b64.encode(), hashlib.sha256).hexdigest()
    return f"{b64}.{sig}"

def decode_token(auth_header: str):
    if not auth_header or not auth_header.startswith("Bearer "):
        return None
    token = auth_header.split(" ", 1)[1].strip()
    try:
        b64, sig = token.split(".", 1)
        expected = hmac.new(SECRET_KEY.encode(), b64.encode(), hashlib.sha256).hexdigest()
        if not hmac.compare_digest(sig, expected):
            return None
        padded = b64 + "=" * (-len(b64) % 4)
        payload = json.loads(base64.urlsafe_b64decode(padded).decode())
        if payload.get("exp", 0) < int(datetime.utcnow().timestamp()):
            return None
        return payload
    except Exception:
        return None

def get_current_user(request):
    return decode_token(request.headers.get("Authorization", ""))

async def homepage(request):
    if FRONTEND_INDEX.exists():
        return FileResponse(FRONTEND_INDEX)
    return JSONResponse({"message": "Frontend tidak ditemukan"}, status_code=404)

async def register(request):
    body = await request.json()
    name = (body.get("name") or "").strip()
    email = (body.get("email") or "").strip().lower()
    phone = (body.get("phone") or "").strip()
    password = body.get("password") or ""

    if not name or not email or not password:
        return JSONResponse({"detail": "Nama, email, dan kata sandi wajib diisi."}, status_code=400)
    if len(password) < 6:
        return JSONResponse({"detail": "Kata sandi minimal 6 karakter."}, status_code=400)

    conn = get_db()
    try:
        with conn:
            cur = conn.execute(
                "INSERT INTO users (name, email, phone, password_hash, role) VALUES (?, ?, ?, ?, 'PATIENT')",
                (name, email, phone, hash_password(password))
            )
            user_id = cur.lastrowid
        token = create_token({"id": user_id, "name": name, "email": email, "phone": phone, "role": "PATIENT"})
        return JSONResponse({
            "token": token,
            "user": {"id": user_id, "name": name, "email": email, "phone": phone, "role": "PATIENT"}
        }, status_code=201)
    except sqlite3.IntegrityError:
        return JSONResponse({"detail": "Email sudah terdaftar. Silakan masuk."}, status_code=409)
    finally:
        conn.close()

async def login(request):
    body = await request.json()
    email = (body.get("email") or "").strip().lower()
    password = body.get("password") or ""

    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    conn.close()

    if not user or not verify_password(password, user["password_hash"]):
        return JSONResponse({"detail": "Email atau kata sandi tidak sesuai."}, status_code=401)

    user_data = {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "phone": user["phone"],
        "role": user["role"],
    }
    return JSONResponse({"token": create_token(user_data), "user": user_data})

async def list_doctors(request):
    poli = request.query_params.get("poli")
    conn = get_db()
    if poli:
        rows = conn.execute("SELECT * FROM doctors WHERE poli = ? ORDER BY id", (poli,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM doctors ORDER BY id").fetchall()
    conn.close()
    return JSONResponse([dict(r) for r in rows])

async def get_slots(request):
    doctor_id = request.query_params.get("doctor_id")
    date_str = request.query_params.get("date")
    exclude_id = request.query_params.get("exclude_id")

    if not doctor_id or not date_str:
        return JSONResponse({"detail": "doctor_id dan date wajib diisi."}, status_code=400)

    conn = get_db()
    doc = conn.execute("SELECT * FROM doctors WHERE id = ?", (doctor_id,)).fetchone()
    if not doc:
        conn.close()
        return JSONResponse({"detail": "Dokter tidak ditemukan."}, status_code=404)

    try:
        dt = datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        conn.close()
        return JSONResponse({"detail": "Format tanggal tidak valid."}, status_code=400)

    allowed_days = [int(d) for d in doc["schedule_days"].split(",") if d.strip() != ""]
    if dt.weekday() not in allowed_days:
        conn.close()
        return JSONResponse({"slots": [], "note": "Dokter tidak praktik pada hari ini."})

    if exclude_id:
        booked_rows = conn.execute(
            "SELECT slot_time FROM reservations WHERE doctor_id = ? AND reservation_date = ? AND status != 'DIBATALKAN' AND id != ?",
            (doctor_id, date_str, exclude_id)
        ).fetchall()
    else:
        booked_rows = conn.execute(
            "SELECT slot_time FROM reservations WHERE doctor_id = ? AND reservation_date = ? AND status != 'DIBATALKAN'",
            (doctor_id, date_str)
        ).fetchall()
    conn.close()

    booked_set = {r["slot_time"] for r in booked_rows}
    start_dt = datetime.strptime(f"{date_str} {doc['start_time']}", "%Y-%m-%d %H:%M")
    end_dt = datetime.strptime(f"{date_str} {doc['end_time']}", "%Y-%m-%d %H:%M")
    step = timedelta(minutes=doc["slot_minutes"])

    slots = []
    cur = start_dt
    while cur < end_dt:
        t_str = cur.strftime("%H:%M")
        slots.append({"time": t_str, "available": t_str not in booked_set})
        cur += step

    return JSONResponse({"doctor": dict(doc), "date": date_str, "slots": slots})

async def list_reservations(request):
    user = get_current_user(request)
    if not user:
        return JSONResponse({"detail": "Silakan masuk terlebih dahulu."}, status_code=401)

    conn = get_db()
    if user["role"] == "ADMIN":
        poli_filter = request.query_params.get("poli")
        date_filter = request.query_params.get("date")
        query = """
            SELECT r.*, d.name AS doctor_name, d.specialty AS doctor_specialty
            FROM reservations r
            JOIN doctors d ON r.doctor_id = d.id
            WHERE 1=1
        """
        params = []
        if poli_filter:
            query += " AND r.poli = ?"
            params.append(poli_filter)
        if date_filter:
            query += " AND r.reservation_date = ?"
            params.append(date_filter)
        query += " ORDER BY r.reservation_date DESC, r.queue_number ASC"
        rows = conn.execute(query, params).fetchall()
        conn.close()
        return JSONResponse([dict(r) for r in rows])

    rows = conn.execute(
        """SELECT r.*, d.name AS doctor_name, d.specialty AS doctor_specialty
           FROM reservations r
           JOIN doctors d ON r.doctor_id = d.id
           WHERE r.user_id = ?
           ORDER BY r.reservation_date DESC, r.id DESC""",
        (user["id"],)
    ).fetchall()

    results = []
    for r in rows:
        item = dict(r)
        active_now = conn.execute(
            """SELECT queue_number, patient_name, slot_time
               FROM reservations
               WHERE poli = ? AND reservation_date = ? AND status = 'DIPERIKSA'
               ORDER BY queue_number ASC LIMIT 1""",
            (item["poli"], item["reservation_date"])
        ).fetchone()

        ahead_count = conn.execute(
            """SELECT COUNT(*) AS cnt
               FROM reservations
               WHERE poli = ? AND reservation_date = ? AND status IN ('MENUNGGU', 'DIPERIKSA')
               AND id < ?""",
            (item["poli"], item["reservation_date"], item["id"])
        ).fetchone()["cnt"]

        item["currently_serving"] = dict(active_now) if active_now else None
        item["patients_ahead"] = ahead_count
        results.append(item)

    conn.close()
    return JSONResponse(results)

async def create_reservation(request):
    user = get_current_user(request)
    if not user:
        return JSONResponse({"detail": "Anda harus memiliki akun dan masuk sebelum reservasi."}, status_code=401)

    body = await request.json()
    patient_name = (body.get("patient_name") or "").strip()
    patient_phone = (body.get("patient_phone") or "").strip()
    poli = (body.get("poli") or "").strip()
    doctor_id = body.get("doctor_id")
    reservation_date = (body.get("reservation_date") or "").strip()
    slot_time = (body.get("slot_time") or "").strip()
    complaint = (body.get("complaint") or "").strip()

    if not all([patient_name, patient_phone, poli, doctor_id, reservation_date, slot_time, complaint]):
        return JSONResponse({"detail": "Semua kolom wajib diisi."}, status_code=400)

    conn = get_db()
    try:
        with conn:
            doc = conn.execute("SELECT * FROM doctors WHERE id = ?", (doctor_id,)).fetchone()
            if not doc:
                return JSONResponse({"detail": "Dokter tidak ditemukan."}, status_code=404)

            count_today = conn.execute(
                "SELECT COUNT(*) AS cnt FROM reservations WHERE poli = ? AND reservation_date = ?",
                (poli, reservation_date)
            ).fetchone()["cnt"]
            prefix = POLI_PREFIX.get(poli, "R")
            queue_number = f"{prefix}-{count_today + 1:03d}"

            rand_suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
            booking_code = f"KH-{reservation_date.replace('-', '')[2:]}-{rand_suffix}"
            created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

            cur = conn.execute(
                """INSERT INTO reservations
                   (booking_code, queue_number, user_id, patient_name, patient_phone, poli, doctor_id, reservation_date, slot_time, complaint, status, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'MENUNGGU', ?)""",
                (booking_code, queue_number, user["id"], patient_name, patient_phone, poli, doctor_id, reservation_date, slot_time, complaint, created_at)
            )
            new_id = cur.lastrowid

            conn.execute("UPDATE users SET phone = ? WHERE id = ? AND (phone IS NULL OR phone = '')", (patient_phone, user["id"]))

            created = conn.execute(
                """SELECT r.*, d.name AS doctor_name, d.specialty AS doctor_specialty
                   FROM reservations r JOIN doctors d ON r.doctor_id = d.id
                   WHERE r.id = ?""",
                (new_id,)
            ).fetchone()

        return JSONResponse(dict(created), status_code=201)
    except sqlite3.IntegrityError:
        return JSONResponse({"detail": "Maaf, jam slot tersebut baru saja dipilih pasien lain. Silakan pilih jam lain."}, status_code=409)
    finally:
        conn.close()

async def update_reservation(request):
    user = get_current_user(request)
    if not user:
        return JSONResponse({"detail": "Tidak diizinkan."}, status_code=401)

    res_id = request.path_params["res_id"]
    body = await request.json()

    conn = get_db()
    existing = conn.execute("SELECT * FROM reservations WHERE id = ?", (res_id,)).fetchone()
    if not existing:
        conn.close()
        return JSONResponse({"detail": "Data reservasi tidak ditemukan."}, status_code=404)

    if user["role"] != "ADMIN" and existing["user_id"] != user["id"]:
        conn.close()
        return JSONResponse({"detail": "Anda hanya dapat mengubah reservasi milik sendiri."}, status_code=403)

    if user["role"] != "ADMIN" and existing["status"] in ("SELESAI", "DIBATALKAN"):
        conn.close()
        return JSONResponse({"detail": "Reservasi yang sudah selesai atau dibatalkan tidak dapat diubah."}, status_code=400)

    patient_name = (body.get("patient_name") or existing["patient_name"]).strip()
    patient_phone = (body.get("patient_phone") or existing["patient_phone"]).strip()
    complaint = (body.get("complaint") or existing["complaint"]).strip()
    reservation_date = (body.get("reservation_date") or existing["reservation_date"]).strip()
    slot_time = (body.get("slot_time") or existing["slot_time"]).strip()
    doctor_id = body.get("doctor_id") or existing["doctor_id"]
    poli = (body.get("poli") or existing["poli"]).strip()

    status = existing["status"]
    admin_note = existing["admin_note"]
    if user["role"] == "ADMIN":
        if body.get("status") in ("MENUNGGU", "DIPERIKSA", "SELESAI", "DIBATALKAN"):
            status = body["status"]
        if "admin_note" in body:
            admin_note = (body.get("admin_note") or "").strip()

    try:
        with conn:
            conn.execute(
                """UPDATE reservations
                   SET patient_name = ?, patient_phone = ?, poli = ?, doctor_id = ?,
                       reservation_date = ?, slot_time = ?, complaint = ?, status = ?, admin_note = ?
                   WHERE id = ?""",
                (patient_name, patient_phone, poli, doctor_id, reservation_date, slot_time, complaint, status, admin_note, res_id)
            )
            updated = conn.execute(
                """SELECT r.*, d.name AS doctor_name, d.specialty AS doctor_specialty
                   FROM reservations r JOIN doctors d ON r.doctor_id = d.id
                   WHERE r.id = ?""",
                (res_id,)
            ).fetchone()
        return JSONResponse(dict(updated))
    except sqlite3.IntegrityError:
        return JSONResponse({"detail": "Slot waktu yang dipilih sudah terisi pasien lain."}, status_code=409)
    finally:
        conn.close()

async def delete_reservation(request):
    user = get_current_user(request)
    if not user:
        return JSONResponse({"detail": "Tidak diizinkan."}, status_code=401)

    res_id = request.path_params["res_id"]
    conn = get_db()
    existing = conn.execute("SELECT * FROM reservations WHERE id = ?", (res_id,)).fetchone()
    if not existing:
        conn.close()
        return JSONResponse({"detail": "Reservasi tidak ditemukan."}, status_code=404)

    if user["role"] != "ADMIN" and existing["user_id"] != user["id"]:
        conn.close()
        return JSONResponse({"detail": "Anda tidak berhak menghapus reservasi ini."}, status_code=403)

    with conn:
        conn.execute("DELETE FROM reservations WHERE id = ?", (res_id,))
    conn.close()
    return JSONResponse({"message": "Reservasi berhasil dihapus."})

async def admin_monthly_report(request):
    user = get_current_user(request)
    if not user or user["role"] != "ADMIN":
        return JSONResponse({"detail": "Akses khusus Admin."}, status_code=403)

    month = request.query_params.get("month") or datetime.now().strftime("%Y-%m")
    conn = get_db()

    summary = conn.execute(
        """SELECT
             COUNT(*) AS total,
             SUM(CASE WHEN status = 'SELESAI' THEN 1 ELSE 0 END) AS selesai,
             SUM(CASE WHEN status = 'DIPERIKSA' THEN 1 ELSE 0 END) AS diperiksa,
             SUM(CASE WHEN status = 'MENUNGGU' THEN 1 ELSE 0 END) AS menunggu,
             SUM(CASE WHEN status = 'DIBATALKAN' THEN 1 ELSE 0 END) AS dibatalkan
           FROM reservations
           WHERE strftime('%Y-%m', reservation_date) = ?""",
        (month,)
    ).fetchone()

    per_poli = conn.execute(
        """SELECT poli, COUNT(*) AS jumlah,
                  SUM(CASE WHEN status = 'SELESAI' THEN 1 ELSE 0 END) AS selesai
           FROM reservations
           WHERE strftime('%Y-%m', reservation_date) = ?
           GROUP BY poli
           ORDER BY jumlah DESC""",
        (month,)
    ).fetchall()

    details = conn.execute(
        """SELECT r.*, d.name AS doctor_name
           FROM reservations r
           JOIN doctors d ON r.doctor_id = d.id
           WHERE strftime('%Y-%m', r.reservation_date) = ?
           ORDER BY r.reservation_date ASC, r.queue_number ASC""",
        (month,)
    ).fetchall()
    conn.close()

    return JSONResponse({
        "month": month,
        "summary": {k: (summary[k] or 0) for k in summary.keys()},
        "per_poli": [dict(p) for p in per_poli],
        "details": [dict(d) for d in details],
    })

async def live_queue_board(request):
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_db()
    rows = conn.execute(
        """SELECT poli, queue_number, patient_name, reservation_date, slot_time, status
           FROM reservations
           WHERE reservation_date >= ? AND status IN ('MENUNGGU', 'DIPERIKSA')
           ORDER BY reservation_date ASC, slot_time ASC, queue_number ASC""",
        (today,)
    ).fetchall()
    conn.close()
    return JSONResponse([dict(r) for r in rows])

routes = [
    Route("/", homepage),
    Route("/api/auth/register", register, methods=["POST"]),
    Route("/api/auth/login", login, methods=["POST"]),
    Route("/api/doctors", list_doctors, methods=["GET"]),
    Route("/api/slots", get_slots, methods=["GET"]),
    Route("/api/queue/live", live_queue_board, methods=["GET"]),
    Route("/api/reservations", list_reservations, methods=["GET"]),
    Route("/api/reservations", create_reservation, methods=["POST"]),
    Route("/api/reservations/{res_id:int}", update_reservation, methods=["PUT"]),
    Route("/api/reservations/{res_id:int}", delete_reservation, methods=["DELETE"]),
    Route("/api/admin/reports", admin_monthly_report, methods=["GET"]),
]

@asynccontextmanager
async def lifespan(app):
    init_db()
    conn = get_db()
    count = conn.execute("SELECT COUNT(*) AS c FROM users").fetchone()["c"]
    conn.close()
    if count == 0:
        run_seed()
    yield

app = Starlette(routes=routes, lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)
'''

# 2. Tulis ulang frontend/index.html secara utuh dan bersih
html_code = '''<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Klinik Hijau — Praktik Dokter & Layanan Kesehatan Terpadu</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400;0,9..40,500;0,9..40,700;1,9..40,400&family=IBM+Plex+Mono:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&display=swap" rel="stylesheet">
  <style>
    :root {
      --linen: #F6F4EE;
      --linen-dark: #ECE8DD;
      --paper: #FCFBF8;
      --pine: #1B342E;
      --pine-light: #2E5249;
      --moss-tint: #E4EBE7;
      --ochre: #A65E38;
      --ink: #191C1B;
      --muted: #5B635F;
      --rule: #D6D0C4;
      --rule-strong: #1B342E;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: 'DM Sans', sans-serif;
      background-color: var(--linen);
      color: var(--ink);
      line-height: 1.6;
      -webkit-font-smoothing: antialiased;
    }

    h1, h2, h3, .serif {
      font-family: 'Newsreader', serif;
      font-weight: 500;
      letter-spacing: -0.02em;
    }

    .mono { font-family: 'IBM Plex Mono', monospace; }

    header {
      border-bottom: 1px solid var(--rule-strong);
      background: var(--linen);
      position: sticky;
      top: 0;
      z-index: 40;
    }

    .masthead {
      max-width: 1220px;
      margin: 0 auto;
      padding: 18px 28px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 20px;
    }

    .brand {
      display: flex;
      align-items: baseline;
      gap: 14px;
      cursor: pointer;
    }

    .brand-title {
      font-family: 'Newsreader', serif;
      font-size: 27px;
      font-weight: 600;
      color: var(--pine);
      letter-spacing: -0.03em;
    }

    .brand-tag {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--muted);
    }

    .nav-links {
      display: flex;
      align-items: center;
      gap: 28px;
    }

    .nav-links a {
      font-size: 13.5px;
      color: var(--muted);
      text-decoration: none;
      cursor: pointer;
      padding-bottom: 3px;
      border-bottom: 1.5px solid transparent;
      transition: all 0.2s;
    }

    .nav-links a:hover, .nav-links a.active {
      color: var(--pine);
      border-bottom-color: var(--pine);
    }

    .nav-actions {
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      padding: 10px 20px;
      border-radius: 4px;
      font-size: 13.5px;
      font-weight: 500;
      cursor: pointer;
      border: 1px solid transparent;
      transition: all 0.18s ease;
      font-family: inherit;
      text-decoration: none;
    }

    .btn-primary {
      background: var(--pine);
      color: var(--paper);
      border-color: var(--pine);
    }
    .btn-primary:hover { background: var(--pine-light); }

    .btn-outline {
      background: transparent;
      border-color: var(--pine);
      color: var(--pine);
    }
    .btn-outline:hover { background: var(--moss-tint); }

    .btn-warm {
      background: var(--ochre);
      color: #fff;
    }
    .btn-warm:hover { opacity: 0.9; }

    .btn-ghost {
      background: var(--linen-dark);
      color: var(--ink);
      border-color: var(--rule);
    }
    .btn-ghost:hover { background: #E2DDD0; }

    .btn-danger {
      background: transparent;
      color: #9E2A22;
      border-color: #D8A8A4;
    }
    .btn-danger:hover { background: #F9EAE8; }

    .btn-sm { padding: 6px 13px; font-size: 12.5px; }

    .container {
      max-width: 1220px;
      margin: 0 auto;
      padding: 0 28px;
    }

    .kicker {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.12em;
      color: var(--ochre);
      margin-bottom: 12px;
      display: block;
    }

    .hero-split {
      display: grid;
      grid-template-columns: 1.35fr 0.85fr;
      border-bottom: 1px solid var(--rule-strong);
    }

    .hero-left {
      padding: 72px 48px 72px 0;
      border-right: 1px solid var(--rule);
    }

    .hero-left h1 {
      font-size: clamp(42px, 5.2vw, 66px);
      line-height: 1.03;
      color: var(--pine);
      margin-bottom: 24px;
    }

    .hero-left h1 em {
      font-style: italic;
      font-weight: 400;
      color: var(--ochre);
    }

    .hero-lead {
      font-size: 16.5px;
      color: var(--muted);
      max-width: 560px;
      margin-bottom: 34px;
    }

    .hero-facts {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      border-top: 1px solid var(--rule);
      padding-top: 22px;
      margin-top: 48px;
      gap: 20px;
    }

    .fact-label {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11px;
      text-transform: uppercase;
      color: var(--muted);
      margin-bottom: 4px;
    }

    .fact-val {
      font-family: 'Newsreader', serif;
      font-size: 22px;
      color: var(--pine);
    }

    .hero-right {
      padding: 56px 0 56px 44px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }

    .board-header {
      display: flex;
      justify-content: space-between;
      align-items: baseline;
      border-bottom: 1px solid var(--rule-strong);
      padding-bottom: 12px;
      margin-bottom: 16px;
    }

    .board-row {
      padding: 15px 0;
      border-bottom: 1px solid var(--rule);
    }

    .board-row:last-child { border-bottom: none; }

    .split-section {
      padding: 76px 0;
      border-bottom: 1px solid var(--rule);
    }

    .split-layout {
      display: grid;
      grid-template-columns: 0.8fr 1.4fr;
      gap: 56px;
      align-items: start;
    }

    .sticky-intro {
      position: sticky;
      top: 96px;
    }

    .sticky-intro h2 {
      font-size: 40px;
      line-height: 1.1;
      color: var(--pine);
      margin-bottom: 14px;
    }

    .index-list {
      border-top: 1px solid var(--rule-strong);
    }

    .index-item {
      display: grid;
      grid-template-columns: 64px 1fr;
      gap: 16px;
      padding: 26px 0;
      border-bottom: 1px solid var(--rule);
    }

    .index-num {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 13px;
      color: var(--ochre);
      padding-top: 4px;
    }

    .index-item h3 {
      font-size: 25px;
      color: var(--pine);
      margin-bottom: 6px;
    }

    .index-item p {
      font-size: 14.5px;
      color: var(--muted);
    }

    .doc-row {
      padding: 28px 0;
      border-bottom: 1px solid var(--rule);
      display: grid;
      grid-template-columns: 1.4fr 0.8fr;
      gap: 24px;
      align-items: center;
    }

    .doc-poli {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11.5px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--ochre);
      margin-bottom: 6px;
    }

    .doc-row h3 {
      font-size: 28px;
      color: var(--pine);
      margin-bottom: 4px;
    }

    .doc-spec {
      font-size: 13.5px;
      font-weight: 500;
      color: var(--ink);
      margin-bottom: 8px;
    }

    .workspace { padding: 56px 0 80px; }

    .sheet {
      background: var(--paper);
      border: 1px solid var(--rule-strong);
      padding: 36px;
    }

    .form-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 20px;
    }

    .form-group {
      display: flex;
      flex-direction: column;
      gap: 7px;
      margin-bottom: 18px;
    }

    label {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11.5px;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--pine);
    }

    input, select, textarea {
      width: 100%;
      padding: 11px 13px;
      border-radius: 3px;
      border: 1px solid var(--rule);
      background: var(--linen);
      font-family: inherit;
      font-size: 14.5px;
      color: var(--ink);
      outline: none;
      transition: border-color 0.15s, background 0.15s;
    }

    input:focus, select:focus, textarea:focus {
      border-color: var(--pine);
      background: #fff;
    }

    .slot-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(88px, 1fr));
      gap: 8px;
      margin-top: 6px;
    }

    .slot-btn {
      padding: 9px 6px;
      border-radius: 3px;
      border: 1px solid var(--rule);
      background: var(--linen);
      font-family: 'IBM Plex Mono', monospace;
      font-size: 13px;
      cursor: pointer;
      text-align: center;
      transition: all 0.15s;
    }

    .slot-btn:hover:not(:disabled) {
      border-color: var(--pine);
      background: var(--moss-tint);
    }

    .slot-btn.selected {
      background: var(--pine);
      color: #fff;
      border-color: var(--pine);
    }

    .slot-btn:disabled {
      opacity: 0.35;
      cursor: not-allowed;
      text-decoration: line-through;
    }

    .queue-strip {
      background: var(--pine);
      color: var(--paper);
      padding: 28px 32px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 20px;
      margin-bottom: 28px;
      border: 1px solid var(--pine);
    }

    .queue-box {
      border: 1px solid rgba(255,255,255,0.28);
      padding: 12px 20px;
      text-align: center;
      min-width: 120px;
    }

    .queue-box .num {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 28px;
      font-weight: 600;
      line-height: 1.1;
      margin-top: 4px;
    }

    .tag {
      display: inline-block;
      padding: 3px 9px;
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11px;
      font-weight: 600;
      letter-spacing: 0.04em;
      border: 1px solid currentColor;
    }
    .tag-MENUNGGU { color: #8A530D; background: #FDF7EC; }
    .tag-DIPERIKSA { color: var(--pine); background: var(--moss-tint); }
    .tag-SELESAI { color: #1C5D41; background: #EAF4EF; }
    .tag-DIBATALKAN { color: #9E2A22; background: #FBECEB; }

    .table-wrap { overflow-x: auto; }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }
    th, td {
      text-align: left;
      padding: 14px 12px;
      border-bottom: 1px solid var(--rule);
      vertical-align: top;
    }
    th {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.07em;
      color: var(--muted);
      border-bottom: 1px solid var(--rule-strong);
      background: var(--linen);
    }

    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(25, 28, 27, 0.58);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 20px;
      z-index: 100;
    }
    .modal-backdrop.open { display: flex; }

    .modal-box {
      background: var(--paper);
      max-width: 470px;
      width: 100%;
      padding: 32px;
      border: 1px solid var(--rule-strong);
      max-height: 92vh;
      overflow-y: auto;
    }

    .slip-paper {
      background: #FFFDF8;
      border: 1px solid var(--rule-strong);
      padding: 26px;
    }

    .slip-row {
      display: flex;
      justify-content: space-between;
      padding: 9px 0;
      border-bottom: 1px solid var(--rule);
      font-size: 13.5px;
      gap: 14px;
    }

    .slip-row span:first-child { color: var(--muted); }
    .slip-row span:last-child { font-weight: 500; text-align: right; }

    .tabs {
      display: flex;
      gap: 8px;
      margin-bottom: 24px;
      border-bottom: 1px solid var(--rule);
      padding-bottom: 14px;
    }

    .metric-strip {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      border: 1px solid var(--rule-strong);
      margin-bottom: 28px;
    }

    .metric-cell {
      padding: 20px;
      border-right: 1px solid var(--rule);
    }
    .metric-cell:last-child { border-right: none; }

    .hidden { display: none !important; }

    .alert {
      padding: 12px 14px;
      font-size: 13px;
      margin-bottom: 16px;
      background: var(--moss-tint);
      border-left: 3px solid var(--pine);
      color: var(--pine);
    }

    footer {
      border-top: 1px solid var(--rule-strong);
      padding: 32px 0;
      margin-top: 64px;
      font-size: 13px;
      color: var(--muted);
    }

    @media (max-width: 920px) {
      .hero-split, .split-layout, .doc-row, .form-grid, .metric-strip { grid-template-columns: 1fr; }
      .hero-left { border-right: none; border-bottom: 1px solid var(--rule); padding: 48px 0; }
      .hero-right { padding: 40px 0; }
      .sticky-intro { position: static; }
      .nav-links { display: none; }
      .metric-cell { border-right: none; border-bottom: 1px solid var(--rule); }
    }

    @media print {
      body * { visibility: hidden; }
      #receiptModal, #receiptModal * { visibility: visible; }
      #receiptModal {
        position: fixed;
        inset: 0;
        background: #fff;
        padding: 0;
      }
      .no-print { display: none !important; }
    }
  </style>
</head>
<body>

<header>
  <div class="masthead">
    <div class="brand" onclick="handleBrandClick()">
      <div class="brand-title">Klinik Hijau</div>
      <div class="brand-tag" id="brandSub">Samarinda • Est. 2018</div>
    </div>

    <nav class="nav-links">
      <a onclick="showView('home')" id="nav-home" class="active">Profil & Dokter</a>
      <a onclick="goToBooking()" id="nav-booking">Buat Reservasi</a>
      <a onclick="goToPatientDash()" id="nav-patient">Antrean Saya</a>
      <a onclick="showView('admin')" id="nav-admin" class="hidden">Panel Admin</a>
    </nav>

    <div class="nav-actions" id="authArea">
      <button class="btn btn-outline btn-sm" onclick="openAuthModal('login')">Masuk</button>
      <button class="btn btn-primary btn-sm" onclick="openAuthModal('register')">Daftar Pasien</button>
    </div>
  </div>
</header>

<main id="view-home">
  <div class="container">
    <section class="hero-split">
      <div class="hero-left">
        <span class="kicker">Klinik Pratama & Spesialis</span>
        <h1>Praktik medis yang <em>tenang</em>, tertib, dan menghargai waktu Anda.</h1>
        <p class="hero-lead">
          Klinik Hijau merancang alur kunjungan berbasis janji temu terukur. Pasien mendaftar dari rumah, memantau nomor giliran ruang periksa secara langsung, dan berkonsultasi tanpa tergesa.
        </p>
        <div style="display:flex; gap:12px; flex-wrap:wrap;">
          <button class="btn btn-primary" onclick="goToBooking()">Buat Janji Periksa</button>
          <a href="#direktori-dokter" class="btn btn-outline">Jadwal Praktik Dokter</a>
        </div>

        <div class="hero-facts">
          <div>
            <div class="fact-label">Poli Layanan</div>
            <div class="fact-val">Umum, Gigi, Anak, OBGYN</div>
          </div>
          <div>
            <div class="fact-label">Jam Operasional</div>
            <div class="fact-val">Senin–Sabtu, 08.00–16.00</div>
          </div>
          <div>
            <div class="fact-label">Sistem Antrean</div>
            <div class="fact-val">Terpantau Real-Time</div>
          </div>
        </div>
      </div>

      <div class="hero-right">
        <div>
          <div class="board-header">
            <h2 class="serif" style="font-size:26px; color:var(--pine);">Status Ruang Periksa</h2>
            <span class="mono" style="font-size:11px; color:var(--ochre);">● LANGSUNG</span>
          </div>
          <p style="font-size:13.5px; color:var(--muted); margin-bottom:14px;">
            Nomor giliran pasien yang sedang ditangani maupun menunggu di tiap poli.
          </p>
          <div id="publicQueueList">
            <div style="font-size:13px; color:var(--muted);">Memuat papan antrean...</div>
          </div>
        </div>

        <div style="margin-top:28px; padding-top:16px; border-top:1px solid var(--rule); font-size:12.5px; color:var(--muted);">
          Jl. Meranti Sehat No. 18, Samarinda • Reservasi wajib menggunakan akun pasien terdaftar.
        </div>
      </div>
    </section>

    <section class="split-section">
      <div class="split-layout">
        <div class="sticky-intro">
          <span class="kicker">01 — Tentang & Fasilitas</span>
          <h2>Standar klinis dalam suasana yang memulihkan.</h2>
          <p style="font-size:14.5px; color:var(--muted);">
            Kami percaya proses penyembuhan dimulai sejak pasien melangkah masuk. Tata ruang Klinik Hijau meminimalkan kebisingan ruang tunggu konvensional.
          </p>
        </div>

        <div class="index-list">
          <div class="index-item">
            <div class="index-num">F—01</div>
            <div>
              <h3>Ruang Konsultasi Privat & Filtrasi HEPA</h3>
              <p>Setiap ruang periksa dirancang kedap suara dengan sirkulasi udara tersaring untuk menjaga kenyamanan dan kerahasiaan konsultasi medis.</p>
            </div>
          </div>
          <div class="index-item">
            <div class="index-num">F—02</div>
            <div>
              <h3>Instalasi Farmasi Terintegrasi</h3>
              <p>Resep diteruskan secara digital dari meja dokter ke apoteker sehingga obat siap diambil begitu sesi pemeriksaan selesai.</p>
            </div>
          </div>
          <div class="index-item">
            <div class="index-num">F—03</div>
            <div>
              <h3>Laboratorium Diagnostik Dasar</h3>
              <p>Pemeriksaan hematologi rutin, profil lipid, gula darah, dan urinalisis dengan laporan hasil digital langsung ke akun pasien.</p>
            </div>
          </div>
          <div class="index-item">
            <div class="index-num">F—04</div>
            <div>
              <h3>Ruang Laktasi & Area Ramah Anak</h3>
              <p>Fasilitas terpisah yang bersih dan tenang untuk ibu menyusui serta pasien anak sebelum memasuki Poli Anak.</p>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="split-section" id="direktori-dokter" style="border-bottom:none;">
      <div class="split-layout">
        <div class="sticky-intro">
          <span class="kicker">02 — Tim Medis</span>
          <h2>Dokter & Jadwal Praktik</h2>
          <p style="font-size:14.5px; color:var(--muted); margin-bottom:22px;">
            Pilih poli sesuai keluhan Anda. Setiap slot konsultasi dialokasikan selama 30 menit agar pemeriksaan berlangsung menyeluruh.
          </p>
          <button class="btn btn-primary" onclick="goToBooking()">Mulai Reservasi →</button>
        </div>

        <div class="index-list" id="doctorCatalog"></div>
      </div>
    </section>
  </div>
</main>

<main id="view-booking" class="hidden">
  <section class="workspace">
    <div class="container" style="max-width:800px;">
      <span class="kicker">Pendaftaran Kunjungan</span>
      <h2 style="font-size:40px; color:var(--pine); margin-bottom:8px;">Formulir Reservasi Klinik</h2>
      <p style="color:var(--muted); margin-bottom:28px;">
        Isi data pasien, pilih poli serta dokter tujuan, lalu tentukan jam kedatangan untuk menerbitkan struk antrean.
      </p>

      <div class="sheet">
        <form id="bookingForm" onsubmit="submitBooking(event)">
          <div class="form-grid">
            <div class="form-group">
              <label>Nama Lengkap Pasien *</label>
              <input type="text" id="bookName" required placeholder="Nama sesuai identitas" />
            </div>
            <div class="form-group">
              <label>Nomor HP / WhatsApp *</label>
              <input type="tel" id="bookPhone" required placeholder="0812xxxxxxxx" />
            </div>
          </div>

          <div class="form-grid">
            <div class="form-group">
              <label>Poli Tujuan *</label>
              <select id="bookPoli" required onchange="onPoliChange()">
                <option value="">-- Pilih Poli --</option>
                <option value="Poli Umum">Poli Umum</option>
                <option value="Poli Gigi">Poli Gigi</option>
                <option value="Poli Anak">Poli Anak</option>
                <option value="Poli Kandungan">Poli Kandungan</option>
              </select>
            </div>
            <div class="form-group">
              <label>Dokter Pemeriksa *</label>
              <select id="bookDoctor" required onchange="loadAvailableSlots()">
                <option value="">-- Pilih Poli Terlebih Dahulu --</option>
              </select>
            </div>
          </div>

          <div class="form-group">
            <label>Tanggal Kunjungan *</label>
            <input type="date" id="bookDate" required onchange="loadAvailableSlots()" />
          </div>

          <div class="form-group">
            <label>Jam Konsultasi Tersedia *</label>
            <div id="slotContainer" class="slot-grid">
              <span style="font-size:13px; color:var(--muted); grid-column:1/-1;">
                Pilih dokter dan tanggal kunjungan untuk memuat jam tersedia.
              </span>
            </div>
            <input type="hidden" id="bookSlot" required />
          </div>

          <div class="form-group">
            <label>Keluhan Utama *</label>
            <textarea id="bookComplaint" rows="3" required placeholder="Jelaskan keluhan atau gejala yang dirasakan..."></textarea>
          </div>

          <div style="display:flex; justify-content:flex-end; gap:12px; margin-top:24px; padding-top:20px; border-top:1px solid var(--rule);">
            <button type="button" class="btn btn-ghost" onclick="showView('home')">Batal</button>
            <button type="submit" class="btn btn-primary">Terbitkan Struk Reservasi</button>
          </div>
        </form>
      </div>
    </div>
  </section>
</main>

<main id="view-patient" class="hidden">
  <section class="workspace">
    <div class="container">
      <div style="display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:16px; margin-bottom:28px;">
        <div>
          <span class="kicker">Ruang Pasien</span>
          <h2 style="font-size:40px; color:var(--pine);">Pemantauan Antrean & Riwayat</h2>
        </div>
        <button class="btn btn-primary" onclick="showView('booking')">+ Tambah Reservasi</button>
      </div>

      <div id="patientQueueBanner"></div>
      <div id="patientReservationsList" style="display:flex; flex-direction:column; gap:16px;"></div>
    </div>
  </section>
</main>

<main id="view-admin" class="hidden">
  <section class="workspace">
    <div class="container">
      <div style="margin-bottom:24px;">
        <span class="kicker">Sistem Administrasi Klinik Hijau</span>
        <h2 style="font-size:40px; color:var(--pine);">Manajemen Antrean & Laporan</h2>
      </div>

      <div class="tabs">
        <button class="btn btn-primary btn-sm" id="tab-queue-btn" onclick="switchAdminTab('queue')">Daftar Antrean Pasien</button>
        <button class="btn btn-ghost btn-sm" id="tab-report-btn" onclick="switchAdminTab('report')">Laporan Rekap Bulanan</button>
      </div>

      <div id="admin-tab-queue">
        <div class="sheet">
          <div style="display:flex; gap:14px; flex-wrap:wrap; align-items:flex-end; margin-bottom:22px;">
            <div style="min-width:180px;">
              <label>Tanggal</label>
              <input type="date" id="adminDateFilter" onchange="loadAdminReservations()" />
            </div>
            <div style="min-width:180px;">
              <label>Poli</label>
              <select id="adminPoliFilter" onchange="loadAdminReservations()">
                <option value="">Semua Poli</option>
                <option value="Poli Umum">Poli Umum</option>
                <option value="Poli Gigi">Poli Gigi</option>
                <option value="Poli Anak">Poli Anak</option>
                <option value="Poli Kandungan">Poli Kandungan</option>
              </select>
            </div>
            <button class="btn btn-outline btn-sm" onclick="resetAdminFilter()">Tampilkan Semua</button>
          </div>

          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Antrean</th>
                  <th>Jadwal</th>
                  <th>Pasien</th>
                  <th>Poli & Dokter</th>
                  <th>Keluhan</th>
                  <th>Status</th>
                  <th>Tindakan</th>
                </tr>
              </thead>
              <tbody id="adminTableBody"></tbody>
            </table>
          </div>
        </div>
      </div>

      <div id="admin-tab-report" class="hidden">
        <div class="sheet">
          <div style="display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:16px; margin-bottom:24px;">
            <div>
              <label>Periode Bulan</label>
              <input type="month" id="reportMonth" onchange="loadMonthlyReport()" />
            </div>
            <button class="btn btn-outline btn-sm" onclick="window.print()">Cetak Laporan</button>
          </div>

          <div class="metric-strip" id="reportSummaryCards"></div>

          <h3 class="serif" style="font-size:26px; color:var(--pine); margin-bottom:12px;">Rekapitulasi per Poli</h3>
          <div class="table-wrap" style="margin-bottom:32px;">
            <table>
              <thead>
                <tr>
                  <th>Poli Layanan</th>
                  <th>Total Kunjungan</th>
                  <th>Selesai Diperiksa</th>
                </tr>
              </thead>
              <tbody id="reportPoliBody"></tbody>
            </table>
          </div>

          <h3 class="serif" style="font-size:26px; color:var(--pine); margin-bottom:12px;">Rincian Kunjungan Pasien</h3>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Tanggal & Jam</th>
                  <th>No. Antrean</th>
                  <th>Nama Pasien</th>
                  <th>Poli</th>
                  <th>Dokter</th>
                  <th>Status</th>
                </tr>
              </thead>
              <tbody id="reportDetailBody"></tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </section>
</main>

<div class="modal-backdrop" id="authModal">
  <div class="modal-box">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:18px; border-bottom:1px solid var(--rule); padding-bottom:12px;">
      <h3 class="serif" style="font-size:28px; color:var(--pine);" id="authModalTitle">Masuk Akun</h3>
      <button class="btn btn-ghost btn-sm" onclick="closeModal('authModal')">✕</button>
    </div>

    <div id="authNotice" class="alert hidden"></div>

    <form id="authForm" onsubmit="submitAuth(event)">
      <div class="form-group hidden" id="regNameGroup">
        <label>Nama Lengkap</label>
        <input type="text" id="authName" placeholder="Nama lengkap pasien" />
      </div>
      <div class="form-group hidden" id="regPhoneGroup">
        <label>Nomor HP / WhatsApp</label>
        <input type="tel" id="authPhone" placeholder="0812xxxxxxxx" />
      </div>
      <div class="form-group">
        <label>Alamat Email</label>
        <input type="email" id="authEmail" required placeholder="nama@email.com" />
      </div>
      <div class="form-group">
        <label>Kata Sandi</label>
        <input type="password" id="authPassword" required placeholder="Minimal 6 karakter" />
      </div>
      <button type="submit" class="btn btn-primary" style="width:100%; margin-top:6px;" id="authSubmitBtn">Masuk</button>
    </form>

    <p style="text-align:center; font-size:13px; color:var(--muted); margin-top:16px;">
      <span id="authSwitchText">Belum terdaftar sebagai pasien?</span>
      <a href="#" onclick="toggleAuthMode(event)" style="color:var(--pine); font-weight:700;" id="authSwitchLink">Buat Akun</a>
    </p>
  </div>
</div>

<div class="modal-backdrop" id="receiptModal">
  <div class="modal-box">
    <div class="slip-paper" id="receiptContent"></div>
    <div class="no-print" style="display:flex; gap:10px; margin-top:18px;">
      <button class="btn btn-primary" style="flex:1;" onclick="window.print()">Cetak Struk</button>
      <button class="btn btn-outline" style="flex:1;" onclick="closeReceiptAndGoDash()">Pantau Antrean</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="editModal">
  <div class="modal-box">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:18px; border-bottom:1px solid var(--rule); padding-bottom:12px;">
      <h3 class="serif" style="font-size:26px; color:var(--pine);">Ubah Data Reservasi</h3>
      <button class="btn btn-ghost btn-sm" onclick="closeModal('editModal')">✕</button>
    </div>

    <form onsubmit="submitEditReservation(event)">
      <input type="hidden" id="editId" />
      <div class="form-group">
        <label>Nama Pasien</label>
        <input type="text" id="editName" required />
      </div>
      <div class="form-group">
        <label>Nomor HP</label>
        <input type="tel" id="editPhone" required />
      </div>
      <div class="form-grid">
        <div class="form-group">
          <label>Tanggal</label>
          <input type="date" id="editDate" required />
        </div>
        <div class="form-group">
          <label>Jam (HH:MM)</label>
          <input type="text" id="editSlot" required />
        </div>
      </div>
      <div class="form-group">
        <label>Keluhan</label>
        <textarea id="editComplaint" rows="2" required></textarea>
      </div>
      <div class="form-group hidden" id="editAdminStatusGroup">
        <label>Status Pemeriksaan</label>
        <select id="editStatus">
          <option value="MENUNGGU">MENUNGGU</option>
          <option value="DIPERIKSA">DIPERIKSA</option>
          <option value="SELESAI">SELESAI</option>
          <option value="DIBATALKAN">DIBATALKAN</option>
        </select>
      </div>
      <div class="form-group hidden" id="editAdminNoteGroup">
        <label>Catatan Hasil Pemeriksaan</label>
        <textarea id="editAdminNote" rows="2" placeholder="Catatan tindakan / resep dokter..."></textarea>
      </div>
      <div style="display:flex; justify-content:flex-end; gap:10px; margin-top:16px;">
        <button type="button" class="btn btn-ghost" onclick="closeModal('editModal')">Batal</button>
        <button type="submit" class="btn btn-primary">Simpan Perubahan</button>
      </div>
    </form>
  </div>
</div>

<footer>
  <div class="container" style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:12px;">
    <div><strong>Klinik Hijau</strong> — Jl. Meranti Sehat No. 18, Samarinda</div>
    <div class="mono" style="font-size:12px;">Telp: (0541) 778-900 • Buka Senin–Sabtu 08.00–16.00</div>
  </div>
</footer>

<script>
  let state = {
    token: localStorage.getItem('kh_token') || null,
    user: JSON.parse(localStorage.getItem('kh_user') || 'null'),
    doctors: [],
    authMode: 'login',
    pendingBookingRedirect: false,
    cachedReservations: []
  };

  function todayStr() {
    const d = new Date();
    const yyyy = d.getFullYear();
    const mm = String(d.getMonth() + 1).padStart(2, '0');
    const dd = String(d.getDate()).padStart(2, '0');
    return `${yyyy}-${mm}-${dd}`;
  }

  async function api(path, options = {}) {
    const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
    if (state.token) headers['Authorization'] = `Bearer ${state.token}`;
    const res = await fetch(path, { ...options, headers });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || 'Terjadi kesalahan sistem.');
    return data;
  }

  function handleBrandClick() {
    if (state.user?.role === 'ADMIN') showView('admin');
    else showView('home');
  }

  function updateNavbar() {
    const authArea = document.getElementById('authArea');
    const navHome = document.getElementById('nav-home');
    const navBooking = document.getElementById('nav-booking');
    const navPatient = document.getElementById('nav-patient');
    const navAdmin = document.getElementById('nav-admin');
    const brandSub = document.getElementById('brandSub');

    if (state.user && state.user.role === 'ADMIN') {
      navHome.classList.add('hidden');
      navBooking.classList.add('hidden');
      navPatient.classList.add('hidden');
      navAdmin.classList.remove('hidden');
      brandSub.textContent = 'Panel Administrator';

      authArea.innerHTML = `
        <span class="mono" style="font-size:12px; color:var(--pine);">ADMIN: ${state.user.name}</span>
        <button class="btn btn-ghost btn-sm" onclick="logout()">Keluar</button>
      `;
    } else if (state.user) {
      navHome.classList.remove('hidden');
      navBooking.classList.remove('hidden');
      navPatient.classList.remove('hidden');
      navAdmin.classList.add('hidden');
      brandSub.textContent = 'Samarinda • Est. 2018';

      authArea.innerHTML = `
        <span style="font-size:13px; color:var(--pine); font-weight:500;">${state.user.name}</span>
        <button class="btn btn-ghost btn-sm" onclick="logout()">Keluar</button>
      `;
    } else {
      navHome.classList.remove('hidden');
      navBooking.classList.remove('hidden');
      navPatient.classList.remove('hidden');
      navAdmin.classList.add('hidden');
      brandSub.textContent = 'Samarinda • Est. 2018';

      authArea.innerHTML = `
        <button class="btn btn-outline btn-sm" onclick="openAuthModal('login')">Masuk</button>
        <button class="btn btn-primary btn-sm" onclick="openAuthModal('register')">Daftar Pasien</button>
      `;
    }
  }

  function showView(view) {
    ['home', 'booking', 'patient', 'admin'].forEach(v => {
      document.getElementById(`view-${v}`).classList.add('hidden');
      const navEl = document.getElementById(`nav-${v}`);
      if (navEl) navEl.classList.remove('active');
    });
    document.getElementById(`view-${view}`).classList.remove('hidden');
    const activeNav = document.getElementById(`nav-${view}`);
    if (activeNav) activeNav.classList.add('active');
    window.scrollTo({ top: 0, behavior: 'smooth' });

    if (view === 'home') {
      loadPublicQueue();
    } else if (view === 'booking') {
      document.getElementById('bookName').value = state.user?.name || '';
      document.getElementById('bookPhone').value = state.user?.phone || '';
      if (!document.getElementById('bookDate').value) {
        document.getElementById('bookDate').value = todayStr();
      }
    } else if (view === 'patient') {
      loadPatientDashboard();
    } else if (view === 'admin') {
      document.getElementById('adminDateFilter').value = '';
      document.getElementById('reportMonth').value = todayStr().slice(0, 7);
      loadAdminReservations();
    }
  }

  function goToBooking() {
    if (!state.user) {
      state.pendingBookingRedirect = true;
      openAuthModal('login', 'Anda perlu masuk atau mendaftar akun pasien sebelum membuat reservasi.');
      return;
    }
    showView('booking');
  }

  function goToPatientDash() {
    if (!state.user) {
      openAuthModal('login', 'Masuk ke akun pasien untuk melihat nomor antrean dan riwayat Anda.');
      return;
    }
    showView('patient');
  }

  function openAuthModal(mode, notice = '') {
    state.authMode = mode;
    const noticeEl = document.getElementById('authNotice');
    if (notice) {
      noticeEl.textContent = notice;
      noticeEl.classList.remove('hidden');
    } else {
      noticeEl.classList.add('hidden');
    }
    renderAuthFormMode();
    document.getElementById('authModal').classList.add('open');
  }

  function closeModal(id) {
    document.getElementById(id).classList.remove('open');
  }

  function toggleAuthMode(e) {
    e.preventDefault();
    state.authMode = state.authMode === 'login' ? 'register' : 'login';
    renderAuthFormMode();
  }

  function renderAuthFormMode() {
    const isReg = state.authMode === 'register';
    document.getElementById('authModalTitle').textContent = isReg ? 'Pendaftaran Akun Pasien' : 'Masuk ke Klinik Hijau';
    document.getElementById('regNameGroup').classList.toggle('hidden', !isReg);
    document.getElementById('regPhoneGroup').classList.toggle('hidden', !isReg);
    document.getElementById('authSubmitBtn').textContent = isReg ? 'Daftar Sekarang' : 'Masuk';
    document.getElementById('authSwitchText').textContent = isReg ? 'Sudah memiliki akun?' : 'Belum memiliki akun?';
    document.getElementById('authSwitchLink').textContent = isReg ? 'Masuk di sini' : 'Daftar pasien baru';
  }

  async function submitAuth(e) {
    e.preventDefault();
    try {
      const email = document.getElementById('authEmail').value;
      const password = document.getElementById('authPassword').value;
      let res;
      if (state.authMode === 'register') {
        const name = document.getElementById('authName').value;
        const phone = document.getElementById('authPhone').value;
        res = await api('/api/auth/register', {
          method: 'POST',
          body: JSON.stringify({ name, email, phone, password })
        });
      } else {
        res = await api('/api/auth/login', {
          method: 'POST',
          body: JSON.stringify({ email, password })
        });
      }
      state.token = res.token;
      state.user = res.user;
      localStorage.setItem('kh_token', res.token);
      localStorage.setItem('kh_user', JSON.stringify(res.user));
      updateNavbar();
      closeModal('authModal');

      if (res.user.role === 'ADMIN') {
        showView('admin');
      } else if (state.pendingBookingRedirect) {
        state.pendingBookingRedirect = false;
        showView('booking');
      } else {
        showView('patient');
      }
    } catch (err) {
      alert(err.message);
    }
  }

  function logout() {
    state.token = null;
    state.user = null;
    localStorage.removeItem('kh_token');
    localStorage.removeItem('kh_user');
    updateNavbar();
    showView('home');
  }

  async function loadDoctors() {
    state.doctors = await api('/api/doctors');
    const container = document.getElementById('doctorCatalog');
    container.innerHTML = state.doctors.map(doc => `
      <div class="doc-row">
        <div>
          <div class="doc-poli">${doc.poli}</div>
          <h3>${doc.name}</h3>
          <div class="doc-spec">${doc.specialty}</div>
          <p style="font-size:14px; color:var(--muted);">${doc.bio}</p>
        </div>
        <div style="text-align:right;">
          <div class="mono" style="font-size:12px; color:var(--muted); margin-bottom:10px;">
            Senin – Sabtu<br>${doc.start_time} – ${doc.end_time} WITA
          </div>
          <button class="btn btn-outline btn-sm" onclick="quickBook('${doc.poli}', ${doc.id})">Pilih Jadwal</button>
        </div>
      </div>
    `).join('');
  }

  function quickBook(poli, doctorId) {
    goToBooking();
    if (state.user) {
      document.getElementById('bookPoli').value = poli;
      onPoliChange();
      document.getElementById('bookDoctor').value = doctorId;
      loadAvailableSlots();
    }
  }

  async function loadPublicQueue() {
    try {
      const list = await api('/api/queue/live');
      const el = document.getElementById('publicQueueList');
      const polis = ['Poli Umum', 'Poli Gigi', 'Poli Anak', 'Poli Kandungan'];

      el.innerHTML = polis.map(p => {
        const poliItems = list.filter(x => x.poli === p);
        const serving = poliItems.find(x => x.status === 'DIPERIKSA');
        const waitingList = poliItems.filter(x => x.status === 'MENUNGGU');

        let badgesHtml = '';
        if (poliItems.length === 0) {
          badgesHtml = `<div class="mono" style="font-size:12px; color:var(--muted); margin-top:4px;">Belum ada reservasi</div>`;
        } else {
          badgesHtml = poliItems.slice(0, 4).map(item => `
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-top:8px; padding-top:8px; border-top:1px dashed var(--rule);">
              <span class="mono" style="font-size:12.5px; font-weight:600; color:var(--pine);">
                ${item.queue_number} • ${item.reservation_date} (${item.slot_time})
              </span>
              <span class="tag tag-${item.status}">${item.status}</span>
            </div>
          `).join('');
        }

        return `
          <div class="board-row">
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <div style="font-weight:700; font-size:15px; color:var(--pine);">${p}</div>
              <div class="mono" style="font-size:11.5px; color:${poliItems.length > 0 ? 'var(--ochre)' : 'var(--muted)'};">
                ${serving ? '1 Sedang Diperiksa • ' : ''}${waitingList.length} Menunggu
              </div>
            </div>
            ${badgesHtml}
          </div>
        `;
      }).join('');
    } catch (e) {
      console.error(e);
    }
  }

  function onPoliChange() {
    const poli = document.getElementById('bookPoli').value;
    const docSel = document.getElementById('bookDoctor');
    const filtered = state.doctors.filter(d => d.poli === poli);
    docSel.innerHTML = filtered.length
      ? filtered.map(d => `<option value="${d.id}">${d.name} (${d.start_time} - ${d.end_time})</option>`).join('')
      : `<option value="">-- Pilih Poli Terlebih Dahulu --</option>`;
    loadAvailableSlots();
  }

  async function loadAvailableSlots() {
    const doctorId = document.getElementById('bookDoctor').value;
    const dateVal = document.getElementById('bookDate').value;
    const container = document.getElementById('slotContainer');
    document.getElementById('bookSlot').value = '';

    if (!doctorId || !dateVal) return;
    container.innerHTML = `<span style="font-size:13px; color:var(--muted);">Memeriksa ketersediaan jam...</span>`;

    try {
      const data = await api(`/api/slots?doctor_id=${doctorId}&date=${dateVal}`);
      if (!data.slots || data.slots.length === 0) {
        container.innerHTML = `<span style="font-size:13px; color:#9E2A22; grid-column:1/-1;">${data.note || 'Tidak ada slot tersedia.'}</span>`;
        return;
      }
      container.innerHTML = data.slots.map(s => `
        <button type="button" class="slot-btn" ${s.available ? '' : 'disabled'} onclick="selectSlot(this, '${s.time}')">
          ${s.time}
        </button>
      `).join('');
    } catch (err) {
      container.innerHTML = `<span style="font-size:13px; color:#9E2A22;">${err.message}</span>`;
    }
  }

  function selectSlot(btn, timeStr) {
    document.querySelectorAll('.slot-btn').forEach(b => b.classList.remove('selected'));
    btn.classList.add('selected');
    document.getElementById('bookSlot').value = timeStr;
  }

  async function submitBooking(e) {
    e.preventDefault();
    const slotTime = document.getElementById('bookSlot').value;
    if (!slotTime) {
      alert('Pilih salah satu jam konsultasi yang tersedia.');
      return;
    }

    try {
      const created = await api('/api/reservations', {
        method: 'POST',
        body: JSON.stringify({
          patient_name: document.getElementById('bookName').value,
          patient_phone: document.getElementById('bookPhone').value,
          poli: document.getElementById('bookPoli').value,
          doctor_id: Number(document.getElementById('bookDoctor').value),
          reservation_date: document.getElementById('bookDate').value,
          slot_time: slotTime,
          complaint: document.getElementById('bookComplaint').value
        })
      });
      document.getElementById('bookingForm').reset();
      showReceiptModal(created);
    } catch (err) {
      alert(err.message);
    }
  }

  function showReceiptModal(r) {
    document.getElementById('receiptContent').innerHTML = `
      <div style="border-bottom:1px solid var(--rule-strong); padding-bottom:14px; margin-bottom:16px; display:flex; justify-content:space-between; align-items:flex-end;">
        <div>
          <div class="mono" style="font-size:10px; text-transform:uppercase; color:var(--muted);">Bukti Pendaftaran</div>
          <h3 class="serif" style="font-size:28px; color:var(--pine); line-height:1;">Klinik Hijau</h3>
        </div>
        <div class="mono" style="font-size:11px; color:var(--muted); text-align:right;">
          ${r.booking_code}
        </div>
      </div>

      <div style="background:var(--moss-tint); border:1px solid var(--pine); padding:16px; margin-bottom:18px; display:flex; justify-content:space-between; align-items:center;">
        <div>
          <div class="mono" style="font-size:11px; text-transform:uppercase; color:var(--pine);">Nomor Antrean</div>
          <div style="font-size:12.5px; color:var(--muted);">${r.poli}</div>
        </div>
        <div class="mono" style="font-size:36px; font-weight:600; color:var(--pine);">${r.queue_number}</div>
      </div>

      <div class="slip-row"><span>Nama Pasien</span><span>${r.patient_name}</span></div>
      <div class="slip-row"><span>Nomor HP</span><span>${r.patient_phone}</span></div>
      <div class="slip-row"><span>Dokter</span><span>${r.doctor_name}</span></div>
      <div class="slip-row"><span>Jadwal Periksa</span><span>${r.reservation_date}, ${r.slot_time} WITA</span></div>
      <div class="slip-row"><span>Keluhan</span><span>${r.complaint}</span></div>
      <div class="slip-row" style="border:none;"><span>Status</span><span class="mono">${r.status}</span></div>

      <div style="margin-top:16px; padding-top:12px; border-top:1px solid var(--rule); font-size:12px; color:var(--muted);">
        Mohon hadir 15 menit sebelum jadwal konsultasi. Pantau urutan pemeriksaan melalui menu Antrean Saya.
      </div>
    `;
    document.getElementById('receiptModal').classList.add('open');
  }

  function closeReceiptAndGoDash() {
    closeModal('receiptModal');
    showView('patient');
  }

  async function loadPatientDashboard() {
    const list = await api('/api/reservations');
    state.cachedReservations = list;

    const active = list.find(r => r.status === 'MENUNGGU' || r.status === 'DIPERIKSA');
    const banner = document.getElementById('patientQueueBanner');

    if (active) {
      const servingInfo = active.currently_serving
        ? `Pasien sebelumnya (${active.currently_serving.queue_number} — ${active.currently_serving.patient_name}) sedang diperiksa di ruang dokter`
        : 'Belum ada pasien di dalam ruang periksa saat ini';

      banner.innerHTML = `
        <div class="queue-strip">
          <div>
            <div class="mono" style="font-size:11px; text-transform:uppercase; opacity:0.8;">Pemantauan Ruang Periksa • ${active.poli}</div>
            <h3 class="serif" style="font-size:30px; margin:4px 0;">
              ${active.status === 'DIPERIKSA' ? 'Giliran Anda — Silakan menuju ruang dokter.' : 'Status Anda: Sedang Menunggu Giliran'}
            </h3>
            <p style="font-size:13.5px; opacity:0.9;">
              ${servingInfo} • Antrean di depan Anda: <strong>${active.patients_ahead} pasien</strong>
            </p>
          </div>
          <div style="display:flex; gap:12px;">
            <div class="queue-box">
              <div class="mono" style="font-size:10px; opacity:0.8;">NOMOR ANDA</div>
              <div class="num">${active.queue_number}</div>
            </div>
            <div class="queue-box">
              <div class="mono" style="font-size:10px; opacity:0.8;">DIPERIKSA</div>
              <div class="num">${active.currently_serving ? active.currently_serving.queue_number : '—'}</div>
            </div>
          </div>
        </div>
      `;
    } else {
      banner.innerHTML = '';
    }

    const container = document.getElementById('patientReservationsList');
    if (list.length === 0) {
      container.innerHTML = `<div class="sheet"><p style="color:var(--muted);">Belum ada data reservasi. Klik <strong>+ Tambah Reservasi</strong> untuk mendaftar.</p></div>`;
      return;
    }

    container.innerHTML = list.map(r => `
      <div class="sheet" style="padding:24px 28px;">
        <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:14px;">
          <div>
            <span class="tag tag-${r.status}">${r.status}</span>
            <span class="mono" style="font-size:12px; color:var(--muted); margin-left:10px;">${r.booking_code} • ANTREAN ${r.queue_number}</span>
            <h3 class="serif" style="font-size:28px; color:var(--pine); margin-top:8px;">${r.poli} — ${r.doctor_name}</h3>
            <p style="font-size:14px; color:var(--muted);">
              Pasien: <strong>${r.patient_name}</strong> (${r.patient_phone}) • Jadwal: <strong>${r.reservation_date}, Pukul ${r.slot_time}</strong>
            </p>
            <p style="font-size:14px; margin-top:6px;">Keluhan: "${r.complaint}"</p>
            ${r.admin_note ? `<div class="alert" style="margin-top:10px; margin-bottom:0;">Catatan Klinik: ${r.admin_note}</div>` : ''}
          </div>

          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button class="btn btn-outline btn-sm" onclick='showReceiptModal(${JSON.stringify(r)})'>Struk & Cetak</button>
            ${(r.status === 'MENUNGGU' || r.status === 'DIPERIKSA') ? `
              <button class="btn btn-ghost btn-sm" onclick="openEditModal(${r.id}, false)">Edit</button>
            ` : ''}
            <button class="btn btn-danger btn-sm" onclick="removeReservation(${r.id})">Hapus</button>
          </div>
        </div>
      </div>
    `).join('');
  }

  function openEditModal(resId, isAdmin) {
    const r = state.cachedReservations.find(x => x.id === resId);
    if (!r) return;
    document.getElementById('editId').value = r.id;
    document.getElementById('editName').value = r.patient_name;
    document.getElementById('editPhone').value = r.patient_phone;
    document.getElementById('editDate').value = r.reservation_date;
    document.getElementById('editSlot').value = r.slot_time;
    document.getElementById('editComplaint').value = r.complaint;

    document.getElementById('editAdminStatusGroup').classList.toggle('hidden', !isAdmin);
    document.getElementById('editAdminNoteGroup').classList.toggle('hidden', !isAdmin);
    if (isAdmin) {
      document.getElementById('editStatus').value = r.status;
      document.getElementById('editAdminNote').value = r.admin_note || '';
    }
    document.getElementById('editModal').classList.add('open');
  }

  async function submitEditReservation(e) {
    e.preventDefault();
    const id = document.getElementById('editId').value;
    const isAdmin = state.user?.role === 'ADMIN';
    const payload = {
      patient_name: document.getElementById('editName').value,
      patient_phone: document.getElementById('editPhone').value,
      reservation_date: document.getElementById('editDate').value,
      slot_time: document.getElementById('editSlot').value,
      complaint: document.getElementById('editComplaint').value,
    };
    if (isAdmin) {
      payload.status = document.getElementById('editStatus').value;
      payload.admin_note = document.getElementById('editAdminNote').value;
    }

    try {
      await api(`/api/reservations/${id}`, {
        method: 'PUT',
        body: JSON.stringify(payload)
      });
      closeModal('editModal');
      if (isAdmin) loadAdminReservations();
      else loadPatientDashboard();
    } catch (err) {
      alert(err.message);
    }
  }

  async function removeReservation(id) {
    if (!confirm('Hapus data reservasi ini secara permanen?')) return;
    try {
      await api(`/api/reservations/${id}`, { method: 'DELETE' });
      if (state.user?.role === 'ADMIN') loadAdminReservations();
      else loadPatientDashboard();
    } catch (err) {
      alert(err.message);
    }
  }

  function switchAdminTab(tab) {
    document.getElementById('admin-tab-queue').classList.toggle('hidden', tab !== 'queue');
    document.getElementById('admin-tab-report').classList.toggle('hidden', tab !== 'report');
    document.getElementById('tab-queue-btn').className = tab === 'queue' ? 'btn btn-primary btn-sm' : 'btn btn-ghost btn-sm';
    document.getElementById('tab-report-btn').className = tab === 'report' ? 'btn btn-primary btn-sm' : 'btn btn-ghost btn-sm';
    if (tab === 'report') loadMonthlyReport();
  }

  function resetAdminFilter() {
    document.getElementById('adminDateFilter').value = '';
    document.getElementById('adminPoliFilter').value = '';
    loadAdminReservations();
  }

  async function loadAdminReservations() {
    const date = document.getElementById('adminDateFilter').value;
    const poli = document.getElementById('adminPoliFilter').value;
    const params = new URLSearchParams();
    if (date) params.set('date', date);
    if (poli) params.set('poli', poli);

    const rows = await api(`/api/reservations?${params.toString()}`);
    state.cachedReservations = rows;
    const tbody = document.getElementById('adminTableBody');

    if (rows.length === 0) {
      tbody.innerHTML = `<tr><td colspan="7" style="text-align:center; color:var(--muted);">Belum ada data reservasi untuk filter yang dipilih.</td></tr>`;
      return;
    }

    tbody.innerHTML = rows.map(r => `
      <tr>
        <td><strong class="mono">${r.queue_number}</strong><div class="mono" style="font-size:11px; color:var(--muted);">${r.booking_code}</div></td>
        <td>${r.reservation_date}<div class="mono" style="font-size:12px; color:var(--muted);">${r.slot_time}</div></td>
        <td><strong>${r.patient_name}</strong><div style="font-size:12.5px; color:var(--muted);">${r.patient_phone}</div></td>
        <td><div style="font-weight:600; color:var(--pine);">${r.poli}</div><div style="font-size:12.5px;">${r.doctor_name}</div></td>
        <td style="max-width:220px; font-size:13.5px;">${r.complaint}</td>
        <td><span class="tag tag-${r.status}">${r.status}</span></td>
        <td>
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            ${r.status === 'MENUNGGU' ? `<button class="btn btn-primary btn-sm" onclick="quickStatus(${r.id}, 'DIPERIKSA')">Panggil</button>` : ''}
            ${r.status === 'DIPERIKSA' ? `<button class="btn btn-warm btn-sm" onclick="quickStatus(${r.id}, 'SELESAI')">Selesai</button>` : ''}
            <button class="btn btn-ghost btn-sm" onclick="openEditModal(${r.id}, true)">Edit</button>
            <button class="btn btn-danger btn-sm" onclick="removeReservation(${r.id})">Hapus</button>
          </div>
        </td>
      </tr>
    `).join('');
  }

  async function quickStatus(id, newStatus) {
    try {
      await api(`/api/reservations/${id}`, {
        method: 'PUT',
        body: JSON.stringify({ status: newStatus })
      });
      loadAdminReservations();
    } catch (err) {
      alert(err.message);
    }
  }

  async function loadMonthlyReport() {
    const month = document.getElementById('reportMonth').value;
    const data = await api(`/api/admin/reports?month=${month}`);
    const s = data.summary;

    document.getElementById('reportSummaryCards').innerHTML = `
      <div class="metric-cell"><div class="fact-label">Total Kunjungan</div><div class="fact-val" style="font-size:32px;">${s.total}</div></div>
      <div class="metric-cell"><div class="fact-label">Selesai Diperiksa</div><div class="fact-val" style="font-size:32px; color:#1C5D41;">${s.selesai}</div></div>
      <div class="metric-cell"><div class="fact-label">Menunggu / Diperiksa</div><div class="fact-val" style="font-size:32px; color:var(--ochre);">${s.menunggu + s.diperiksa}</div></div>
      <div class="metric-cell"><div class="fact-label">Dibatalkan</div><div class="fact-val" style="font-size:32px; color:#9E2A22;">${s.dibatalkan}</div></div>
    `;

    document.getElementById('reportPoliBody').innerHTML = data.per_poli.length
      ? data.per_poli.map(p => `<tr><td><strong>${p.poli}</strong></td><td>${p.jumlah} pasien</td><td>${p.selesai} selesai</td></tr>`).join('')
      : `<tr><td colspan="3" style="color:var(--muted);">Belum ada data pada bulan ini.</td></tr>`;

    document.getElementById('reportDetailBody').innerHTML = data.details.length
      ? data.details.map(d => `
          <tr>
            <td>${d.reservation_date} (${d.slot_time})</td>
            <td><strong class="mono">${d.queue_number}</strong></td>
            <td>${d.patient_name}</td>
            <td>${d.poli}</td>
            <td>${d.doctor_name}</td>
            <td><span class="tag tag-${d.status}">${d.status}</span></td>
          </tr>
        `).join('')
      : `<tr><td colspan="6" style="color:var(--muted);">Belum ada rincian kunjungan pada bulan ini.</td></tr>`;
  }

  (async function init() {
    updateNavbar();
    await loadDoctors();
    if (state.user?.role === 'ADMIN') {
      showView('admin');
    } else {
      await loadPublicQueue();
    }
  })();
</script>
</body>
</html>
'''

MAIN_PY.write_text(main_code, encoding="utf-8")
INDEX_HTML.write_text(html_code, encoding="utf-8")
print("Klinik Hijau berhasil dipulihkan dan siap dijalankan!")