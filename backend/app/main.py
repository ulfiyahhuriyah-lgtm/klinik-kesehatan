import base64
import csv
import hashlib
import hmac
import io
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
from starlette.responses import FileResponse, JSONResponse, Response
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

POLI_FEE = {
    "Poli Umum": 85000,
    "Poli Gigi": 250000,
    "Poli Anak": 150000,
    "Poli Kandungan": 320000,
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

# --- AUTH & PROFILE ---
async def register(request):
    body = await request.json()
    name = (body.get("name") or "").strip()
    email = (body.get("email") or "").strip().lower()
    phone = (body.get("phone") or "").strip()
    nik = (body.get("nik") or "").strip()
    address = (body.get("address") or "").strip()
    password = body.get("password") or ""

    if not name or not email or not password:
        return JSONResponse({"detail": "Nama, email, dan kata sandi wajib diisi."}, status_code=400)
    if len(password) < 6:
        return JSONResponse({"detail": "Kata sandi minimal 6 karakter."}, status_code=400)

    conn = get_db()
    try:
        with conn:
            cur = conn.execute(
                "INSERT INTO users (name, email, phone, nik, address, password_hash, role) VALUES (?, ?, ?, ?, ?, ?, 'PATIENT')",
                (name, email, phone, nik, address, hash_password(password))
            )
            user_id = cur.lastrowid
        user_data = {"id": user_id, "name": name, "email": email, "phone": phone, "nik": nik, "address": address, "role": "PATIENT"}
        return JSONResponse({"token": create_token(user_data), "user": user_data}, status_code=201)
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
        "nik": user["nik"],
        "address": user["address"],
        "role": user["role"],
    }
    return JSONResponse({"token": create_token(user_data), "user": user_data})

async def google_oauth_demo(request):
    body = await request.json()
    email = (body.get("email") or "").strip().lower()
    name = (body.get("name") or email.split("@")[0].title()).strip()
    if not email:
        return JSONResponse({"detail": "Email Google wajib diisi."}, status_code=400)

    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if not user:
        with conn:
            cur = conn.execute(
                "INSERT INTO users (name, email, phone, nik, address, password_hash, role) VALUES (?, ?, '', '', '', ?, 'PATIENT')",
                (name, email, hash_password("GoogleOAuth#2026"))
            )
            user = conn.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
    conn.close()

    user_data = {
        "id": user["id"],
        "name": user["name"],
        "email": user["email"],
        "phone": user["phone"],
        "nik": user["nik"],
        "address": user["address"],
        "role": user["role"],
    }
    return JSONResponse({"token": create_token(user_data), "user": user_data})

async def update_profile(request):
    user = get_current_user(request)
    if not user:
        return JSONResponse({"detail": "Silakan masuk terlebih dahulu."}, status_code=401)
    body = await request.json()
    name = (body.get("name") or user["name"]).strip()
    phone = (body.get("phone") or "").strip()
    nik = (body.get("nik") or "").strip()
    address = (body.get("address") or "").strip()

    conn = get_db()
    with conn:
        conn.execute(
            "UPDATE users SET name=?, phone=?, nik=?, address=? WHERE id=?",
            (name, phone, nik, address, user["id"])
        )
        updated = conn.execute("SELECT id, name, email, phone, nik, address, role FROM users WHERE id=?", (user["id"],)).fetchone()
    conn.close()
    u_dict = dict(updated)
    return JSONResponse({"token": create_token(u_dict), "user": u_dict})

# --- USER & ROLE MANAGEMENT (ADMIN) ---
async def list_all_users(request):
    user = get_current_user(request)
    if not user or user["role"] != "ADMIN":
        return JSONResponse({"detail": "Akses khusus Admin."}, status_code=403)
    conn = get_db()
    rows = conn.execute("SELECT id, name, email, phone, nik, address, role FROM users ORDER BY id DESC").fetchall()
    conn.close()
    return JSONResponse([dict(r) for r in rows])

