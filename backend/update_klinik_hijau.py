import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
APP_DIR = BASE_DIR / "app"
FRONTEND_DIR = BASE_DIR.parent / "frontend"

APP_DIR.mkdir(parents=True, exist_ok=True)
FRONTEND_DIR.mkdir(parents=True, exist_ok=True)

for db_file in BASE_DIR.glob("*.db"):
    try:
        db_file.unlink()
        print(f"Database lama dihapus: {db_file.name}")
    except Exception as e:
        print(f"Info: {e}")

# 1. app/database.py
database_code = '''import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "klinik_hijau.db"

def get_db():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=10.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    return conn

def init_db():
    conn = get_db()
    with conn:
        conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT DEFAULT '',
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('PATIENT', 'ADMIN'))
        );

        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            poli TEXT NOT NULL,
            specialty TEXT NOT NULL,
            bio TEXT NOT NULL,
            schedule_days TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            slot_minutes INTEGER NOT NULL DEFAULT 30
        );

        CREATE TABLE IF NOT EXISTS holidays (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            holiday_date TEXT UNIQUE NOT NULL,
            description TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS reservations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            booking_code TEXT UNIQUE NOT NULL,
            queue_number TEXT NOT NULL,
            user_id INTEGER NOT NULL,
            patient_name TEXT NOT NULL,
            patient_phone TEXT NOT NULL,
            poli TEXT NOT NULL,
            doctor_id INTEGER NOT NULL,
            reservation_date TEXT NOT NULL,
            slot_time TEXT NOT NULL,
            complaint TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'MENUNGGU'
                CHECK(status IN ('MENUNGGU', 'DIPERIKSA', 'SELESAI', 'DIBATALKAN')),
            admin_note TEXT DEFAULT '',
            created_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (doctor_id) REFERENCES doctors(id) ON DELETE CASCADE
        );

        CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_active_slot
        ON reservations(doctor_id, reservation_date, slot_time)
        WHERE status != 'DIBATALKAN';
        """)
    conn.close()
'''

# 2. app/seed.py
seed_code = '''import hashlib
import os
from datetime import datetime
from app.database import get_db, init_db

def hash_password(password: str) -> str:
    salt = os.urandom(16).hex()
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000).hex()
    return f"{salt}${digest}"

def run_seed():
    init_db()
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM reservations")
        conn.execute("DELETE FROM doctors")
        conn.execute("DELETE FROM users")

        users = [
            ("Admin Klinik Hijau", "admin@klinik.test", "081200001111", hash_password("Admin#12345"), "ADMIN"),
            ("Budi Santoso", "budi@pasien.test", "081234567890", hash_password("Pasien#12345"), "PATIENT"),
            ("Nadia Putri", "nadia@pasien.test", "081298765432", hash_password("Pasien#12345"), "PATIENT"),
        ]
        conn.executemany(
            "INSERT INTO users (name, email, phone, password_hash, role) VALUES (?, ?, ?, ?, ?)",
            users
        )

        doctors = [
            (
                "dr. Aruna Wijaya",
                "Poli Umum",
                "Dokter Umum & Kesehatan Preventif",
                "Berpengalaman 9 tahun menangani pemeriksaan kesehatan menyeluruh dengan pendekatan holistik dan ramah.",
                "0,1,2,3,4,5",
                "08:00",
                "14:00",
                30
            ),
            (
                "drg. Kalista Maharani, Sp.KG",
                "Poli Gigi",
                "Spesialis Konservasi Gigi Estetik",
                "Fokus pada perawatan gigi tanpa rasa cemas, restorasi estetik, dan kesehatan gusi keluarga.",
                "0,1,2,3,4,5",
                "09:00",
                "15:00",
                30
            ),
            (
                "dr. Bagas Pratama, Sp.A",
                "Poli Anak",
                "Spesialis Kesehatan Anak & Tumbuh Kembang",
                "Mendampingi pemantauan nutrisi, imunisasi, dan kesehatan anak dalam suasana ruang periksa yang hangat.",
                "0,1,2,3,4,5",
                "08:30",
                "13:30",
                30
            ),
            (
                "dr. Sekar Larasati, Sp.OG",
                "Poli Kandungan",
                "Spesialis Obstetri & Ginekologi",
                "Layanan konsultasi kehamilan, USG 4D, dan kesehatan reproduksi wanita dengan privasi terjaga.",
                "0,1,2,3,4,5",
                "10:00",
                "16:00",
                30
            ),
        ]
        conn.executemany(
            """INSERT INTO doctors (name, poli, specialty, bio, schedule_days, start_time, end_time, slot_minutes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            doctors
        )

        today = datetime.now().strftime("%Y-%m-%d")
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        budi_id = conn.execute("SELECT id FROM users WHERE email='budi@pasien.test'").fetchone()["id"]
        nadia_id = conn.execute("SELECT id FROM users WHERE email='nadia@pasien.test'").fetchone()["id"]
        doc_umum = conn.execute("SELECT id FROM doctors WHERE poli='Poli Umum'").fetchone()["id"]

        sample_res = [
            ("KH-2026-001", "U-001", nadia_id, "Nadia Putri", "081298765432", "Poli Umum", doc_umum, today, "09:00", "Demam ringan dan tenggorokan kering sejak kemarin", "DIPERIKSA", "Tekanan darah normal 115/75", now_str),
            ("KH-2026-002", "U-002", budi_id, "Budi Santoso", "081234567890", "Poli Umum", doc_umum, today, "09:30", "Kontrol rutin tekanan darah dan cek kolesterol", "MENUNGGU", "", now_str),
        ]
        conn.executemany(
            """INSERT INTO reservations
               (booking_code, queue_number, user_id, patient_name, patient_phone, poli, doctor_id, reservation_date, slot_time, complaint, status, admin_note, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            sample_res
        )
    conn.close()
    print("Seed Klinik Hijau selesai! Akun siap digunakan.")

if __name__ == "__main__":
    run_seed()
'''

