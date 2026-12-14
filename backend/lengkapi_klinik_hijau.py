from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
APP_DIR = BASE_DIR / "app"
FRONTEND_DIR = BASE_DIR.parent / "frontend"

APP_DIR.mkdir(parents=True, exist_ok=True)
FRONTEND_DIR.mkdir(parents=True, exist_ok=True)

for db_file in BASE_DIR.glob("*.db*"):
    try:
        db_file.unlink()
    except Exception:
        pass

# ==================== 1. app/database.py ====================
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
            nik TEXT DEFAULT '',
            address TEXT DEFAULT '',
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('PATIENT', 'ADMIN'))
        );

        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            poli TEXT NOT NULL,
            specialty TEXT NOT NULL,
            bio TEXT NOT NULL,
            schedule_days TEXT NOT NULL DEFAULT '0,1,2,3,4,5',
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            slot_minutes INTEGER NOT NULL DEFAULT 30
        );

        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            poli TEXT NOT NULL,
            price INTEGER NOT NULL DEFAULT 0,
            duration_minutes INTEGER NOT NULL DEFAULT 30,
            description TEXT DEFAULT ''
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

        CREATE TABLE IF NOT EXISTS medical_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reservation_id INTEGER,
            patient_name TEXT NOT NULL,
            patient_phone TEXT DEFAULT '',
            poli TEXT NOT NULL,
            doctor_name TEXT NOT NULL,
            visit_date TEXT NOT NULL,
            complaint TEXT NOT NULL,
            diagnosis TEXT NOT NULL,
            treatment TEXT NOT NULL,
            prescription TEXT DEFAULT '',
            created_at TEXT NOT NULL
        );

        CREATE UNIQUE INDEX IF NOT EXISTS idx_unique_active_slot
        ON reservations(doctor_id, reservation_date, slot_time)
        WHERE status != 'DIBATALKAN';
        """)
    conn.close()
'''

# ==================== 2. app/seed.py ====================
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
        conn.execute("DELETE FROM medical_records")
        conn.execute("DELETE FROM reservations")
        conn.execute("DELETE FROM services")
        conn.execute("DELETE FROM doctors")
        conn.execute("DELETE FROM users")

        users = [
            ("Resepsionis Klinik Hijau", "admin@klinik.test", "081200001111", "6472010101900001", "Jl. Meranti Sehat No. 18", hash_password("Admin#12345"), "ADMIN"),
            ("Budi Santoso", "budi@pasien.test", "081234567890", "6472021405950002", "Jl. Pramuka No. 12, Samarinda", hash_password("Pasien#12345"), "PATIENT"),
            ("Nadia Putri", "nadia@pasien.test", "081298765432", "6472032208980004", "Jl. AW Syahranie No. 45, Samarinda", hash_password("Pasien#12345"), "PATIENT"),
        ]
        conn.executemany(
            "INSERT INTO users (name, email, phone, nik, address, password_hash, role) VALUES (?, ?, ?, ?, ?, ?, ?)",
            users
        )

        doctors = [
            ("dr. Aruna Wijaya", "Poli Umum", "Dokter Umum & Kesehatan Preventif", "Berpengalaman 9 tahun menangani pemeriksaan kesehatan menyeluruh dengan pendekatan holistik.", "0,1,2,3,4,5", "08:00", "14:00", 30),
            ("drg. Kalista Maharani, Sp.KG", "Poli Gigi", "Spesialis Konservasi Gigi Estetik", "Fokus pada perawatan gigi tanpa rasa cemas, restorasi estetik, dan kesehatan gusi.", "0,1,2,3,4,5", "09:00", "15:00", 30),
            ("dr. Bagas Pratama, Sp.A", "Poli Anak", "Spesialis Kesehatan Anak & Tumbuh Kembang", "Mendampingi pemantauan nutrisi, imunisasi, dan kesehatan anak dalam suasana ramah.", "0,1,2,3,4,5", "08:30", "13:30", 30),
            ("dr. Sekar Larasati, Sp.OG", "Poli Kandungan", "Spesialis Obstetri & Ginekologi", "Layanan konsultasi kehamilan, USG 4D, dan kesehatan reproduksi wanita.", "0,1,2,3,4,5", "10:00", "16:00", 30),
        ]
        conn.executemany(
            """INSERT INTO doctors (name, poli, specialty, bio, schedule_days, start_time, end_time, slot_minutes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            doctors
        )

        services = [
            ("LYN-01", "Konsultasi & Pemeriksaan Umum", "Poli Umum", 85000, 30, "Pemeriksaan fisik dasar, tekanan darah, dan konsultasi dokter umum."),
            ("LYN-02", "Cek Darah Lengkap & Gula Sewaktu", "Poli Umum", 145000, 20, "Pemeriksaan laboratorium diagnostik dasar dengan hasil digital."),
            ("LYN-03", "Scaling & Pembersihan Karang Gigi", "Poli Gigi", 250000, 45, "Pembersihan plak dan karang gigi menyeluruh dengan alat ultrasonik."),
            ("LYN-04", "Tambal Gigi Estetik Komposit", "Poli Gigi", 300000, 45, "Restorasi gigi berlubang sewarna gigi asli."),
            ("LYN-05", "Konsultasi Tumbuh Kembang & Imunisasi", "Poli Anak", 150000, 30, "Evaluasi berat badan, tinggi badan, dan jadwal imunisasi anak."),
            ("LYN-06", "Pemeriksaan Kehamilan & USG 4D", "Poli Kandungan", 320000, 30, "Pemantauan kondisi janin dan konsultasi kesehatan ibu hamil."),
        ]
        conn.executemany(
            "INSERT INTO services (code, name, poli, price, duration_minutes, description) VALUES (?, ?, ?, ?, ?, ?)",
            services
        )

        today = datetime.now().strftime("%Y-%m-%d")
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        budi_id = conn.execute("SELECT id FROM users WHERE email='budi@pasien.test'").fetchone()["id"]
        nadia_id = conn.execute("SELECT id FROM users WHERE email='nadia@pasien.test'").fetchone()["id"]
        doc_umum = conn.execute("SELECT id FROM doctors WHERE poli='Poli Umum'").fetchone()["id"]

        sample_res = [
            ("KH-2612-001", "U-001", nadia_id, "Nadia Putri", "081298765432", "Poli Umum", doc_umum, today, "09:00", "Demam ringan dan tenggorokan kering sejak kemarin", "DIPERIKSA", "Tekanan darah 115/75 mmHg", now_str),
            ("KH-2612-002", "U-002", budi_id, "Budi Santoso", "081234567890", "Poli Umum", doc_umum, today, "09:30", "Kontrol rutin tekanan darah dan cek kolesterol", "MENUNGGU", "", now_str),
        ]
        conn.executemany(
            """INSERT INTO reservations
               (booking_code, queue_number, user_id, patient_name, patient_phone, poli, doctor_id, reservation_date, slot_time, complaint, status, admin_note, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            sample_res
        )

        sample_rm = [
            (None, "Nadia Putri", "081298765432", "Poli Umum", "dr. Aruna Wijaya", today, "Demam ringan & nyeri telan", "Faringitis Akut Ringan (J02.9)", "Pemeriksaan fisik THT & edukasi hidrasi", "Paracetamol 500mg 3x1, Vitamin C 500mg 1x1", now_str)
        ]
        conn.executemany(
            """INSERT INTO medical_records
               (reservation_id, patient_name, patient_phone, poli, doctor_name, visit_date, complaint, diagnosis, treatment, prescription, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            sample_rm
        )
    conn.close()
    print("Seed Klinik Hijau lengkap selesai!")

if __name__ == "__main__":
    run_seed()
'''

# ==================== 3. app/main.py ====================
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

# --- AUTH ---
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
        user_data = {"id": user_id, "name": name, "email": email, "phone": phone, "role": "PATIENT"}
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
        "role": user["role"],
    }
    return JSONResponse({"token": create_token(user_data), "user": user_data})

# --- DOCTORS & JADWAL PRAKTIK ---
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
            """INSERT INTO doctors (name, poli, specialty, bio, schedule_days, start_time, end_time, slot_minutes)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                body["name"].strip(),
                body["poli"].strip(),
                body.get("specialty", "").strip(),
                body.get("bio", "").strip(),
                body.get("schedule_days", "0,1,2,3,4,5"),
                body.get("start_time", "08:00"),
                body.get("end_time", "14:00"),
                int(body.get("slot_minutes", 30)),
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
    with conn:
        conn.execute(
            """UPDATE doctors SET name=?, poli=?, specialty=?, bio=?, schedule_days=?, start_time=?, end_time=?, slot_minutes=?
               WHERE id=?""",
            (
                body["name"].strip(),
                body["poli"].strip(),
                body.get("specialty", "").strip(),
                body.get("bio", "").strip(),
                body.get("schedule_days", "0,1,2,3,4,5"),
                body.get("start_time", "08:00"),
                body.get("end_time", "14:00"),
                int(body.get("slot_minutes", 30)),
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

# --- DATA PASIEN & PENDAFTARAN PASIEN (ADMIN) ---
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

# --- LAYANAN & TARIF ---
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

# --- REKAM MEDIS ---
async def list_medical_records(request):
    user = get_current_user(request)
    if not user:
        return JSONResponse({"detail": "Silakan masuk."}, status_code=401)
    conn = get_db()
    if user["role"] == "ADMIN":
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
    if not user or user["role"] != "ADMIN":
        return JSONResponse({"detail": "Akses khusus Admin."}, status_code=403)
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

    allowed_days = [int(d) for d in doc["schedule_days"].split(",") if d.strip() != ""]
    if dt.weekday() not in allowed_days:
        conn.close()
        return JSONResponse({"slots": [], "note": "Dokter tidak praktik pada hari ini."})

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

            cur = conn.execute(
                """INSERT INTO reservations
                   (booking_code, queue_number, user_id, patient_name, patient_phone, poli, doctor_id, reservation_date, slot_time, complaint, status, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'MENUNGGU', ?)""",
                (booking_code, queue_number, target_user_id, patient_name, patient_phone, poli, doctor_id, reservation_date, slot_time, complaint, created_at)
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

    if user["role"] != "ADMIN" and existing["user_id"] != user["id"]:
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

# ==================== 4. frontend/index.html ====================
html_code = '''<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Klinik Hijau — Layanan Kesehatan & Sistem Resepsionis</title>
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
      max-width: 1260px;
      margin: 0 auto;
      padding: 16px 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
    }

    .brand {
      display: flex;
      align-items: baseline;
      gap: 12px;
      cursor: pointer;
    }

    .brand-title {
      font-family: 'Newsreader', serif;
      font-size: 26px;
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
      gap: 18px;
      flex-wrap: wrap;
    }

    .nav-links a {
      font-size: 13px;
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
      font-weight: 500;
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
      padding: 9px 18px;
      border-radius: 4px;
      font-size: 13.5px;
      font-weight: 500;
      cursor: pointer;
      border: 1px solid transparent;
      transition: all 0.18s ease;
      font-family: inherit;
      text-decoration: none;
    }

    .btn-primary { background: var(--pine); color: var(--paper); border-color: var(--pine); }
    .btn-primary:hover { background: var(--pine-light); }

    .btn-outline { background: transparent; border-color: var(--pine); color: var(--pine); }
    .btn-outline:hover { background: var(--moss-tint); }

    .btn-warm { background: var(--ochre); color: #fff; }
    .btn-warm:hover { opacity: 0.9; }

    .btn-ghost { background: var(--linen-dark); color: var(--ink); border-color: var(--rule); }
    .btn-ghost:hover { background: #E2DDD0; }

    .btn-danger { background: transparent; color: #9E2A22; border-color: #D8A8A4; }
    .btn-danger:hover { background: #F9EAE8; }

    .btn-sm { padding: 6px 12px; font-size: 12.5px; }

    .container { max-width: 1260px; margin: 0 auto; padding: 0 24px; }

    .kicker {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.12em;
      color: var(--ochre);
      margin-bottom: 10px;
      display: block;
    }

    .hero-split {
      display: grid;
      grid-template-columns: 1.3fr 0.9fr;
      border-bottom: 1px solid var(--rule-strong);
    }

    .hero-left {
      padding: 64px 44px 64px 0;
      border-right: 1px solid var(--rule);
    }

    .hero-left h1 {
      font-size: clamp(40px, 5vw, 64px);
      line-height: 1.04;
      color: var(--pine);
      margin-bottom: 22px;
    }

    .hero-left h1 em { font-style: italic; font-weight: 400; color: var(--ochre); }
    .hero-lead { font-size: 16px; color: var(--muted); max-width: 550px; margin-bottom: 32px; }

    .hero-facts {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      border-top: 1px solid var(--rule);
      padding-top: 20px;
      margin-top: 44px;
      gap: 18px;
    }

    .fact-label {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11px;
      text-transform: uppercase;
      color: var(--muted);
      margin-bottom: 4px;
    }

    .fact-val { font-family: 'Newsreader', serif; font-size: 21px; color: var(--pine); }

    .hero-right {
      padding: 52px 0 52px 40px;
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
      margin-bottom: 14px;
    }

    .board-row { padding: 14px 0; border-bottom: 1px solid var(--rule); }
    .board-row:last-child { border-bottom: none; }

    .split-section { padding: 72px 0; border-bottom: 1px solid var(--rule); }
    .split-layout { display: grid; grid-template-columns: 0.8fr 1.4fr; gap: 52px; align-items: start; }
    .sticky-intro { position: sticky; top: 92px; }
    .sticky-intro h2 { font-size: 38px; line-height: 1.1; color: var(--pine); margin-bottom: 14px; }

    .index-list { border-top: 1px solid var(--rule-strong); }
    .index-item {
      display: grid;
      grid-template-columns: 64px 1fr;
      gap: 16px;
      padding: 24px 0;
      border-bottom: 1px solid var(--rule);
    }
    .index-num { font-family: 'IBM Plex Mono', monospace; font-size: 13px; color: var(--ochre); padding-top: 4px; }
    .index-item h3 { font-size: 24px; color: var(--pine); margin-bottom: 6px; }
    .index-item p { font-size: 14.5px; color: var(--muted); }

    .doc-row {
      padding: 26px 0;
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
    .doc-row h3 { font-size: 27px; color: var(--pine); margin-bottom: 4px; }
    .doc-spec { font-size: 13.5px; font-weight: 500; color: var(--ink); margin-bottom: 8px; }

    .workspace { padding: 48px 0 80px; }
    .sheet { background: var(--paper); border: 1px solid var(--rule-strong); padding: 32px; margin-bottom: 24px; }

    .form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
    .form-grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 18px; }
    .form-group { display: flex; flex-direction: column; gap: 6px; margin-bottom: 16px; }

    label {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--pine);
    }

    input, select, textarea {
      width: 100%;
      padding: 10px 12px;
      border-radius: 3px;
      border: 1px solid var(--rule);
      background: var(--linen);
      font-family: inherit;
      font-size: 14px;
      color: var(--ink);
      outline: none;
      transition: border-color 0.15s, background 0.15s;
    }
    input:focus, select:focus, textarea:focus { border-color: var(--pine); background: #fff; }

    .slot-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(84px, 1fr)); gap: 8px; margin-top: 6px; }
    .slot-btn {
      padding: 8px 6px;
      border-radius: 3px;
      border: 1px solid var(--rule);
      background: var(--linen);
      font-family: 'IBM Plex Mono', monospace;
      font-size: 12.5px;
      cursor: pointer;
      text-align: center;
    }
    .slot-btn:hover:not(:disabled) { border-color: var(--pine); background: var(--moss-tint); }
    .slot-btn.selected { background: var(--pine); color: #fff; border-color: var(--pine); }
    .slot-btn:disabled { opacity: 0.35; cursor: not-allowed; text-decoration: line-through; }

    .queue-strip {
      background: var(--pine);
      color: var(--paper);
      padding: 26px 30px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 20px;
      margin-bottom: 24px;
    }
    .queue-box { border: 1px solid rgba(255,255,255,0.28); padding: 12px 18px; text-align: center; min-width: 115px; }
    .queue-box .num { font-family: 'IBM Plex Mono', monospace; font-size: 26px; font-weight: 600; margin-top: 4px; }

    .tag {
      display: inline-block;
      padding: 3px 8px;
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11px;
      font-weight: 600;
      border: 1px solid currentColor;
    }
    .tag-MENUNGGU { color: #8A530D; background: #FDF7EC; }
    .tag-DIPERIKSA { color: var(--pine); background: var(--moss-tint); }
    .tag-SELESAI { color: #1C5D41; background: #EAF4EF; }
    .tag-DIBATALKAN { color: #9E2A22; background: #FBECEB; }

    .table-wrap { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 13.5px; }
    th, td { text-align: left; padding: 12px 10px; border-bottom: 1px solid var(--rule); vertical-align: top; }
    th {
      font-family: 'IBM Plex Mono', monospace;
      font-size: 11px;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--muted);
      border-bottom: 1px solid var(--rule-strong);
      background: var(--linen);
    }

    .metric-strip {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      border: 1px solid var(--rule-strong);
      background: var(--paper);
      margin-bottom: 24px;
    }
    .metric-cell { padding: 20px; border-right: 1px solid var(--rule); }
    .metric-cell:last-child { border-right: none; }

    .admin-subnav {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 24px;
      padding-bottom: 14px;
      border-bottom: 1px solid var(--rule-strong);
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
      max-width: 480px;
      width: 100%;
      padding: 30px;
      border: 1px solid var(--rule-strong);
      max-height: 92vh;
      overflow-y: auto;
    }

    .slip-paper { background: #FFFDF8; border: 1px solid var(--rule-strong); padding: 24px; }
    .slip-row { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px solid var(--rule); font-size: 13.5px; gap: 12px; }
    .slip-row span:first-child { color: var(--muted); }
    .slip-row span:last-child { font-weight: 500; text-align: right; }

    .hidden { display: none !important; }
    .alert { padding: 12px 14px; font-size: 13px; margin-bottom: 16px; background: var(--moss-tint); border-left: 3px solid var(--pine); color: var(--pine); }

    footer { border-top: 1px solid var(--rule-strong); padding: 32px 0; margin-top: 64px; font-size: 13px; color: var(--muted); }

    @media (max-width: 920px) {
      .hero-split, .split-layout, .doc-row, .form-grid, .form-grid-3, .metric-strip { grid-template-columns: 1fr; }
      .hero-left { border-right: none; border-bottom: 1px solid var(--rule); padding: 40px 0; }
      .hero-right { padding: 36px 0; }
      .sticky-intro { position: static; }
      .metric-cell { border-right: none; border-bottom: 1px solid var(--rule); }
    }

    @media print {
      body * { visibility: hidden; }
      #receiptModal, #receiptModal * { visibility: visible; }
      #receiptModal { position: fixed; inset: 0; background: #fff; padding: 0; }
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

    <!-- Navigasi Atas Pasien / Publik -->
    <nav class="nav-links" id="publicNav">
      <a onclick="showView('home')" id="nav-home" class="active">Profil & Dokter</a>
      <a onclick="showView('services')" id="nav-services">Layanan & Tarif</a>
      <a onclick="goToBooking()" id="nav-booking">Buat Reservasi</a>
      <a onclick="goToPatientDash()" id="nav-patient">Antrean & Rekam Medis</a>
    </nav>

    <!-- Navigasi Atas Khusus Admin / Resepsionis (Terpisah) -->
    <nav class="nav-links hidden" id="adminTopNav">
      <a onclick="switchAdminSection('dashboard')" id="anav-dashboard" class="active">Dashboard</a>
      <a onclick="switchAdminSection('walkin')" id="anav-walkin">Pendaftaran Pasien</a>
      <a onclick="switchAdminSection('patients')" id="anav-patients">Data Pasien</a>
      <a onclick="switchAdminSection('doctors')" id="anav-doctors">Data Dokter & Jadwal</a>
      <a onclick="switchAdminSection('reservations')" id="anav-reservations">Reservasi & Antrean</a>
      <a onclick="switchAdminSection('records')" id="anav-records">Rekam Medis</a>
      <a onclick="switchAdminSection('services')" id="anav-services">Layanan</a>
      <a onclick="switchAdminSection('reports')" id="anav-reports">Laporan</a>
    </nav>

    <div class="nav-actions" id="authArea">
      <button class="btn btn-outline btn-sm" onclick="openAuthModal('login')">Masuk</button>
      <button class="btn btn-primary btn-sm" onclick="openAuthModal('register')">Daftar Pasien</button>
    </div>
  </div>
</header>

<!-- ==================== VIEW 1: BERANDA PUBLIK ==================== -->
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
            Seluruh pasien terdaftar yang sedang ditangani maupun menunggu giliran di tiap poli.
          </p>
          <div id="publicQueueList" style="max-height: 460px; overflow-y: auto; padding-right: 6px;">
            <div style="font-size:13px; color:var(--muted);">Memuat papan antrean...</div>
          </div>
        </div>

        <div style="margin-top:24px; padding-top:14px; border-top:1px solid var(--rule); font-size:12.5px; color:var(--muted);">
          Jl. Meranti Sehat No. 18, Samarinda • Reservasi menggunakan akun pasien terdaftar.
        </div>
      </div>
    </section>

    <section class="split-section">
      <div class="split-layout">
        <div class="sticky-intro">
          <span class="kicker">01 — Tentang & Fasilitas</span>
          <h2>Standar klinis dalam suasana yang memulihkan.</h2>
          <p style="font-size:14.5px; color:var(--muted);">
            Tata ruang Klinik Hijau meminimalkan kebisingan ruang tunggu konvensional dengan alur pendaftaran digital dan ruang konsultasi privat.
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

<!-- ==================== VIEW 1B: LAYANAN & TARIF PUBLIK ==================== -->
<main id="view-services" class="hidden">
  <section class="workspace">
    <div class="container">
      <span class="kicker">Daftar Tindakan & Estimasi Biaya</span>
      <h2 style="font-size:40px; color:var(--pine); margin-bottom:8px;">Layanan Medis Klinik Hijau</h2>
      <p style="color:var(--muted); margin-bottom:28px;">Transparansi jenis layanan pemeriksaan dan estimasi durasi di setiap poli.</p>

      <div class="sheet">
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Kode</th>
                <th>Poli</th>
                <th>Nama Layanan</th>
                <th>Durasi</th>
                <th>Tarif</th>
                <th>Keterangan</th>
              </tr>
            </thead>
            <tbody id="publicServicesBody"></tbody>
          </table>
        </div>
      </div>
    </div>
  </section>
</main>

<!-- ==================== VIEW 2: FORM RESERVASI PASIEN ==================== -->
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
              <select id="bookPoli" required onchange="onPoliChange('bookPoli', 'bookDoctor', 'bookDate', 'slotContainer', 'bookSlot')">
                <option value="">-- Pilih Poli --</option>
                <option value="Poli Umum">Poli Umum</option>
                <option value="Poli Gigi">Poli Gigi</option>
                <option value="Poli Anak">Poli Anak</option>
                <option value="Poli Kandungan">Poli Kandungan</option>
              </select>
            </div>
            <div class="form-group">
              <label>Dokter Pemeriksa *</label>
              <select id="bookDoctor" required onchange="loadSlotsGeneric('bookDoctor', 'bookDate', 'slotContainer', 'bookSlot')">
                <option value="">-- Pilih Poli Terlebih Dahulu --</option>
              </select>
            </div>
          </div>

          <div class="form-group">
            <label>Tanggal Kunjungan *</label>
            <input type="date" id="bookDate" required onchange="loadSlotsGeneric('bookDoctor', 'bookDate', 'slotContainer', 'bookSlot')" />
          </div>

          <div class="form-group">
            <label>Jam Konsultasi Tersedia *</label>
            <div id="slotContainer" class="slot-grid">
              <span style="font-size:13px; color:var(--muted); grid-column:1/-1;">Pilih dokter dan tanggal kunjungan untuk memuat jam tersedia.</span>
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

<!-- ==================== VIEW 3: DASHBOARD PASIEN ==================== -->
<main id="view-patient" class="hidden">
  <section class="workspace">
    <div class="container">
      <div style="display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:16px; margin-bottom:28px;">
        <div>
          <span class="kicker">Ruang Pasien</span>
          <h2 style="font-size:40px; color:var(--pine);">Antrean, Riwayat & Rekam Medis</h2>
        </div>
        <button class="btn btn-primary" onclick="showView('booking')">+ Tambah Reservasi</button>
      </div>

      <div id="patientQueueBanner"></div>

      <h3 class="serif" style="font-size:28px; color:var(--pine); margin-bottom:14px;">Daftar Reservasi Saya</h3>
      <div id="patientReservationsList" style="display:flex; flex-direction:column; gap:16px; margin-bottom:40px;"></div>

      <h3 class="serif" style="font-size:28px; color:var(--pine); margin-bottom:14px;">Catatan Rekam Medis Saya</h3>
      <div class="sheet">
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Tanggal</th>
                <th>Poli & Dokter</th>
                <th>Keluhan</th>
                <th>Diagnosis</th>
                <th>Tindakan & Resep</th>
              </tr>
            </thead>
            <tbody id="patientRecordsBody"></tbody>
          </table>
        </div>
      </div>
    </div>
  </section>
</main>

<!-- ==================== VIEW 4: WORKSPACE ADMIN / RESEPSIONIS ==================== -->
<main id="view-admin" class="hidden">
  <section class="workspace">
    <div class="container">

      <!-- SECTION A: DASHBOARD RINGKASAN -->
      <div id="admin-sec-dashboard">
        <div style="margin-bottom:22px;">
          <span class="kicker">Ringkasan Operasional Resepsionis</span>
          <h2 style="font-size:38px; color:var(--pine);">Dashboard Klinik Hijau</h2>
        </div>

        <div class="metric-strip" id="adminDashMetrics"></div>

        <div class="sheet">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:16px;">
            <h3 class="serif" style="font-size:26px; color:var(--pine);">Antrean Aktif Terbaru</h3>
            <button class="btn btn-outline btn-sm" onclick="switchAdminSection('walkin')">+ Pendaftaran Pasien Baru</button>
          </div>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Antrean</th>
                  <th>Tanggal & Jam</th>
                  <th>Pasien</th>
                  <th>Poli & Dokter</th>
                  <th>Status</th>
                  <th>Aksi Cepat</th>
                </tr>
              </thead>
              <tbody id="adminDashRecentBody"></tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- SECTION B: PENDAFTARAN PASIEN (WALK-IN / ONSITE) -->
      <div id="admin-sec-walkin" class="hidden">
        <div style="margin-bottom:22px;">
          <span class="kicker">Loket Resepsionis</span>
          <h2 style="font-size:38px; color:var(--pine);">Pendaftaran Pasien & Antrean Baru</h2>
        </div>

        <div class="sheet" style="max-width:860px;">
          <form id="walkinForm" onsubmit="submitWalkin(event)">
            <div class="form-grid">
              <div class="form-group">
                <label>Nama Lengkap Pasien *</label>
                <input type="text" id="wkName" required placeholder="Nama pasien" />
              </div>
              <div class="form-group">
                <label>Nomor HP / WhatsApp *</label>
                <input type="tel" id="wkPhone" required placeholder="0812xxxxxxxx" />
              </div>
            </div>

            <div class="form-grid">
              <div class="form-group">
                <label>NIK (Opsional)</label>
                <input type="text" id="wkNik" placeholder="16 digit NIK" />
              </div>
              <div class="form-group">
                <label>Alamat Domisili</label>
                <input type="text" id="wkAddress" placeholder="Alamat lengkap" />
              </div>
            </div>

            <div class="form-grid-3">
              <div class="form-group">
                <label>Poli Tujuan *</label>
                <select id="wkPoli" required onchange="onPoliChange('wkPoli', 'wkDoctor', 'wkDate', 'wkSlotContainer', 'wkSlot')">
                  <option value="">-- Pilih Poli --</option>
                  <option value="Poli Umum">Poli Umum</option>
                  <option value="Poli Gigi">Poli Gigi</option>
                  <option value="Poli Anak">Poli Anak</option>
                  <option value="Poli Kandungan">Poli Kandungan</option>
                </select>
              </div>
              <div class="form-group">
                <label>Dokter *</label>
                <select id="wkDoctor" required onchange="loadSlotsGeneric('wkDoctor', 'wkDate', 'wkSlotContainer', 'wkSlot')">
                  <option value="">-- Pilih Poli --</option>
                </select>
              </div>
              <div class="form-group">
                <label>Tanggal Periksa *</label>
                <input type="date" id="wkDate" required onchange="loadSlotsGeneric('wkDoctor', 'wkDate', 'wkSlotContainer', 'wkSlot')" />
              </div>
            </div>

            <div class="form-group">
              <label>Pilih Jam Slot *</label>
              <div id="wkSlotContainer" class="slot-grid">
                <span style="font-size:13px; color:var(--muted); grid-column:1/-1;">Pilih poli, dokter, dan tanggal untuk melihat jam kosong.</span>
              </div>
              <input type="hidden" id="wkSlot" required />
            </div>

            <div class="form-group">
              <label>Keluhan Pasien *</label>
              <textarea id="wkComplaint" rows="2" required placeholder="Keluhan utama pasien..."></textarea>
            </div>

            <button type="submit" class="btn btn-primary">Simpan Data Pasien & Terbitkan Antrean</button>
          </form>
        </div>
      </div>

      <!-- SECTION C: DATA PASIEN -->
      <div id="admin-sec-patients" class="hidden">
        <div style="display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:12px; margin-bottom:22px;">
          <div>
            <span class="kicker">Master Data</span>
            <h2 style="font-size:38px; color:var(--pine);">Direktori Data Pasien</h2>
          </div>
          <button class="btn btn-primary btn-sm" onclick="switchAdminSection('walkin')">+ Tambah Pasien</button>
        </div>

        <div class="sheet">
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Nama Pasien</th>
                  <th>NIK</th>
                  <th>No. HP & Email</th>
                  <th>Alamat</th>
                  <th>Kunjungan</th>
                  <th>Aksi</th>
                </tr>
              </thead>
              <tbody id="adminPatientsBody"></tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- SECTION D: DATA DOKTER & JADWAL PRAKTIK -->
      <div id="admin-sec-doctors" class="hidden">
        <div style="margin-bottom:22px;">
          <span class="kicker">Tenaga Medis & Shift</span>
          <h2 style="font-size:38px; color:var(--pine);">Data Dokter & Jadwal Praktik</h2>
        </div>

        <div class="sheet">
          <h3 class="serif" style="font-size:24px; color:var(--pine); margin-bottom:14px;">Tambah Dokter / Jadwal Baru</h3>
          <form onsubmit="submitNewDoctor(event)">
            <div class="form-grid-3">
              <div class="form-group">
                <label>Nama & Gelar Dokter *</label>
                <input type="text" id="docNewName" required placeholder="dr. Nama Dokter, Sp.PD" />
              </div>
              <div class="form-group">
                <label>Poli *</label>
                <select id="docNewPoli" required>
                  <option value="Poli Umum">Poli Umum</option>
                  <option value="Poli Gigi">Poli Gigi</option>
                  <option value="Poli Anak">Poli Anak</option>
                  <option value="Poli Kandungan">Poli Kandungan</option>
                </select>
              </div>
              <div class="form-group">
                <label>Spesialisasi *</label>
                <input type="text" id="docNewSpec" required placeholder="Spesialis Penyakit Dalam" />
              </div>
            </div>
            <div class="form-grid-3">
              <div class="form-group">
                <label>Jam Mulai *</label>
                <input type="time" id="docNewStart" value="08:00" required />
              </div>
              <div class="form-group">
                <label>Jam Selesai *</label>
                <input type="time" id="docNewEnd" value="14:00" required />
              </div>
              <div class="form-group">
                <label>Durasi per Pasien (Menit)</label>
                <input type="number" id="docNewSlot" value="30" min="10" max="60" required />
              </div>
            </div>
            <div class="form-group">
              <label>Profil Singkat</label>
              <input type="text" id="docNewBio" placeholder="Pengalaman dan fokus layanan klinis..." />
            </div>
            <button type="submit" class="btn btn-primary btn-sm">Simpan Dokter & Jadwal</button>
          </form>
        </div>

        <div class="sheet">
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Dokter</th>
                  <th>Poli</th>
                  <th>Spesialisasi</th>
                  <th>Jadwal Praktik</th>
                  <th>Slot</th>
                  <th>Aksi</th>
                </tr>
              </thead>
              <tbody id="adminDoctorsBody"></tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- SECTION E: RESERVASI & ANTREAN HARI INI -->
      <div id="admin-sec-reservations" class="hidden">
        <div style="margin-bottom:22px;">
          <span class="kicker">Kendali Ruang Periksa</span>
          <h2 style="font-size:38px; color:var(--pine);">Reservasi & Antrean Pasien</h2>
        </div>

        <div class="sheet">
          <div style="display:flex; gap:14px; flex-wrap:wrap; align-items:flex-end; margin-bottom:20px;">
            <div style="min-width:180px;">
              <label>Filter Tanggal</label>
              <input type="date" id="adminDateFilter" onchange="loadAdminReservations()" />
            </div>
            <div style="min-width:180px;">
              <label>Filter Poli</label>
              <select id="adminPoliFilter" onchange="loadAdminReservations()">
                <option value="">Semua Poli</option>
                <option value="Poli Umum">Poli Umum</option>
                <option value="Poli Gigi">Poli Gigi</option>
                <option value="Poli Anak">Poli Anak</option>
                <option value="Poli Kandungan">Poli Kandungan</option>
              </select>
            </div>
            <button class="btn btn-outline btn-sm" onclick="setTodayAdminFilter()">Antrean Hari Ini</button>
            <button class="btn btn-ghost btn-sm" onclick="resetAdminFilter()">Semua Tanggal</button>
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

      <!-- SECTION F: REKAM MEDIS -->
      <div id="admin-sec-records" class="hidden">
        <div style="margin-bottom:22px;">
          <span class="kicker">Electronic Medical Record (EMR)</span>
          <h2 style="font-size:38px; color:var(--pine);">Rekam Medis Pasien</h2>
        </div>

        <div class="sheet">
          <h3 class="serif" style="font-size:24px; color:var(--pine); margin-bottom:14px;">Input Catatan Pemeriksaan Baru</h3>
          <form onsubmit="submitMedicalRecord(event)">
            <div class="form-grid-3">
              <div class="form-group">
                <label>Nama Pasien *</label>
                <input type="text" id="rmPatientName" required placeholder="Nama pasien" />
              </div>
              <div class="form-group">
                <label>No. HP Pasien</label>
                <input type="text" id="rmPatientPhone" placeholder="0812xxxxxxxx" />
              </div>
              <div class="form-group">
                <label>Tanggal Periksa *</label>
                <input type="date" id="rmVisitDate" required />
              </div>
            </div>
            <div class="form-grid">
              <div class="form-group">
                <label>Poli *</label>
                <select id="rmPoli" required>
                  <option value="Poli Umum">Poli Umum</option>
                  <option value="Poli Gigi">Poli Gigi</option>
                  <option value="Poli Anak">Poli Anak</option>
                  <option value="Poli Kandungan">Poli Kandungan</option>
                </select>
              </div>
              <div class="form-group">
                <label>Dokter Pemeriksa *</label>
                <input type="text" id="rmDoctorName" required placeholder="dr. Aruna Wijaya" />
              </div>
            </div>
            <div class="form-grid">
              <div class="form-group">
                <label>Keluhan & Anamnesis *</label>
                <input type="text" id="rmComplaint" required placeholder="Keluhan pasien saat datang" />
              </div>
              <div class="form-group">
                <label>Diagnosis Medis *</label>
                <input type="text" id="rmDiagnosis" required placeholder="Contoh: ISPA / Faringitis Akut" />
              </div>
            </div>
            <div class="form-grid">
              <div class="form-group">
                <label>Tindakan Medis *</label>
                <input type="text" id="rmTreatment" required placeholder="Pemeriksaan fisik, edukasi, tindakan..." />
              </div>
              <div class="form-group">
                <label>Resep Obat</label>
                <input type="text" id="rmPrescription" placeholder="Paracetamol 500mg 3x1, dll." />
              </div>
            </div>
            <button type="submit" class="btn btn-primary btn-sm">Simpan Rekam Medis</button>
          </form>
        </div>

        <div class="sheet">
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Tanggal</th>
                  <th>Pasien</th>
                  <th>Poli & Dokter</th>
                  <th>Keluhan</th>
                  <th>Diagnosis</th>
                  <th>Tindakan & Resep</th>
                  <th>Aksi</th>
                </tr>
              </thead>
              <tbody id="adminRecordsBody"></tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- SECTION G: LAYANAN & TARIF -->
      <div id="admin-sec-services" class="hidden">
        <div style="margin-bottom:22px;">
          <span class="kicker">Katalog Tindakan Klinis</span>
          <h2 style="font-size:38px; color:var(--pine);">Manajemen Layanan & Tarif</h2>
        </div>

        <div class="sheet">
          <form onsubmit="submitNewService(event)">
            <div class="form-grid-3">
              <div class="form-group">
                <label>Kode Layanan *</label>
                <input type="text" id="srvCode" required placeholder="LYN-07" />
              </div>
              <div class="form-group">
                <label>Nama Layanan *</label>
                <input type="text" id="srvName" required placeholder="Pemeriksaan EKG" />
              </div>
              <div class="form-group">
                <label>Poli *</label>
                <select id="srvPoli" required>
                  <option value="Poli Umum">Poli Umum</option>
                  <option value="Poli Gigi">Poli Gigi</option>
                  <option value="Poli Anak">Poli Anak</option>
                  <option value="Poli Kandungan">Poli Kandungan</option>
                </select>
              </div>
            </div>
            <div class="form-grid-3">
              <div class="form-group">
                <label>Tarif (Rp) *</label>
                <input type="number" id="srvPrice" required placeholder="150000" />
              </div>
              <div class="form-group">
                <label>Durasi (Menit)</label>
                <input type="number" id="srvDuration" value="30" required />
              </div>
              <div class="form-group">
                <label>Deskripsi Singkat</label>
                <input type="text" id="srvDesc" placeholder="Keterangan layanan..." />
              </div>
            </div>
            <button type="submit" class="btn btn-primary btn-sm">Tambah Layanan</button>
          </form>
        </div>

        <div class="sheet">
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Kode</th>
                  <th>Poli</th>
                  <th>Layanan</th>
                  <th>Durasi</th>
                  <th>Tarif</th>
                  <th>Keterangan</th>
                  <th>Aksi</th>
                </tr>
              </thead>
              <tbody id="adminServicesBody"></tbody>
            </table>
          </div>
        </div>
      </div>

      <!-- SECTION H: LAPORAN BULANAN -->
      <div id="admin-sec-reports" class="hidden">
        <div style="margin-bottom:22px;">
          <span class="kicker">Evaluasi & Rekapitulasi</span>
          <h2 style="font-size:38px; color:var(--pine);">Laporan Kunjungan Bulanan</h2>
        </div>

        <div class="sheet">
          <div style="display:flex; justify-content:space-between; align-items:flex-end; flex-wrap:wrap; gap:16px; margin-bottom:24px;">
            <div>
              <label>Periode Bulan</label>
              <input type="month" id="reportMonth" onchange="loadMonthlyReport()" />
            </div>
            <button class="btn btn-outline btn-sm" onclick="window.print()">Cetak Laporan</button>
          </div>

          <div class="metric-strip" id="reportSummaryCards"></div>

          <h3 class="serif" style="font-size:24px; color:var(--pine); margin-bottom:12px;">Rekapitulasi per Poli</h3>
          <div class="table-wrap" style="margin-bottom:28px;">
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

          <h3 class="serif" style="font-size:24px; color:var(--pine); margin-bottom:12px;">Rincian Kunjungan Pasien</h3>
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

<!-- ==================== MODAL LOGIN / REGISTER ==================== -->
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

<!-- ==================== MODAL STRUK RESERVASI ==================== -->
<div class="modal-backdrop" id="receiptModal">
  <div class="modal-box">
    <div class="slip-paper" id="receiptContent"></div>
    <div class="no-print" style="display:flex; gap:10px; margin-top:18px;">
      <button class="btn btn-primary" style="flex:1;" onclick="window.print()">Cetak Struk</button>
      <button class="btn btn-outline" style="flex:1;" onclick="closeReceiptAndGoDash()">Selesai</button>
    </div>
  </div>
</div>

<!-- ==================== MODAL EDIT RESERVASI ==================== -->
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
    services: [],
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

  function formatRupiah(num) {
    return 'Rp ' + Number(num || 0).toLocaleString('id-ID');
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
    if (state.user?.role === 'ADMIN') {
      showView('admin');
      switchAdminSection('dashboard');
    } else {
      showView('home');
    }
  }

  function updateNavbar() {
    const authArea = document.getElementById('authArea');
    const publicNav = document.getElementById('publicNav');
    const adminTopNav = document.getElementById('adminTopNav');
    const brandSub = document.getElementById('brandSub');

    if (state.user && state.user.role === 'ADMIN') {
      publicNav.classList.add('hidden');
      adminTopNav.classList.remove('hidden');
      brandSub.textContent = 'Resepsionis & Admin';
      authArea.innerHTML = `
        <span class="mono" style="font-size:11.5px; color:var(--pine);">${state.user.name}</span>
        <button class="btn btn-ghost btn-sm" onclick="logout()">Keluar</button>
      `;
    } else if (state.user) {
      publicNav.classList.remove('hidden');
      adminTopNav.classList.add('hidden');
      brandSub.textContent = 'Samarinda • Est. 2018';
      authArea.innerHTML = `
        <span style="font-size:13px; color:var(--pine); font-weight:500;">${state.user.name}</span>
        <button class="btn btn-ghost btn-sm" onclick="logout()">Keluar</button>
      `;
    } else {
      publicNav.classList.remove('hidden');
      adminTopNav.classList.add('hidden');
      brandSub.textContent = 'Samarinda • Est. 2018';
      authArea.innerHTML = `
        <button class="btn btn-outline btn-sm" onclick="openAuthModal('login')">Masuk</button>
        <button class="btn btn-primary btn-sm" onclick="openAuthModal('register')">Daftar Pasien</button>
      `;
    }
  }

  function showView(view) {
    ['home', 'services', 'booking', 'patient', 'admin'].forEach(v => {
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
    } else if (view === 'services') {
      loadPublicServices();
    } else if (view === 'booking') {
      document.getElementById('bookName').value = state.user?.name || '';
      document.getElementById('bookPhone').value = state.user?.phone || '';
      if (!document.getElementById('bookDate').value) {
        document.getElementById('bookDate').value = todayStr();
      }
    } else if (view === 'patient') {
      loadPatientDashboard();
    } else if (view === 'admin') {
      switchAdminSection('dashboard');
    }
  }

  function switchAdminSection(sec) {
    const sections = ['dashboard', 'walkin', 'patients', 'doctors', 'reservations', 'records', 'services', 'reports'];
    sections.forEach(s => {
      document.getElementById(`admin-sec-${s}`).classList.add('hidden');
      const nav = document.getElementById(`anav-${s}`);
      if (nav) nav.classList.remove('active');
    });
    document.getElementById(`admin-sec-${sec}`).classList.remove('hidden');
    const activeNav = document.getElementById(`anav-${sec}`);
    if (activeNav) activeNav.classList.add('active');

    if (sec === 'dashboard') loadAdminDashboard();
    else if (sec === 'walkin') {
      if (!document.getElementById('wkDate').value) document.getElementById('wkDate').value = todayStr();
    } else if (sec === 'patients') loadAdminPatients();
    else if (sec === 'doctors') loadAdminDoctors();
    else if (sec === 'reservations') loadAdminReservations();
    else if (sec === 'records') {
      document.getElementById('rmVisitDate').value = todayStr();
      loadAdminMedicalRecords();
    } else if (sec === 'services') loadAdminServices();
    else if (sec === 'reports') {
      document.getElementById('reportMonth').value = todayStr().slice(0, 7);
      loadMonthlyReport();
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
      openAuthModal('login', 'Masuk ke akun pasien untuk melihat nomor antrean dan rekam medis Anda.');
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

  function closeModal(id) { document.getElementById(id).classList.remove('open'); }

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

  // --- PUBLIK & DOKTER ---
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

  async function loadPublicServices() {
    const list = await api('/api/services');
    document.getElementById('publicServicesBody').innerHTML = list.map(s => `
      <tr>
        <td class="mono">${s.code}</td>
        <td><strong>${s.poli}</strong></td>
        <td>${s.name}</td>
        <td class="mono">${s.duration_minutes} mnt</td>
        <td class="mono" style="font-weight:600; color:var(--pine);">${formatRupiah(s.price)}</td>
        <td style="color:var(--muted);">${s.description}</td>
      </tr>
    `).join('');
  }

  function quickBook(poli, doctorId) {
    goToBooking();
    if (state.user) {
      document.getElementById('bookPoli').value = poli;
      onPoliChange('bookPoli', 'bookDoctor', 'bookDate', 'slotContainer', 'bookSlot');
      document.getElementById('bookDoctor').value = doctorId;
      loadSlotsGeneric('bookDoctor', 'bookDate', 'slotContainer', 'bookSlot');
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
          badgesHtml = poliItems.map(item => `
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-top:8px; padding-top:8px; border-top:1px dashed var(--rule);">
              <span class="mono" style="font-size:12px; font-weight:600; color:var(--pine);">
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
    } catch (e) {}
  }

  function onPoliChange(poliId, docId, dateId, slotContainerId, hiddenSlotId) {
    const poli = document.getElementById(poliId).value;
    const docSel = document.getElementById(docId);
    const filtered = state.doctors.filter(d => d.poli === poli);
    docSel.innerHTML = filtered.length
      ? filtered.map(d => `<option value="${d.id}">${d.name} (${d.start_time} - ${d.end_time})</option>`).join('')
      : `<option value="">-- Pilih Poli Terlebih Dahulu --</option>`;
    loadSlotsGeneric(docId, dateId, slotContainerId, hiddenSlotId);
  }

  async function loadSlotsGeneric(docId, dateId, slotContainerId, hiddenSlotId) {
    const doctorId = document.getElementById(docId).value;
    const dateVal = document.getElementById(dateId).value;
    const container = document.getElementById(slotContainerId);
    document.getElementById(hiddenSlotId).value = '';

    if (!doctorId || !dateVal) return;
    container.innerHTML = `<span style="font-size:13px; color:var(--muted);">Memeriksa ketersediaan jam...</span>`;

    try {
      const data = await api(`/api/slots?doctor_id=${doctorId}&date=${dateVal}`);
      if (!data.slots || data.slots.length === 0) {
        container.innerHTML = `<span style="font-size:13px; color:#9E2A22; grid-column:1/-1;">${data.note || 'Tidak ada slot tersedia.'}</span>`;
        return;
      }
      container.innerHTML = data.slots.map(s => `
        <button type="button" class="slot-btn" ${s.available ? '' : 'disabled'} onclick="selectSlotGeneric(this, '${s.time}', '${slotContainerId}', '${hiddenSlotId}')">
          ${s.time}
        </button>
      `).join('');
    } catch (err) {
      container.innerHTML = `<span style="font-size:13px; color:#9E2A22;">${err.message}</span>`;
    }
  }

  function selectSlotGeneric(btn, timeStr, containerId, hiddenId) {
    document.querySelectorAll(`#${containerId} .slot-btn`).forEach(b => b.classList.remove('selected'));
    btn.classList.add('selected');
    document.getElementById(hiddenId).value = timeStr;
  }

  async function submitBooking(e) {
    e.preventDefault();
    const slotTime = document.getElementById('bookSlot').value;
    if (!slotTime) return alert('Pilih salah satu jam konsultasi yang tersedia.');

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
        <div class="mono" style="font-size:11px; color:var(--muted); text-align:right;">${r.booking_code}</div>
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
    `;
    document.getElementById('receiptModal').classList.add('open');
  }

  function closeReceiptAndGoDash() {
    closeModal('receiptModal');
    if (state.user?.role === 'ADMIN') {
      switchAdminSection('reservations');
    } else {
      showView('patient');
    }
  }

  // --- DASHBOARD PASIEN ---
  async function loadPatientDashboard() {
    const [list, records] = await Promise.all([
      api('/api/reservations'),
      api('/api/medical-records')
    ]);
    state.cachedReservations = list;

    const active = list.find(r => r.status === 'MENUNGGU' || r.status === 'DIPERIKSA');
    const banner = document.getElementById('patientQueueBanner');

    if (active) {
      const servingInfo = active.currently_serving
        ? `Pasien sebelumnya (${active.currently_serving.queue_number} — ${active.currently_serving.patient_name}) sedang diperiksa`
        : 'Belum ada pasien di dalam ruang periksa saat ini';

      banner.innerHTML = `
        <div class="queue-strip">
          <div>
            <div class="mono" style="font-size:11px; text-transform:uppercase; opacity:0.8;">Pemantauan Ruang Periksa • ${active.poli}</div>
            <h3 class="serif" style="font-size:28px; margin:4px 0;">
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
    container.innerHTML = list.length === 0
      ? `<div class="sheet"><p style="color:var(--muted);">Belum ada data reservasi.</p></div>`
      : list.map(r => `
        <div class="sheet" style="padding:22px 26px; margin-bottom:0;">
          <div style="display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:14px;">
            <div>
              <span class="tag tag-${r.status}">${r.status}</span>
              <span class="mono" style="font-size:12px; color:var(--muted); margin-left:10px;">${r.booking_code} • ANTREAN ${r.queue_number}</span>
              <h3 class="serif" style="font-size:26px; color:var(--pine); margin-top:6px;">${r.poli} — ${r.doctor_name}</h3>
              <p style="font-size:14px; color:var(--muted);">
                Pasien: <strong>${r.patient_name}</strong> (${r.patient_phone}) • Jadwal: <strong>${r.reservation_date}, ${r.slot_time}</strong>
              </p>
              <p style="font-size:14px; margin-top:4px;">Keluhan: "${r.complaint}"</p>
              ${r.admin_note ? `<div class="alert" style="margin-top:8px; margin-bottom:0;">Catatan Klinik: ${r.admin_note}</div>` : ''}
            </div>
            <div style="display:flex; gap:8px; flex-wrap:wrap;">
              <button class="btn btn-outline btn-sm" onclick='showReceiptModal(${JSON.stringify(r)})'>Struk</button>
              ${(r.status === 'MENUNGGU' || r.status === 'DIPERIKSA') ? `<button class="btn btn-ghost btn-sm" onclick="openEditModal(${r.id}, false)">Edit</button>` : ''}
              <button class="btn btn-danger btn-sm" onclick="removeReservation(${r.id})">Hapus</button>
            </div>
          </div>
        </div>
      `).join('');

    document.getElementById('patientRecordsBody').innerHTML = records.length === 0
      ? `<tr><td colspan="5" style="color:var(--muted);">Belum ada catatan rekam medis.</td></tr>`
      : records.map(rec => `
        <tr>
          <td class="mono">${rec.visit_date}</td>
          <td><strong>${rec.poli}</strong><div style="font-size:12.5px;">${rec.doctor_name}</div></td>
          <td>${rec.complaint}</td>
          <td><strong>${rec.diagnosis}</strong></td>
          <td>${rec.treatment}<div style="font-size:12.5px; color:var(--ochre); margin-top:2px;">Resep: ${rec.prescription || '-'}</div></td>
        </tr>
      `).join('');
  }

  // --- ADMIN MODULES ---
  async function loadAdminDashboard() {
    const [reservations, patients, doctors] = await Promise.all([
      api('/api/reservations'),
      api('/api/patients'),
      api('/api/doctors')
    ]);
    state.cachedReservations = reservations;

    const waiting = reservations.filter(r => r.status === 'MENUNGGU').length;
    const serving = reservations.filter(r => r.status === 'DIPERIKSA').length;

    document.getElementById('adminDashMetrics').innerHTML = `
      <div class="metric-cell"><div class="fact-label">Antrean Menunggu</div><div class="fact-val" style="font-size:32px; color:var(--ochre);">${waiting}</div></div>
      <div class="metric-cell"><div class="fact-label">Sedang Diperiksa</div><div class="fact-val" style="font-size:32px; color:var(--pine);">${serving}</div></div>
      <div class="metric-cell"><div class="fact-label">Total Pasien Terdaftar</div><div class="fact-val" style="font-size:32px;">${patients.length}</div></div>
      <div class="metric-cell"><div class="fact-label">Dokter Praktik</div><div class="fact-val" style="font-size:32px;">${doctors.length}</div></div>
    `;

    const activeList = reservations.filter(r => r.status === 'MENUNGGU' || r.status === 'DIPERIKSA');
    document.getElementById('adminDashRecentBody').innerHTML = activeList.length === 0
      ? `<tr><td colspan="6" style="text-align:center; color:var(--muted);">Tidak ada antrean aktif saat ini.</td></tr>`
      : activeList.map(r => `
        <tr>
          <td><strong class="mono">${r.queue_number}</strong></td>
          <td>${r.reservation_date} <span class="mono">(${r.slot_time})</span></td>
          <td><strong>${r.patient_name}</strong><div style="font-size:12px; color:var(--muted);">${r.patient_phone}</div></td>
          <td>${r.poli} — ${r.doctor_name}</td>
          <td><span class="tag tag-${r.status}">${r.status}</span></td>
          <td>
            ${r.status === 'MENUNGGU' ? `<button class="btn btn-primary btn-sm" onclick="quickStatus(${r.id}, 'DIPERIKSA')">Panggil</button>` : ''}
            ${r.status === 'DIPERIKSA' ? `<button class="btn btn-warm btn-sm" onclick="quickStatus(${r.id}, 'SELESAI')">Selesai</button>` : ''}
          </td>
        </tr>
      `).join('');
  }

  async function submitWalkin(e) {
    e.preventDefault();
    const slotTime = document.getElementById('wkSlot').value;
    if (!slotTime) return alert('Pilih slot jam terlebih dahulu.');

    try {
      const patient = await api('/api/patients', {
        method: 'POST',
        body: JSON.stringify({
          name: document.getElementById('wkName').value,
          phone: document.getElementById('wkPhone').value,
          nik: document.getElementById('wkNik').value,
          address: document.getElementById('wkAddress').value,
        })
      });

      const created = await api('/api/reservations', {
        method: 'POST',
        body: JSON.stringify({
          user_id: patient.id,
          patient_name: patient.name,
          patient_phone: patient.phone,
          poli: document.getElementById('wkPoli').value,
          doctor_id: Number(document.getElementById('wkDoctor').value),
          reservation_date: document.getElementById('wkDate').value,
          slot_time: slotTime,
          complaint: document.getElementById('wkComplaint').value
        })
      });

      document.getElementById('walkinForm').reset();
      showReceiptModal(created);
    } catch (err) {
      alert(err.message);
    }
  }

  async function loadAdminPatients() {
    const rows = await api('/api/patients');
    document.getElementById('adminPatientsBody').innerHTML = rows.length === 0
      ? `<tr><td colspan="7" style="color:var(--muted);">Belum ada data pasien.</td></tr>`
      : rows.map(p => `
        <tr>
          <td class="mono">#${p.id}</td>
          <td><strong>${p.name}</strong></td>
          <td class="mono">${p.nik || '-'}</td>
          <td>${p.phone}<div style="font-size:12px; color:var(--muted);">${p.email}</div></td>
          <td>${p.address || '-'}</td>
          <td class="mono">${p.total_visits}x</td>
          <td><button class="btn btn-danger btn-sm" onclick="deletePatient(${p.id})">Hapus</button></td>
        </tr>
      `).join('');
  }

  async function deletePatient(id) {
    if (!confirm('Hapus data pasien ini beserta riwayat reservasinya?')) return;
    await api(`/api/patients/${id}`, { method: 'DELETE' });
    loadAdminPatients();
  }

  async function loadAdminDoctors() {
    const docs = await api('/api/doctors');
    state.doctors = docs;
    document.getElementById('adminDoctorsBody').innerHTML = docs.map(d => `
      <tr>
        <td><strong>${d.name}</strong><div style="font-size:12px; color:var(--muted);">${d.bio}</div></td>
        <td><span class="tag tag-DIPERIKSA">${d.poli}</span></td>
        <td>${d.specialty}</td>
        <td class="mono">Senin–Sabtu (${d.start_time} – ${d.end_time})</td>
        <td class="mono">${d.slot_minutes} mnt</td>
        <td><button class="btn btn-danger btn-sm" onclick="deleteDoctor(${d.id})">Hapus</button></td>
      </tr>
    `).join('');
  }

  async function submitNewDoctor(e) {
    e.preventDefault();
    await api('/api/doctors', {
      method: 'POST',
      body: JSON.stringify({
        name: document.getElementById('docNewName').value,
        poli: document.getElementById('docNewPoli').value,
        specialty: document.getElementById('docNewSpec').value,
        start_time: document.getElementById('docNewStart').value,
        end_time: document.getElementById('docNewEnd').value,
        slot_minutes: Number(document.getElementById('docNewSlot').value),
        bio: document.getElementById('docNewBio').value,
      })
    });
    e.target.reset();
    loadAdminDoctors();
    loadDoctors();
  }

  async function deleteDoctor(id) {
    if (!confirm('Hapus dokter ini dari daftar praktik?')) return;
    await api(`/api/doctors/${id}`, { method: 'DELETE' });
    loadAdminDoctors();
    loadDoctors();
  }

  function setTodayAdminFilter() {
    document.getElementById('adminDateFilter').value = todayStr();
    loadAdminReservations();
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
      tbody.innerHTML = `<tr><td colspan="7" style="text-align:center; color:var(--muted);">Belum ada data reservasi untuk filter ini.</td></tr>`;
      return;
    }

    tbody.innerHTML = rows.map(r => `
      <tr>
        <td><strong class="mono">${r.queue_number}</strong><div class="mono" style="font-size:11px; color:var(--muted);">${r.booking_code}</div></td>
        <td>${r.reservation_date}<div class="mono" style="font-size:12px; color:var(--muted);">${r.slot_time}</div></td>
        <td><strong>${r.patient_name}</strong><div style="font-size:12.5px; color:var(--muted);">${r.patient_phone}</div></td>
        <td><div style="font-weight:600; color:var(--pine);">${r.poli}</div><div style="font-size:12.5px;">${r.doctor_name}</div></td>
        <td style="max-width:210px; font-size:13.5px;">${r.complaint}</td>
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
    await api(`/api/reservations/${id}`, {
      method: 'PUT',
      body: JSON.stringify({ status: newStatus })
    });
    loadAdminReservations();
    loadAdminDashboard();
  }

  async function loadAdminMedicalRecords() {
    const rows = await api('/api/medical-records');
    document.getElementById('adminRecordsBody').innerHTML = rows.length === 0
      ? `<tr><td colspan="7" style="color:var(--muted);">Belum ada rekam medis tercatat.</td></tr>`
      : rows.map(rec => `
        <tr>
          <td class="mono">${rec.visit_date}</td>
          <td><strong>${rec.patient_name}</strong><div style="font-size:12px; color:var(--muted);">${rec.patient_phone}</div></td>
          <td>${rec.poli}<div style="font-size:12px;">${rec.doctor_name}</div></td>
          <td>${rec.complaint}</td>
          <td><strong>${rec.diagnosis}</strong></td>
          <td>${rec.treatment}<div style="font-size:12px; color:var(--ochre);">Resep: ${rec.prescription || '-'}</div></td>
          <td><button class="btn btn-danger btn-sm" onclick="deleteMedicalRecord(${rec.id})">Hapus</button></td>
        </tr>
      `).join('');
  }

  async function submitMedicalRecord(e) {
    e.preventDefault();
    await api('/api/medical-records', {
      method: 'POST',
      body: JSON.stringify({
        patient_name: document.getElementById('rmPatientName').value,
        patient_phone: document.getElementById('rmPatientPhone').value,
        visit_date: document.getElementById('rmVisitDate').value,
        poli: document.getElementById('rmPoli').value,
        doctor_name: document.getElementById('rmDoctorName').value,
        complaint: document.getElementById('rmComplaint').value,
        diagnosis: document.getElementById('rmDiagnosis').value,
        treatment: document.getElementById('rmTreatment').value,
        prescription: document.getElementById('rmPrescription').value,
      })
    });
    e.target.reset();
    document.getElementById('rmVisitDate').value = todayStr();
    loadAdminMedicalRecords();
  }

  async function deleteMedicalRecord(id) {
    if (!confirm('Hapus catatan rekam medis ini?')) return;
    await api(`/api/medical-records/${id}`, { method: 'DELETE' });
    loadAdminMedicalRecords();
  }

  async function loadAdminServices() {
    const rows = await api('/api/services');
    document.getElementById('adminServicesBody').innerHTML = rows.map(s => `
      <tr>
        <td class="mono">${s.code}</td>
        <td><strong>${s.poli}</strong></td>
        <td>${s.name}</td>
        <td class="mono">${s.duration_minutes} mnt</td>
        <td class="mono" style="font-weight:600; color:var(--pine);">${formatRupiah(s.price)}</td>
        <td>${s.description}</td>
        <td><button class="btn btn-danger btn-sm" onclick="deleteService(${s.id})">Hapus</button></td>
      </tr>
    `).join('');
  }

  async function submitNewService(e) {
    e.preventDefault();
    try {
      await api('/api/services', {
        method: 'POST',
        body: JSON.stringify({
          code: document.getElementById('srvCode').value,
          name: document.getElementById('srvName').value,
          poli: document.getElementById('srvPoli').value,
          price: Number(document.getElementById('srvPrice').value),
          duration_minutes: Number(document.getElementById('srvDuration').value),
          description: document.getElementById('srvDesc').value,
        })
      });
      e.target.reset();
      loadAdminServices();
    } catch (err) {
      alert(err.message);
    }
  }

  async function deleteService(id) {
    if (!confirm('Hapus layanan ini?')) return;
    await api(`/api/services/${id}`, { method: 'DELETE' });
    loadAdminServices();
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
    await api(`/api/reservations/${id}`, { method: 'DELETE' });
    if (state.user?.role === 'ADMIN') {
      loadAdminReservations();
      loadAdminDashboard();
    } else {
      loadPatientDashboard();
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

(APP_DIR / "database.py").write_text(database_code, encoding="utf-8")
(APP_DIR / "seed.py").write_text(seed_code, encoding="utf-8")
(APP_DIR / "main.py").write_text(main_code, encoding="utf-8")
(FRONTEND_DIR / "index.html").write_text(html_code, encoding="utf-8")

print("Semua modul Klinik Hijau berhasil dilengkapi!")