async def update_user_role(request):
    user = get_current_user(request)
    if not user or user["role"] != "ADMIN":
        return JSONResponse({"detail": "Akses khusus Admin."}, status_code=403)
    uid = request.path_params["user_id"]
    body = await request.json()
    role = body.get("role")
    if role not in ("PATIENT", "DOCTOR", "ADMIN"):
        return JSONResponse({"detail": "Role tidak valid."}, status_code=400)
    conn = get_db()
    with conn:
        conn.execute("UPDATE users SET role=? WHERE id=?", (role, uid))
    conn.close()
    return JSONResponse({"message": "Hak akses diperbarui."})

# --- DOCTORS & JADWAL / CUTI ---
async def list_doctors(request):
    poli = request.query_params.get("poli")
    conn = get_db()
    if poli:
        rows = conn.execute("SELECT * FROM doctors WHERE poli = ? ORDER BY id", (poli,)).fetchall()
    else:
        rows = conn.execute("SELECT * FROM doctors ORDER BY id").fetchall()
    conn.close()
    return JSONResponse([dict(r) for r in rows])

async def create_doctor(request):
    user = get_current_user(request)
    if not user or user["role"] != "ADMIN":
        return JSONResponse({"detail": "Akses khusus Admin."}, status_code=403)
    body = await request.json()
    conn = get_db()
    with conn:
        cur = conn.execute(
            """INSERT INTO doctors (user_id, name, poli, specialty, bio, schedule_days, start_time, end_time, slot_minutes, off_dates)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                body.get("user_id"),
                body["name"].strip(),
                body["poli"].strip(),
                body.get("specialty", "").strip(),
                body.get("bio", "").strip(),
                body.get("schedule_days", "0,1,2,3,4,5,6"),
                body.get("start_time", "08:00"),
                body.get("end_time", "16:00"),
                int(body.get("slot_minutes", 30)),
                body.get("off_dates", "").strip(),
            )
        )
        doc = conn.execute("SELECT * FROM doctors WHERE id = ?", (cur.lastrowid,)).fetchone()
    conn.close()
    return JSONResponse(dict(doc), status_code=201)

async def update_doctor(request):
    user = get_current_user(request)
    if not user or user["role"] != "ADMIN":
        return JSONResponse({"detail": "Akses khusus Admin."}, status_code=403)
    doc_id = request.path_params["doc_id"]
    body = await request.json()
    conn = get_db()
    existing = conn.execute("SELECT * FROM doctors WHERE id = ?", (doc_id,)).fetchone()
    if not existing:
        conn.close()
        return JSONResponse({"detail": "Dokter tidak ditemukan."}, status_code=404)

    with conn:
        conn.execute(
            """UPDATE doctors SET name=?, poli=?, specialty=?, bio=?, schedule_days=?, start_time=?, end_time=?, slot_minutes=?, off_dates=?
               WHERE id=?""",
            (
                body.get("name", existing["name"]).strip(),
                body.get("poli", existing["poli"]).strip(),
                body.get("specialty", existing["specialty"]).strip(),
                body.get("bio", existing["bio"]).strip(),
                body.get("schedule_days", existing["schedule_days"]),
                body.get("start_time", existing["start_time"]),
                body.get("end_time", existing["end_time"]),
                int(body.get("slot_minutes", existing["slot_minutes"])),
                body.get("off_dates", existing["off_dates"]).strip(),
                doc_id
            )
        )
        doc = conn.execute("SELECT * FROM doctors WHERE id = ?", (doc_id,)).fetchone()
    conn.close()
    return JSONResponse(dict(doc))

async def delete_doctor(request):
    user = get_current_user(request)
    if not user or user["role"] != "ADMIN":
        return JSONResponse({"detail": "Akses khusus Admin."}, status_code=403)
    doc_id = request.path_params["doc_id"]
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM doctors WHERE id = ?", (doc_id,))
    conn.close()
    return JSONResponse({"message": "Dokter dihapus."})

# --- PATIENTS ---
async def list_patients(request):
    user = get_current_user(request)
    if not user or user["role"] != "ADMIN":
        return JSONResponse({"detail": "Akses khusus Admin."}, status_code=403)
    conn = get_db()
    rows = conn.execute(
        """SELECT u.id, u.name, u.email, u.phone, u.nik, u.address,
                  (SELECT COUNT(*) FROM reservations r WHERE r.user_id = u.id) AS total_visits
           FROM users u WHERE u.role = 'PATIENT' ORDER BY u.id DESC"""
    ).fetchall()
    conn.close()
    return JSONResponse([dict(r) for r in rows])

async def create_patient_by_admin(request):
    user = get_current_user(request)
    if not user or user["role"] != "ADMIN":
        return JSONResponse({"detail": "Akses khusus Admin."}, status_code=403)
    body = await request.json()
    name = (body.get("name") or "").strip()
    phone = (body.get("phone") or "").strip()
    nik = (body.get("nik") or "").strip()
    address = (body.get("address") or "").strip()
    email = (body.get("email") or f"pasien.{random.randint(1000,9999)}@klinik.local").strip().lower()

    if not name or not phone:
        return JSONResponse({"detail": "Nama dan No. HP pasien wajib diisi."}, status_code=400)

    conn = get_db()
    try:
        with conn:
            cur = conn.execute(
                "INSERT INTO users (name, email, phone, nik, address, password_hash, role) VALUES (?, ?, ?, ?, ?, ?, 'PATIENT')",
                (name, email, phone, nik, address, hash_password("Pasien#12345"))
            )
            p = conn.execute("SELECT id, name, email, phone, nik, address FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
        return JSONResponse(dict(p), status_code=201)
    except sqlite3.IntegrityError:
        return JSONResponse({"detail": "Email pasien sudah terdaftar."}, status_code=409)
    finally:
        conn.close()

async def delete_patient(request):
    user = get_current_user(request)
    if not user or user["role"] != "ADMIN":
        return JSONResponse({"detail": "Akses khusus Admin."}, status_code=403)
    pid = request.path_params["patient_id"]
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM users WHERE id = ? AND role = 'PATIENT'", (pid,))
    conn.close()
    return JSONResponse({"message": "Data pasien dihapus."})

# --- SERVICES ---
async def list_services(request):
    conn = get_db()
    rows = conn.execute("SELECT * FROM services ORDER BY poli, code").fetchall()
    conn.close()
    return JSONResponse([dict(r) for r in rows])

async def create_service(request):
    user = get_current_user(request)
    if not user or user["role"] != "ADMIN":
        return JSONResponse({"detail": "Akses khusus Admin."}, status_code=403)
    body = await request.json()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute(
                "INSERT INTO services (code, name, poli, price, duration_minutes, description) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    body["code"].strip().upper(),
                    body["name"].strip(),
                    body["poli"].strip(),
                    int(body.get("price", 0)),
                    int(body.get("duration_minutes", 30)),
                    body.get("description", "").strip()
                )
            )
            srv = conn.execute("SELECT * FROM services WHERE id = ?", (cur.lastrowid,)).fetchone()
        return JSONResponse(dict(srv), status_code=201)
    except sqlite3.IntegrityError:
        return JSONResponse({"detail": "Kode layanan sudah digunakan."}, status_code=409)
    finally:
        conn.close()

async def delete_service(request):
    user = get_current_user(request)
    if not user or user["role"] != "ADMIN":
        return JSONResponse({"detail": "Akses khusus Admin."}, status_code=403)
    sid = request.path_params["service_id"]
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM services WHERE id = ?", (sid,))
    conn.close()
    return JSONResponse({"message": "Layanan dihapus."})

# --- MEDICAL RECORDS ---
async def list_medical_records(request):
    user = get_current_user(request)
    if not user:
        return JSONResponse({"detail": "Silakan masuk."}, status_code=401)
    conn = get_db()
    if user["role"] in ("ADMIN", "DOCTOR"):
        rows = conn.execute("SELECT * FROM medical_records ORDER BY id DESC").fetchall()
    else:
        rows = conn.execute(
            "SELECT * FROM medical_records WHERE patient_name = ? ORDER BY id DESC",
            (user["name"],)
        ).fetchall()
    conn.close()
    return JSONResponse([dict(r) for r in rows])

async def create_medical_record(request):
    user = get_current_user(request)
    if not user or user["role"] not in ("ADMIN", "DOCTOR"):
        return JSONResponse({"detail": "Akses khusus Dokter atau Admin."}, status_code=403)
    body = await request.json()
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn = get_db()
    with conn:
        cur = conn.execute(
            """INSERT INTO medical_records
               (reservation_id, patient_name, patient_phone, poli, doctor_name, visit_date, complaint, diagnosis, treatment, prescription, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                body.get("reservation_id"),
                body["patient_name"].strip(),
                body.get("patient_phone", "").strip(),
                body["poli"].strip(),
                body["doctor_name"].strip(),
                body.get("visit_date") or datetime.now().strftime("%Y-%m-%d"),
                body.get("complaint", "").strip(),
                body["diagnosis"].strip(),
                body.get("treatment", "").strip(),
                body.get("prescription", "").strip(),
                now_str
            )
        )
        if body.get("reservation_id"):
            conn.execute(
                "UPDATE reservations SET status = 'SELESAI', doctor_note = ? WHERE id = ?",
                (f"{body['diagnosis'].strip()} — {body.get('prescription', '').strip()}", body["reservation_id"])
            )
        rec = conn.execute("SELECT * FROM medical_records WHERE id = ?", (cur.lastrowid,)).fetchone()
    conn.close()
    return JSONResponse(dict(rec), status_code=201)