# 3. app/main.py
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
        return JSONResponse({"detail": "Semua kolom (Nama, No. HP, Poli, Dokter, Tanggal, Jam, Keluhan) wajib diisi."}, status_code=400)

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
    today = request.query_params.get("date") or datetime.now().strftime("%Y-%m-%d")
    conn = get_db()
    rows = conn.execute(
        """SELECT poli, queue_number, patient_name, slot_time, status
           FROM reservations
           WHERE reservation_date = ? AND status IN ('MENUNGGU', 'DIPERIKSA')
           ORDER BY poli, queue_number ASC""",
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

# 4. frontend/index.html
html_code = '''<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Klinik Hijau — Layanan Kesehatan Holistik & Terpadu</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;0,700;1,500&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg-cream: #F9F7F2;
      --bg-paper: #FFFFFF;
      --bg-sand: #F0ECE1;
      --sage-deep: #2F483E;
      --sage-mid: #4A6B5D;
      --sage-soft: #E3EAE5;
      --terracotta: #C2744E;
      --ink-dark: #1E2623;
      --ink-muted: #5C6862;
      --border-hairline: #E2DDD2;
      --radius-lg: 20px;
      --radius-md: 12px;
      --shadow-soft: 0 12px 32px rgba(47, 72, 62, 0.06);
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }

    body {
      font-family: 'Plus Jakarta Sans', sans-serif;
      background-color: var(--bg-cream);
      color: var(--ink-dark);
      line-height: 1.65;
      -webkit-font-smoothing: antialiased;
    }

    h1, h2, h3, .serif {
      font-family: 'Cormorant Garamond', serif;
      font-weight: 600;
      letter-spacing: -0.01em;
    }

    header {
      position: sticky;
      top: 0;
      z-index: 40;
      background: rgba(249, 247, 242, 0.92);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border-hairline);
    }

    .nav-wrap {
      max-width: 1180px;
      margin: 0 auto;
      padding: 16px 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
      text-decoration: none;
      color: var(--sage-deep);
      cursor: pointer;
    }

    .brand-mark {
      width: 38px;
      height: 38px;
      border-radius: 50%;
      background: var(--sage-deep);
      color: var(--bg-cream);
      display: grid;
      place-items: center;
      font-family: 'Cormorant Garamond', serif;
      font-size: 21px;
      font-style: italic;
    }

    .brand-name {
      font-family: 'Cormorant Garamond', serif;
      font-size: 25px;
      font-weight: 700;
      line-height: 1;
    }

    .brand-sub {
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.14em;
      color: var(--ink-muted);
    }

    .nav-links {
      display: flex;
      align-items: center;
      gap: 24px;
    }

    .nav-links a {
      text-decoration: none;
      color: var(--ink-muted);
      font-size: 14px;
      font-weight: 500;
      cursor: pointer;
      transition: color 0.2s;
    }

    .nav-links a:hover, .nav-links a.active {
      color: var(--sage-deep);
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
      border-radius: 999px;
      font-size: 14px;
      font-weight: 600;
      cursor: pointer;
      border: 1px solid transparent;
      transition: all 0.2s ease;
      font-family: inherit;
    }

    .btn-primary {
      background: var(--sage-deep);
      color: #fff;
    }
    .btn-primary:hover { background: #233830; transform: translateY(-1px); }

    .btn-outline {
      background: transparent;
      border-color: var(--sage-deep);
      color: var(--sage-deep);
    }
    .btn-outline:hover { background: var(--sage-soft); }

    .btn-warm {
      background: var(--terracotta);
      color: #fff;
    }
    .btn-warm:hover { opacity: 0.92; }

    .btn-ghost {
      background: var(--bg-sand);
      color: var(--ink-dark);
    }
    .btn-ghost:hover { background: #E5DFD0; }

    .btn-danger {
      background: #FDF1F0;
      color: #B43C32;
      border-color: #F4CECA;
    }
    .btn-danger:hover { background: #FBE3E0; }

    .btn-sm { padding: 7px 14px; font-size: 13px; }

    .container {
      max-width: 1180px;
      margin: 0 auto;
      padding: 0 24px;
    }

    .section { padding: 64px 0; }

    .eyebrow {
      display: inline-block;
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.16em;
      color: var(--sage-mid);
      margin-bottom: 10px;
    }

    .hero {
      padding: 64px 0 56px;
      border-bottom: 1px solid var(--border-hairline);
    }

    .hero-grid {
      display: grid;
      grid-template-columns: 1.2fr 0.8fr;
      gap: 48px;
      align-items: center;
    }

    .hero h1 {
      font-size: clamp(38px, 5vw, 58px);
      line-height: 1.08;
      color: var(--sage-deep);
      margin-bottom: 20px;
    }

    .hero h1 em {
      font-style: italic;
      color: var(--terracotta);
    }

    .hero p {
      font-size: 16px;
      color: var(--ink-muted);
      max-width: 540px;
      margin-bottom: 28px;
    }

    .hero-card {
      background: var(--bg-paper);
      border: 1px solid var(--border-hairline);
      border-radius: var(--radius-lg);
      padding: 32px;
      box-shadow: var(--shadow-soft);
    }

    .stat-row {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 16px;
      margin-top: 32px;
      padding-top: 24px;
      border-top: 1px solid var(--border-hairline);
    }

    .stat-num {
      font-family: 'Cormorant Garamond', serif;
      font-size: 30px;
      font-weight: 700;
      color: var(--sage-deep);
      line-height: 1.1;
    }

    .stat-label {
      font-size: 12px;
      color: var(--ink-muted);
    }

    .grid-4 {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 20px;
    }

    .grid-2 {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 24px;
    }

    .editorial-card {
      background: var(--bg-paper);
      border: 1px solid var(--border-hairline);
      border-radius: var(--radius-lg);
      padding: 26px;
      transition: transform 0.2s, box-shadow 0.2s;
    }

    .editorial-card:hover {
      transform: translateY(-3px);
      box-shadow: var(--shadow-soft);
    }

    .facility-num {
      font-family: 'Cormorant Garamond', serif;
      font-size: 22px;
      font-style: italic;
      color: var(--terracotta);
      margin-bottom: 12px;
    }

    .editorial-card h3 {
      font-size: 23px;
      color: var(--sage-deep);
      margin-bottom: 8px;
    }

    .editorial-card p {
      font-size: 14px;
      color: var(--ink-muted);
    }

    .poli-pill {
      display: inline-block;
      padding: 4px 12px;
      border-radius: 999px;
      background: var(--sage-soft);
      color: var(--sage-deep);
      font-size: 12px;
      font-weight: 600;
      margin-bottom: 12px;
    }

    .doc-meta {
      margin-top: 16px;
      padding-top: 14px;
      border-top: 1px dashed var(--border-hairline);
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 13px;
      color: var(--ink-muted);
    }

    .panel {
      background: var(--bg-paper);
      border: 1px solid var(--border-hairline);
      border-radius: var(--radius-lg);
      padding: 32px;
      box-shadow: var(--shadow-soft);
    }

    .form-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
    }

    .form-group {
      display: flex;
      flex-direction: column;
      gap: 6px;
      margin-bottom: 16px;
    }

    label {
      font-size: 13px;
      font-weight: 600;
      color: var(--sage-deep);
    }

    input, select, textarea {
      width: 100%;
      padding: 11px 14px;
      border-radius: var(--radius-md);
      border: 1px solid var(--border-hairline);
      background: var(--bg-cream);
      font-family: inherit;
      font-size: 14px;
      color: var(--ink-dark);
      outline: none;
      transition: border-color 0.2s, background 0.2s;
    }

    input:focus, select:focus, textarea:focus {
      border-color: var(--sage-deep);
      background: #fff;
    }

    .slot-grid {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(92px, 1fr));
      gap: 10px;
      margin-top: 8px;
    }

    .slot-btn {
      padding: 10px 8px;
      border-radius: 10px;
      border: 1px solid var(--border-hairline);
      background: var(--bg-cream);
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      text-align: center;
      transition: all 0.15s;
    }

    .slot-btn:hover:not(:disabled) {
      border-color: var(--sage-deep);
      background: var(--sage-soft);
    }

    .slot-btn.selected {
      background: var(--sage-deep);
      color: #fff;
      border-color: var(--sage-deep);
    }

    .slot-btn:disabled {
      opacity: 0.4;
      cursor: not-allowed;
      text-decoration: line-through;
    }

    .queue-monitor {
      background: var(--sage-deep);
      color: var(--bg-cream);
      border-radius: var(--radius-lg);
      padding: 24px 28px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
      margin-bottom: 24px;
    }

    .queue-badge {
      background: rgba(255,255,255,0.14);
      padding: 10px 18px;
      border-radius: 14px;
      text-align: center;
    }

    .queue-badge .big {
      font-family: 'Cormorant Garamond', serif;
      font-size: 32px;
      font-weight: 700;
      line-height: 1;
    }

    .status {
      display: inline-block;
      padding: 4px 12px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 700;
    }
    .status-MENUNGGU { background: #FEF6E6; color: #9C6514; }
    .status-DIPERIKSA { background: #E3EAE5; color: #2F483E; }
    .status-SELESAI { background: #E8F3EE; color: #1E6B4B; }
    .status-DIBATALKAN { background: #FDF1F0; color: #B43C32; }

    .table-wrap { overflow-x: auto; }
    table {
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }
    th, td {
      text-align: left;
      padding: 13px 14px;
      border-bottom: 1px solid var(--border-hairline);
    }
    th {
      font-size: 12px;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: var(--ink-muted);
      background: var(--bg-cream);
    }

    .modal-backdrop {
      position: fixed;
      inset: 0;
      background: rgba(30, 38, 35, 0.55);
      backdrop-filter: blur(4px);
      display: none;
      align-items: center;
      justify-content: center;
      padding: 20px;
      z-index: 100;
    }
    .modal-backdrop.open { display: flex; }

    .modal-box {
      background: var(--bg-paper);
      border-radius: var(--radius-lg);
      max-width: 480px;
      width: 100%;
      padding: 32px;
      border: 1px solid var(--border-hairline);
      box-shadow: 0 24px 60px rgba(0,0,0,0.18);
      max-height: 92vh;
      overflow-y: auto;
    }

    .receipt-paper {
      background: #FFFDF9;
      border: 1.5px dashed #BFB7A6;
      border-radius: 16px;
      padding: 26px;
    }

    .receipt-row {
      display: flex;
      justify-content: space-between;
      padding: 8px 0;
      border-bottom: 1px solid #EFECE4;
      font-size: 13.5px;
      gap: 12px;
    }

    .receipt-row span:first-child { color: var(--ink-muted); }
    .receipt-row span:last-child { font-weight: 600; text-align: right; }

    .tabs {
      display: flex;
      gap: 10px;
      margin-bottom: 24px;
      border-bottom: 1px solid var(--border-hairline);
      padding-bottom: 12px;
      flex-wrap: wrap;
    }

    .hidden { display: none !important; }

    .alert {
      padding: 12px 16px;
      border-radius: 12px;
      font-size: 13.5px;
      margin-bottom: 16px;
      background: var(--sage-soft);
      color: var(--sage-deep);
    }

    footer {
      border-top: 1px solid var(--border-hairline);
      padding: 36px 0;
      margin-top: 64px;
      color: var(--ink-muted);
      font-size: 13px;
    }

    @media (max-width: 900px) {
      .hero-grid, .grid-4, .grid-2, .form-grid { grid-template-columns: 1fr; }
      .nav-links { display: none; }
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
  <div class="nav-wrap">
    <div class="brand" onclick="showView('home')">
      <div class="brand-mark">H</div>
      <div>
        <div class="brand-name">Klinik Hijau</div>
        <div class="brand-sub">Holistic Medical Sanctuary</div>
      </div>
    </div>

    <nav class="nav-links">
      <a onclick="showView('home')" id="nav-home" class="active">Beranda & Profil</a>
      <a onclick="goToBooking()" id="nav-booking">Buat Reservasi</a>
      <a onclick="goToPatientDash()" id="nav-patient">Antrean & Riwayat Saya</a>
      <a onclick="showView('admin')" id="nav-admin" class="hidden">Dashboard Admin</a>
    </nav>

    <div class="nav-actions" id="authArea">
      <button class="btn btn-outline btn-sm" onclick="openAuthModal('login')">Masuk</button>
      <button class="btn btn-primary btn-sm" onclick="openAuthModal('register')">Daftar Akun</button>
    </div>
  </div>
</header>

<main id="view-home">
  <section class="hero">
    <div class="container hero-grid">
      <div>
        <span class="eyebrow">Klinik Pratama & Spesialis Terpadu</span>
        <h1>Perawatan medis yang <em>tenang</em>, personal, dan terukur.</h1>
        <p>
          Klinik Hijau menghadirkan pengalaman layanan kesehatan tanpa antrean panjang yang melelahkan.
          Daftar dari rumah, pantau giliran periksa secara langsung, dan konsultasikan kesehatan Anda bersama dokter berpengalaman.
        </p>
        <div style="display:flex; gap:12px; flex-wrap:wrap;">
          <button class="btn btn-primary" onclick="goToBooking()">Reservasi Jadwal Periksa</button>
          <a href="#dokter-section" class="btn btn-outline">Lihat Jadwal Dokter</a>
        </div>

        <div class="stat-row">
          <div>
            <div class="stat-num">4 Poli</div>
            <div class="stat-label">Umum, Gigi, Anak & Kandungan</div>
          </div>
          <div>
            <div class="stat-num">08.00–16.00</div>
            <div class="stat-label">Layanan Senin – Sabtu</div>
          </div>
          <div>
            <div class="stat-num">Live Queue</div>
            <div class="stat-label">Pantau nomor periksa real-time</div>
          </div>
        </div>
      </div>

      <div class="hero-card">
        <span class="eyebrow">Antrean Berjalan Hari Ini</span>
        <h3 class="serif" style="font-size:28px; color:var(--sage-deep); margin-bottom:8px;">
          Status Ruang Periksa
        </h3>
        <p style="font-size:13.5px; color:var(--ink-muted); margin-bottom:18px;">
          Transparansi giliran pasien di setiap poli Klinik Hijau hari ini.
        </p>
        <div id="publicQueueList" style="display:flex; flex-direction:column; gap:10px;">
          <div style="font-size:13px; color:var(--ink-muted);">Memuat data antrean...</div>
        </div>
      </div>
    </div>
  </section>

  <section class="section">
    <div class="container">
      <div style="max-width:640px; margin-bottom:36px;">
        <span class="eyebrow">Tentang & Fasilitas Klinik Hijau</span>
        <h2 style="font-size:38px; color:var(--sage-deep); margin-bottom:12px;">
          Dirancang untuk kenyamanan pemulihan Anda
        </h2>
        <p style="color:var(--ink-muted); font-size:15px;">
          Setiap sudut Klinik Hijau memadukan standar kebersihan medis modern dengan pencahayaan alami dan ruang tunggu yang menenangkan.
        </p>
      </div>

      <div class="grid-4">
        <div class="editorial-card">
          <div class="facility-num">01.</div>
          <h3>Ruang Konsultasi Privat</h3>
          <p>Ruang pemeriksaan kedap suara dengan tata udara HEPA filter untuk kenyamanan dan privasi pasien.</p>
        </div>
        <div class="editorial-card">
          <div class="facility-num">02.</div>
          <h3>Instalasi Farmasi Terpadu</h3>
          <p>Penyiapan resep obat terintegrasi langsung dengan catatan dokter tanpa perlu mengantre ulang.</p>
        </div>
        <div class="editorial-card">
          <div class="facility-num">03.</div>
          <h3>Laboratorium Diagnostik</h3>
          <p>Pemeriksaan darah lengkap, gula darah, kolesterol, dan urin dengan hasil digital cepat.</p>
        </div>
        <div class="editorial-card">
          <div class="facility-num">04.</div>
          <h3>Ruang Laktasi & Anak</h3>
          <p>Area ramah keluarga yang tenang dan bersih bagi ibu menyusui maupun pasien anak-anak.</p>
        </div>
      </div>
    </div>
  </section>

  <section class="section" id="dokter-section" style="background:var(--bg-sand); border-top:1px solid var(--border-hairline);">
    <div class="container">
      <div style="display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:16px; margin-bottom:36px;">
        <div>
          <span class="eyebrow">Tim Medis Kami</span>
          <h2 style="font-size:38px; color:var(--sage-deep);">Dokter & Poli Layanan</h2>
        </div>
        <button class="btn btn-primary" onclick="goToBooking()">Pilih Dokter & Reservasi →</button>
      </div>

      <div class="grid-2" id="doctorCatalog"></div>
    </div>
  </section>
</main>

<main id="view-booking" class="hidden">
  <section class="section">
    <div class="container" style="max-width:820px;">
      <span class="eyebrow">Formulir Pendaftaran Kunjungan</span>
      <h2 style="font-size:38px; color:var(--sage-deep); margin-bottom:8px;">Reservasi Klinik Hijau</h2>
      <p style="color:var(--ink-muted); margin-bottom:28px;">
        Lengkapi identitas pasien, poli tujuan, dokter, serta keluhan utama untuk mendapatkan nomor antrean dan struk kunjungan.
      </p>

      <div class="panel">
        <form id="bookingForm" onsubmit="submitBooking(event)">
          <div class="form-grid">
            <div class="form-group">
              <label>Nama Lengkap Pasien *</label>
              <input type="text" id="bookName" required placeholder="Contoh: Budi Santoso" />
            </div>
            <div class="form-group">
              <label>Nomor HP / WhatsApp *</label>
              <input type="tel" id="bookPhone" required placeholder="Contoh: 081234567890" />
            </div>
          </div>

          <div class="form-grid">
            <div class="form-group">
              <label>Pilih Poli *</label>
              <select id="bookPoli" required onchange="onPoliChange()">
                <option value="">-- Pilih Poli --</option>
                <option value="Poli Umum">Poli Umum</option>
                <option value="Poli Gigi">Poli Gigi</option>
                <option value="Poli Anak">Poli Anak</option>
                <option value="Poli Kandungan">Poli Kandungan</option>
              </select>
            </div>
            <div class="form-group">
              <label>Pilih Dokter *</label>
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
            <label>Pilih Jam Kunjungan (Slot Tersedia) *</label>
            <div id="slotContainer" class="slot-grid">
              <span style="font-size:13px; color:var(--ink-muted); grid-column:1/-1;">
                Pilih dokter dan tanggal untuk melihat jam tersedia.
              </span>
            </div>
            <input type="hidden" id="bookSlot" required />
          </div>

          <div class="form-group">
            <label>Keluhan Utama / Gejala yang Dirasakan *</label>
            <textarea id="bookComplaint" rows="3" required placeholder="Tuliskan keluhan singkat Anda agar dokter dapat bersiap..."></textarea>
          </div>

          <div style="display:flex; justify-content:flex-end; gap:12px; margin-top:20px;">
            <button type="button" class="btn btn-ghost" onclick="showView('home')">Batal</button>
            <button type="submit" class="btn btn-primary">Konfirmasi & Terbitkan Struk</button>
          </div>
        </form>
      </div>
    </div>
  </section>
</main>

<main id="view-patient" class="hidden">
  <section class="section">
    <div class="container">
      <div style="display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:16px; margin-bottom:28px;">
        <div>
          <span class="eyebrow">Ruang Pantau Pasien</span>
          <h2 style="font-size:38px; color:var(--sage-deep);">Status Antrean & Reservasi Saya</h2>
        </div>
        <button class="btn btn-primary" onclick="showView('booking')">+ Buat Reservasi Baru</button>
      </div>

      <div id="patientQueueBanner"></div>

      <div id="patientReservationsList" style="display:flex; flex-direction:column; gap:18px;"></div>
    </div>
  </section>
</main>

<main id="view-admin" class="hidden">
  <section class="section">
    <div class="container">
      <div style="display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:16px; margin-bottom:24px;">
        <div>
          <span class="eyebrow">Panel Manajemen Klinik</span>
          <h2 style="font-size:38px; color:var(--sage-deep);">Dashboard Operasional Admin</h2>
        </div>
      </div>

      <div class="tabs">
        <button class="btn btn-primary btn-sm" id="tab-queue-btn" onclick="switchAdminTab('queue')">Antrean & Daftar Pasien</button>
        <button class="btn btn-ghost btn-sm" id="tab-report-btn" onclick="switchAdminTab('report')">Laporan Bulanan</button>
      </div>

      <div id="admin-tab-queue">
        <div class="panel" style="margin-bottom:24px;">
          <div style="display:flex; gap:14px; flex-wrap:wrap; align-items:flex-end; margin-bottom:20px;">
            <div style="min-width:190px;">
              <label>Filter Tanggal</label>
              <input type="date" id="adminDateFilter" onchange="loadAdminReservations()" />
            </div>
            <div style="min-width:190px;">
              <label>Filter Poli</label>
              <select id="adminPoliFilter" onchange="loadAdminReservations()">
                <option value="">Semua Poli</option>
                <option value="Poli Umum">Poli Umum</option>
                <option value="Poli Gigi">Poli Gigi</option>
                <option value="Poli Anak">Poli Anak</option>
                <option value="Poli Kandungan">Poli Kandungan</option>
              </select>
            </div>
            <button class="btn btn-outline btn-sm" onclick="resetAdminFilter()">Tampilkan Semua Data</button>
          </div>

          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>No. Antrean</th>
                  <th>Tanggal & Jam</th>
                  <th>Pasien & No. HP</th>
                  <th>Poli & Dokter</th>
                  <th>Keluhan</th>
                  <th>Status</th>
                  <th>Aksi</th>
                </tr>
              </thead>
              <tbody id="adminTableBody"></tbody>
            </table>
          </div>
        </div>
      </div>

      <div id="admin-tab-report" class="hidden">
        <div class="panel">
          <div style="display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:16px; margin-bottom:24px;">
            <div>
              <label>Pilih Bulan Laporan</label>
              <input type="month" id="reportMonth" onchange="loadMonthlyReport()" />
            </div>
            <button class="btn btn-outline btn-sm" onclick="window.print()">Cetak Laporan</button>
          </div>

          <div class="grid-4" id="reportSummaryCards" style="margin-bottom:28px;"></div>

          <h3 class="serif" style="font-size:26px; color:var(--sage-deep); margin-bottom:12px;">Rekap Kunjungan per Poli</h3>
          <div class="table-wrap" style="margin-bottom:28px;">
            <table>
              <thead>
                <tr>
                  <th>Poli Layanan</th>
                  <th>Total Reservasi</th>
                  <th>Selesai Diperiksa</th>
                </tr>
              </thead>
              <tbody id="reportPoliBody"></tbody>
            </table>
          </div>

          <h3 class="serif" style="font-size:26px; color:var(--sage-deep); margin-bottom:12px;">Rincian Seluruh Pasien Bulan Ini</h3>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Tanggal</th>
                  <th>Antrean</th>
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
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:16px;">
      <h3 class="serif" style="font-size:30px; color:var(--sage-deep);" id="authModalTitle">Masuk ke Klinik Hijau</h3>
      <button class="btn btn-ghost btn-sm" onclick="closeModal('authModal')">✕</button>
    </div>

    <div id="authNotice" class="alert hidden"></div>

    <form id="authForm" onsubmit="submitAuth(event)">
      <div class="form-group hidden" id="regNameGroup">
        <label>Nama Lengkap</label>
        <input type="text" id="authName" placeholder="Nama lengkap Anda" />
      </div>
      <div class="form-group hidden" id="regPhoneGroup">
        <label>Nomor HP / WhatsApp</label>
        <input type="tel" id="authPhone" placeholder="0812xxxxxxxx" />
      </div>
      <div class="form-group">
        <label>Email</label>
        <input type="email" id="authEmail" required placeholder="nama@email.com" />
      </div>
      <div class="form-group">
        <label>Kata Sandi</label>
        <input type="password" id="authPassword" required placeholder="Minimal 6 karakter" />
      </div>
      <button type="submit" class="btn btn-primary" style="width:100%; margin-top:8px;" id="authSubmitBtn">Masuk</button>
    </form>

    <p style="text-align:center; font-size:13px; color:var(--ink-muted); margin-top:16px;">
      <span id="authSwitchText">Belum punya akun?</span>
      <a href="#" onclick="toggleAuthMode(event)" style="color:var(--sage-deep); font-weight:700;" id="authSwitchLink">Daftar di sini</a>
    </p>
  </div>
</div>

<div class="modal-backdrop" id="receiptModal">
  <div class="modal-box">
    <div class="receipt-paper" id="receiptContent"></div>
    <div class="no-print" style="display:flex; gap:10px; margin-top:18px;">
      <button class="btn btn-primary" style="flex:1;" onclick="window.print()">Cetak Struk</button>
      <button class="btn btn-outline" style="flex:1;" onclick="closeReceiptAndGoDash()">Lihat Status Antrean</button>
    </div>
  </div>
</div>

<div class="modal-backdrop" id="editModal">
  <div class="modal-box">
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:16px;">
      <h3 class="serif" style="font-size:28px; color:var(--sage-deep);">Edit Data Reservasi</h3>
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
          <label>Tanggal Kunjungan</label>
          <input type="date" id="editDate" required />
        </div>
        <div class="form-group">
          <label>Jam Slot (HH:MM)</label>
          <input type="text" id="editSlot" required placeholder="09:00" />
        </div>
      </div>
      <div class="form-group">
        <label>Keluhan</label>
        <textarea id="editComplaint" rows="2" required></textarea>
      </div>
      <div class="form-group hidden" id="editAdminStatusGroup">
        <label>Status Pemeriksaan (Admin)</label>
        <select id="editStatus">
          <option value="MENUNGGU">MENUNGGU</option>
          <option value="DIPERIKSA">DIPERIKSA (Sedang di Ruang Dokter)</option>
          <option value="SELESAI">SELESAI</option>
          <option value="DIBATALKAN">DIBATALKAN</option>
        </select>
      </div>
      <div class="form-group hidden" id="editAdminNoteGroup">
        <label>Catatan Hasil / Tindakan Admin</label>
        <textarea id="editAdminNote" rows="2" placeholder="Catatan medis singkat / hasil pemeriksaan..."></textarea>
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
    <div><strong>Klinik Hijau</strong> — Jl. Meranti Sehat No. 18 • Buka Senin – Sabtu, 08.00 – 16.00</div>
    <div>Layanan Darurat & Informasi: (0541) 778-900</div>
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
    return d.toISOString().split('T')[0];
  }

  async function api(path, options = {}) {
    const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
    if (state.token) headers['Authorization'] = `Bearer ${state.token}`;
    const res = await fetch(path, { ...options, headers });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || 'Terjadi kesalahan sistem.');
    return data;
  }

  function updateNavbar() {
    const authArea = document.getElementById('authArea');
    const navAdmin = document.getElementById('nav-admin');
    if (state.user) {
      authArea.innerHTML = `
        <span style="font-size:13px; color:var(--sage-deep); font-weight:600;">Halo, ${state.user.name.split(' ')[0]}</span>
        <button class="btn btn-ghost btn-sm" onclick="logout()">Keluar</button>
      `;
      if (state.user.role === 'ADMIN') {
        navAdmin.classList.remove('hidden');
      } else {
        navAdmin.classList.add('hidden');
      }
    } else {
      navAdmin.classList.add('hidden');
      authArea.innerHTML = `
        <button class="btn btn-outline btn-sm" onclick="openAuthModal('login')">Masuk</button>
        <button class="btn btn-primary btn-sm" onclick="openAuthModal('register')">Daftar Akun</button>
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
      document.getElementById('adminDateFilter').value = todayStr();
      document.getElementById('reportMonth').value = todayStr().slice(0, 7);
      loadAdminReservations();
    }
  }

  function goToBooking() {
    if (!state.user) {
      state.pendingBookingRedirect = true;
      openAuthModal('login', 'Silakan masuk atau buat akun terlebih dahulu sebelum melakukan reservasi klinik.');
      return;
    }
    showView('booking');
  }

  function goToPatientDash() {
    if (!state.user) {
      openAuthModal('login', 'Masuk ke akun Anda untuk memantau antrean dan riwayat reservasi.');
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
    document.getElementById('authModalTitle').textContent = isReg ? 'Daftar Akun Pasien' : 'Masuk ke Klinik Hijau';
    document.getElementById('regNameGroup').classList.toggle('hidden', !isReg);
    document.getElementById('regPhoneGroup').classList.toggle('hidden', !isReg);
    document.getElementById('authSubmitBtn').textContent = isReg ? 'Buat Akun Sekarang' : 'Masuk';
    document.getElementById('authSwitchText').textContent = isReg ? 'Sudah punya akun?' : 'Belum punya akun?';
    document.getElementById('authSwitchLink').textContent = isReg ? 'Masuk di sini' : 'Daftar di sini';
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
      <div class="editorial-card">
        <span class="poli-pill">${doc.poli}</span>
        <h3>${doc.name}</h3>
        <div style="font-size:13px; font-weight:600; color:var(--terracotta); margin-bottom:8px;">${doc.specialty}</div>
        <p>${doc.bio}</p>
        <div class="doc-meta">
          <span>Praktik: Senin – Sabtu (${doc.start_time} – ${doc.end_time})</span>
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
      const list = await api(`/api/queue/live?date=${todayStr()}`);
      const el = document.getElementById('publicQueueList');
      const polis = ['Poli Umum', 'Poli Gigi', 'Poli Anak', 'Poli Kandungan'];
      el.innerHTML = polis.map(p => {
        const serving = list.find(x => x.poli === p && x.status === 'DIPERIKSA');
        const waitingCount = list.filter(x => x.poli === p && x.status === 'MENUNGGU').length;
        return `
          <div style="display:flex; justify-content:space-between; align-items:center; padding:10px 14px; background:var(--bg-cream); border-radius:12px; border:1px solid var(--border-hairline);">
            <div>
              <div style="font-weight:700; font-size:13.5px; color:var(--sage-deep);">${p}</div>
              <div style="font-size:12px; color:var(--ink-muted);">${waitingCount} pasien menunggu</div>
            </div>
            <div style="text-align:right;">
              <div style="font-size:11px; color:var(--ink-muted);">Sedang Diperiksa</div>
              <div style="font-weight:700; color:var(--terracotta);">${serving ? serving.queue_number : 'Belum ada'}</div>
            </div>
          </div>
        `;
      }).join('');
    } catch (e) {}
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
    container.innerHTML = `<span style="font-size:13px; color:var(--ink-muted);">Memuat jam tersedia...</span>`;

    try {
      const data = await api(`/api/slots?doctor_id=${doctorId}&date=${dateVal}`);
      if (!data.slots || data.slots.length === 0) {
        container.innerHTML = `<span style="font-size:13px; color:#B43C32; grid-column:1/-1;">${data.note || 'Tidak ada slot tersedia pada tanggal ini.'}</span>`;
        return;
      }
      container.innerHTML = data.slots.map(s => `
        <button type="button" class="slot-btn" ${s.available ? '' : 'disabled'} onclick="selectSlot(this, '${s.time}')">
          ${s.time}
        </button>
      `).join('');
    } catch (err) {
      container.innerHTML = `<span style="font-size:13px; color:#B43C32;">${err.message}</span>`;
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
      alert('Silakan pilih salah satu jam kunjungan yang tersedia.');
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
      <div style="text-align:center; border-bottom:1px dashed #BFB7A6; padding-bottom:16px; margin-bottom:16px;">
        <div style="font-size:11px; letter-spacing:0.16em; text-transform:uppercase; color:var(--ink-muted);">Bukti Reservasi Resmi</div>
        <h3 class="serif" style="font-size:30px; color:var(--sage-deep); margin:4px 0;">Klinik Hijau</h3>
        <div style="font-size:12px; color:var(--ink-muted);">Jl. Meranti Sehat No. 18 • Telp (0541) 778-900</div>
      </div>

      <div style="text-align:center; background:var(--sage-soft); padding:14px; border-radius:12px; margin-bottom:16px;">
        <div style="font-size:11px; text-transform:uppercase; letter-spacing:0.12em; color:var(--sage-deep);">Nomor Antrean Anda</div>
        <div class="serif" style="font-size:44px; font-weight:700; color:var(--sage-deep); line-height:1.1;">${r.queue_number}</div>
        <div style="font-size:12px; color:var(--ink-muted);">Kode Booking: <strong>${r.booking_code}</strong></div>
      </div>

      <div class="receipt-row"><span>Nama Pasien</span><span>${r.patient_name}</span></div>
      <div class="receipt-row"><span>No. HP</span><span>${r.patient_phone}</span></div>
      <div class="receipt-row"><span>Poli Tujuan</span><span>${r.poli}</span></div>
      <div class="receipt-row"><span>Dokter</span><span>${r.doctor_name}</span></div>
      <div class="receipt-row"><span>Jadwal Periksa</span><span>${r.reservation_date} • Pukul ${r.slot_time}</span></div>
      <div class="receipt-row"><span>Keluhan</span><span>${r.complaint}</span></div>
      <div class="receipt-row" style="border:none;"><span>Status</span><span>${r.status}</span></div>

      <div style="margin-top:16px; padding-top:12px; border-top:1px dashed #BFB7A6; font-size:12px; color:var(--ink-muted); text-align:center;">
        Harap tiba 15 menit sebelum jadwal periksa. Pantau giliran antrean secara langsung melalui akun Anda.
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
        ? `Pasien sebelumnya (${active.currently_serving.queue_number} — ${active.currently_serving.patient_name}) sedang diperiksa dokter`
        : 'Belum ada pasien di dalam ruang periksa';

      banner.innerHTML = `
        <div class="queue-monitor">
          <div>
            <div style="font-size:11px; text-transform:uppercase; letter-spacing:0.14em; opacity:0.8;">Pemantauan Antrean Aktif • ${active.poli}</div>
            <h3 class="serif" style="font-size:28px; margin:4px 0;">
              ${active.status === 'DIPERIKSA' ? 'Giliran Anda! Silakan masuk ke ruang periksa.' : 'Status Anda: Sedang Menunggu Giliran'}
            </h3>
            <p style="font-size:13.5px; opacity:0.9;">
              Info Ruang Periksa: <strong>${servingInfo}</strong> • Sisa antrean di depan Anda: <strong>${active.patients_ahead} orang</strong>
            </p>
          </div>
          <div style="display:flex; gap:12px;">
            <div class="queue-badge">
              <div style="font-size:11px; opacity:0.85;">Nomor Anda</div>
              <div class="big">${active.queue_number}</div>
            </div>
            <div class="queue-badge">
              <div style="font-size:11px; opacity:0.85;">Sedang Diperiksa</div>
              <div class="big">${active.currently_serving ? active.currently_serving.queue_number : '-'}</div>
            </div>
          </div>
        </div>
      `;
    } else {
      banner.innerHTML = '';
    }

    const container = document.getElementById('patientReservationsList');
    if (list.length === 0) {
      container.innerHTML = `<div class="panel"><p style="color:var(--ink-muted);">Belum ada riwayat reservasi. Klik <strong>Buat Reservasi Baru</strong> untuk mendaftar.</p></div>`;
      return;
    }

    container.innerHTML = list.map(r => `
      <div class="panel" style="padding:24px;">
        <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:12px;">
          <div>
            <span class="status status-${r.status}">${r.status}</span>
            <span style="font-size:12px; color:var(--ink-muted); margin-left:8px;">Kode: <strong>${r.booking_code}</strong> • Antrean: <strong>${r.queue_number}</strong></span>
            <h3 class="serif" style="font-size:26px; color:var(--sage-deep); margin-top:6px;">${r.poli} — ${r.doctor_name}</h3>
            <p style="font-size:14px; color:var(--ink-muted);">
              Pasien: <strong>${r.patient_name}</strong> (${r.patient_phone}) • Jadwal: <strong>${r.reservation_date}, Pukul ${r.slot_time}</strong>
            </p>
            <p style="font-size:13.5px; margin-top:6px;">Keluhan: <em>"${r.complaint}"</em></p>
            ${r.admin_note ? `<p style="font-size:13px; color:var(--sage-deep); margin-top:6px; background:var(--sage-soft); padding:8px 12px; border-radius:8px;">Catatan Klinik: ${r.admin_note}</p>` : ''}
          </div>

          <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <button class="btn btn-outline btn-sm" onclick='showReceiptModal(${JSON.stringify(r)})'>Lihat / Cetak Struk</button>
            ${(r.status === 'MENUNGGU' || r.status === 'DIPERIKSA') ? `
              <button class="btn btn-ghost btn-sm" onclick="openEditModal(${r.id}, false)">Edit Reservasi</button>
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
    if (!confirm('Yakin ingin menghapus data reservasi ini?')) return;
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
      tbody.innerHTML = `<tr><td colspan="7" style="text-align:center; color:var(--ink-muted);">Tidak ada data reservasi untuk filter ini.</td></tr>`;
      return;
    }

    tbody.innerHTML = rows.map(r => `
      <tr>
        <td><strong>${r.queue_number}</strong><div style="font-size:11px; color:var(--ink-muted);">${r.booking_code}</div></td>
        <td>${r.reservation_date}<div style="font-size:12px; color:var(--ink-muted);">Jam ${r.slot_time}</div></td>
        <td><strong>${r.patient_name}</strong><div style="font-size:12px; color:var(--ink-muted);">${r.patient_phone}</div></td>
        <td><span class="poli-pill" style="margin:0;">${r.poli}</span><div style="font-size:12px; margin-top:4px;">${r.doctor_name}</div></td>
        <td style="max-width:220px; font-size:13px;">${r.complaint}</td>
        <td><span class="status status-${r.status}">${r.status}</span></td>
        <td>
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            ${r.status === 'MENUNGGU' ? `<button class="btn btn-primary btn-sm" onclick="quickStatus(${r.id}, 'DIPERIKSA')">Panggil Periksa</button>` : ''}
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
      <div class="editorial-card"><div class="stat-label">Total Kunjungan</div><div class="stat-num">${s.total}</div></div>
      <div class="editorial-card"><div class="stat-label">Selesai Diperiksa</div><div class="stat-num" style="color:#1E6B4B;">${s.selesai}</div></div>
      <div class="editorial-card"><div class="stat-label">Menunggu / Diperiksa</div><div class="stat-num" style="color:var(--terracotta);">${s.menunggu + s.diperiksa}</div></div>
      <div class="editorial-card"><div class="stat-label">Dibatalkan</div><div class="stat-num" style="color:#B43C32;">${s.dibatalkan}</div></div>
    `;

    document.getElementById('reportPoliBody').innerHTML = data.per_poli.length
      ? data.per_poli.map(p => `<tr><td><strong>${p.poli}</strong></td><td>${p.jumlah} pasien</td><td>${p.selesai} selesai</td></tr>`).join('')
      : `<tr><td colspan="3" style="color:var(--ink-muted);">Belum ada data pada bulan ini.</td></tr>`;

    document.getElementById('reportDetailBody').innerHTML = data.details.length
      ? data.details.map(d => `
          <tr>
            <td>${d.reservation_date} (${d.slot_time})</td>
            <td><strong>${d.queue_number}</strong></td>
            <td>${d.patient_name}</td>
            <td>${d.poli}</td>
            <td>${d.doctor_name}</td>
            <td><span class="status status-${d.status}">${d.status}</span></td>
          </tr>
        `).join('')
      : `<tr><td colspan="6" style="color:var(--ink-muted);">Belum ada rincian kunjungan pada bulan ini.</td></tr>`;
  }

  (async function init() {
    updateNavbar();
    await loadDoctors();
    await loadPublicQueue();
  })();
</script>
</body>
</html>
'''

(APP_DIR / "database.py").write_text(database_code, encoding="utf-8")
(APP_DIR / "seed.py").write_text(seed_code, encoding="utf-8")
(APP_DIR / "main.py").write_text(main_code, encoding="utf-8")
(FRONTEND_DIR / "index.html").write_text(html_code, encoding="utf-8")

print("Semua file Klinik Hijau berhasil diperbarui!")