async def delete_medical_record(request):
    user = get_current_user(request)
    if not user or user["role"] != "ADMIN":
        return JSONResponse({"detail": "Akses khusus Admin."}, status_code=403)
    rid = request.path_params["rec_id"]
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM medical_records WHERE id = ?", (rid,))
    conn.close()
    return JSONResponse({"message": "Rekam medis dihapus."})

# --- SLOTS & RESERVATIONS ---
async def get_slots(request):
    doctor_id = request.query_params.get("doctor_id")
    date_str = request.query_params.get("date")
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

    off_list = [d.strip() for d in (doc["off_dates"] or "").split(",") if d.strip()]
    if date_str in off_list:
        conn.close()
        return JSONResponse({"slots": [], "note": "Dokter sedang cuti / libur pada tanggal ini."})

    allowed_days = [int(d) for d in doc["schedule_days"].split(",") if d.strip() != ""]
    if dt.weekday() not in allowed_days:
        conn.close()
        return JSONResponse({"slots": [], "note": "Dokter tidak praktik pada hari ini."})

    booked_rows = conn.execute(
        "SELECT slot_time FROM reservations WHERE doctor_id = ? AND reservation_date = ? AND status NOT IN ('DIBATALKAN', 'TIDAK_HADIR')",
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

    if user["role"] == "DOCTOR":
        doc = conn.execute("SELECT * FROM doctors WHERE user_id = ? OR name = ?", (user["id"], user["name"])).fetchone()
        if doc:
            rows = conn.execute(
                """SELECT r.*, d.name AS doctor_name, d.specialty AS doctor_specialty
                   FROM reservations r JOIN doctors d ON r.doctor_id = d.id
                   WHERE r.doctor_id = ?
                   ORDER BY r.reservation_date DESC, r.slot_time ASC""",
                (doc["id"],)
            ).fetchall()
        else:
            rows = conn.execute(
                """SELECT r.*, d.name AS doctor_name, d.specialty AS doctor_specialty
                   FROM reservations r JOIN doctors d ON r.doctor_id = d.id
                   ORDER BY r.reservation_date DESC, r.slot_time ASC"""
            ).fetchall()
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
               WHERE poli = ? AND reservation_date = ? AND status IN ('MENUNGGU', 'DIKONFIRMASI', 'HADIR', 'DIPERIKSA')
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
        return JSONResponse({"detail": "Anda harus masuk sebelum membuat reservasi."}, status_code=401)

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

            target_user_id = body.get("user_id") if (user["role"] == "ADMIN" and body.get("user_id")) else user["id"]

            count_today = conn.execute(
                "SELECT COUNT(*) AS cnt FROM reservations WHERE poli = ? AND reservation_date = ?",
                (poli, reservation_date)
            ).fetchone()["cnt"]
            prefix = POLI_PREFIX.get(poli, "R")
            queue_number = f"{prefix}-{count_today + 1:03d}"

            rand_suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=4))
            booking_code = f"KH-{reservation_date.replace('-', '')[2:]}-{rand_suffix}"
            created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            fee = POLI_FEE.get(poli, 100000)

            cur = conn.execute(
                """INSERT INTO reservations
                   (booking_code, queue_number, user_id, patient_name, patient_phone, poli, doctor_id, reservation_date, slot_time, complaint, status, payment_status, fee_amount, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'MENUNGGU', 'BELUM_BAYAR', ?, ?)""",
                (booking_code, queue_number, target_user_id, patient_name, patient_phone, poli, doctor_id, reservation_date, slot_time, complaint, fee, created_at)
            )
            new_id = cur.lastrowid

            created = conn.execute(
                """SELECT r.*, d.name AS doctor_name, d.specialty AS doctor_specialty
                   FROM reservations r JOIN doctors d ON r.doctor_id = d.id
                   WHERE r.id = ?""",
                (new_id,)
            ).fetchone()

        return JSONResponse(dict(created), status_code=201)
    except sqlite3.IntegrityError:
        return JSONResponse({"detail": "Slot waktu tersebut sudah terisi pasien lain."}, status_code=409)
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

    if user["role"] == "PATIENT" and existing["user_id"] != user["id"]:
        conn.close()
        return JSONResponse({"detail": "Anda hanya dapat mengubah reservasi milik sendiri."}, status_code=403)

    patient_name = (body.get("patient_name") or existing["patient_name"]).strip()
    patient_phone = (body.get("patient_phone") or existing["patient_phone"]).strip()
    complaint = (body.get("complaint") or existing["complaint"]).strip()
    reservation_date = (body.get("reservation_date") or existing["reservation_date"]).strip()
    slot_time = (body.get("slot_time") or existing["slot_time"]).strip()
    doctor_id = body.get("doctor_id") or existing["doctor_id"]
    poli = (body.get("poli") or existing["poli"]).strip()

    status = existing["status"]
    payment_status = existing["payment_status"]
    admin_note = existing["admin_note"]
    doctor_note = existing["doctor_note"]
    rating_score = existing["rating_score"]
    rating_review = existing["rating_review"]

    valid_statuses = ("MENUNGGU", "DIKONFIRMASI", "HADIR", "DIPERIKSA", "SELESAI", "TIDAK_HADIR", "DIBATALKAN")
    if body.get("status") in valid_statuses:
        if user["role"] in ("ADMIN", "DOCTOR") or body["status"] == "DIBATALKAN":
            status = body["status"]

    if "payment_status" in body and body["payment_status"] in ("BELUM_BAYAR", "LUNAS"):
        payment_status = body["payment_status"]

    if "admin_note" in body and user["role"] == "ADMIN":
        admin_note = (body.get("admin_note") or "").strip()

    if "doctor_note" in body and user["role"] in ("DOCTOR", "ADMIN"):
        doctor_note = (body.get("doctor_note") or "").strip()

    if "rating_score" in body and int(body["rating_score"]) in (1, 2, 3, 4, 5):
        rating_score = int(body["rating_score"])
        rating_review = (body.get("rating_review") or "").strip()

    try:
        with conn:
            conn.execute(
                """UPDATE reservations
                   SET patient_name = ?, patient_phone = ?, poli = ?, doctor_id = ?,
                       reservation_date = ?, slot_time = ?, complaint = ?, status = ?,
                       payment_status = ?, admin_note = ?, doctor_note = ?, rating_score = ?, rating_review = ?
                   WHERE id = ?""",
                (patient_name, patient_phone, poli, doctor_id, reservation_date, slot_time, complaint, status,
                 payment_status, admin_note, doctor_note, rating_score, rating_review, res_id)
            )
            if rating_score > 0:
                avg_row = conn.execute(
                    "SELECT AVG(rating_score) AS avg_s, COUNT(*) AS cnt FROM reservations WHERE doctor_id = ? AND rating_score > 0",
                    (doctor_id,)
                ).fetchone()
                if avg_row and avg_row["cnt"] > 0:
                    conn.execute(
                        "UPDATE doctors SET rating_avg = ?, rating_count = ? WHERE id = ?",
                        (round(avg_row["avg_s"], 1), avg_row["cnt"], doctor_id)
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

# --- REPORTS & CSV EXPORT ---
async def admin_periodic_report(request):
    user = get_current_user(request)
    if not user or user["role"] != "ADMIN":
        return JSONResponse({"detail": "Akses khusus Admin."}, status_code=403)

    today = datetime.now().strftime("%Y-%m-%d")
    start_date = request.query_params.get("start") or today[:7] + "-01"
    end_date = request.query_params.get("end") or today

    conn = get_db()
    summary = conn.execute(
        """SELECT
             COUNT(*) AS total,
             SUM(CASE WHEN status = 'SELESAI' THEN 1 ELSE 0 END) AS selesai,
             SUM(CASE WHEN status IN ('MENUNGGU', 'DIKONFIRMASI', 'HADIR', 'DIPERIKSA') THEN 1 ELSE 0 END) AS aktif,
             SUM(CASE WHEN status IN ('DIBATALKAN', 'TIDAK_HADIR') THEN 1 ELSE 0 END) AS batal,
             SUM(CASE WHEN payment_status = 'LUNAS' THEN fee_amount ELSE 0 END) AS pendapatan
           FROM reservations
           WHERE reservation_date BETWEEN ? AND ?""",
        (start_date, end_date)
    ).fetchone()

    per_poli = conn.execute(
        """SELECT poli, COUNT(*) AS jumlah,
                  SUM(CASE WHEN status = 'SELESAI' THEN 1 ELSE 0 END) AS selesai,
                  SUM(CASE WHEN payment_status = 'LUNAS' THEN fee_amount ELSE 0 END) AS pendapatan
           FROM reservations
           WHERE reservation_date BETWEEN ? AND ?
           GROUP BY poli
           ORDER BY jumlah DESC""",
        (start_date, end_date)
    ).fetchall()

    details = conn.execute(
        """SELECT r.*, d.name AS doctor_name
           FROM reservations r
           JOIN doctors d ON r.doctor_id = d.id
           WHERE r.reservation_date BETWEEN ? AND ?
           ORDER BY r.reservation_date ASC, r.queue_number ASC""",
        (start_date, end_date)
    ).fetchall()
    conn.close()

    return JSONResponse({
        "start": start_date,
        "end": end_date,
        "summary": {k: (summary[k] or 0) for k in summary.keys()},
        "per_poli": [dict(p) for p in per_poli],
        "details": [dict(d) for d in details],
    })

async def export_report_csv(request):
    today = datetime.now().strftime("%Y-%m-%d")
    start_date = request.query_params.get("start") or today[:7] + "-01"
    end_date = request.query_params.get("end") or today

    conn = get_db()
    rows = conn.execute(
        """SELECT r.booking_code, r.queue_number, r.reservation_date, r.slot_time, r.patient_name,
                  r.patient_phone, r.poli, d.name AS doctor_name, r.status, r.payment_status, r.fee_amount
           FROM reservations r JOIN doctors d ON r.doctor_id = d.id
           WHERE r.reservation_date BETWEEN ? AND ?
           ORDER BY r.reservation_date ASC, r.queue_number ASC""",
        (start_date, end_date)
    ).fetchall()
    conn.close()

    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Kode Booking", "No Antrean", "Tanggal", "Jam", "Nama Pasien", "No HP", "Poli", "Dokter", "Status", "Pembayaran", "Biaya"])
    for r in rows:
        writer.writerow([r["booking_code"], r["queue_number"], r["reservation_date"], r["slot_time"], r["patient_name"], r["patient_phone"], r["poli"], r["doctor_name"], r["status"], r["payment_status"], r["fee_amount"]])

    return Response(
        content=buf.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=laporan_klinik_{start_date}_sd_{end_date}.csv"}
    )

async def live_queue_board(request):
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_db()
    rows = conn.execute(
        """SELECT poli, queue_number, patient_name, reservation_date, slot_time, status
           FROM reservations
           WHERE reservation_date >= ? AND status IN ('MENUNGGU', 'DIKONFIRMASI', 'HADIR', 'DIPERIKSA')
           ORDER BY reservation_date ASC, slot_time ASC, queue_number ASC""",
        (today,)
    ).fetchall()
    conn.close()
    return JSONResponse([dict(r) for r in rows])

routes = [
    Route("/", homepage),
    Route("/api/auth/register", register, methods=["POST"]),
    Route("/api/auth/login", login, methods=["POST"]),
    Route("/api/auth/google", google_oauth_demo, methods=["POST"]),
    Route("/api/auth/profile", update_profile, methods=["PUT"]),
    Route("/api/users", list_all_users, methods=["GET"]),
    Route("/api/users/{user_id:int}/role", update_user_role, methods=["PUT"]),
    Route("/api/doctors", list_doctors, methods=["GET"]),
    Route("/api/doctors", create_doctor, methods=["POST"]),
    Route("/api/doctors/{doc_id:int}", update_doctor, methods=["PUT"]),
    Route("/api/doctors/{doc_id:int}", delete_doctor, methods=["DELETE"]),
    Route("/api/patients", list_patients, methods=["GET"]),
    Route("/api/patients", create_patient_by_admin, methods=["POST"]),
    Route("/api/patients/{patient_id:int}", delete_patient, methods=["DELETE"]),
    Route("/api/services", list_services, methods=["GET"]),
    Route("/api/services", create_service, methods=["POST"]),
    Route("/api/services/{service_id:int}", delete_service, methods=["DELETE"]),
    Route("/api/medical-records", list_medical_records, methods=["GET"]),
    Route("/api/medical-records", create_medical_record, methods=["POST"]),
    Route("/api/medical-records/{rec_id:int}", delete_medical_record, methods=["DELETE"]),
    Route("/api/slots", get_slots, methods=["GET"]),
    Route("/api/queue/live", live_queue_board, methods=["GET"]),
    Route("/api/reservations", list_reservations, methods=["GET"]),
    Route("/api/reservations", create_reservation, methods=["POST"]),
    Route("/api/reservations/{res_id:int}", update_reservation, methods=["PUT"]),
    Route("/api/reservations/{res_id:int}", delete_reservation, methods=["DELETE"]),
    Route("/api/admin/reports", admin_periodic_report, methods=["GET"]),
    Route("/api/admin/reports/export", export_report_csv, methods=["GET"]),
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
