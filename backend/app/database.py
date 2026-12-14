import sqlite3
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
            role TEXT NOT NULL CHECK(role IN ('PATIENT', 'DOCTOR', 'ADMIN'))
        );

        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            name TEXT NOT NULL,
            poli TEXT NOT NULL,
            specialty TEXT NOT NULL,
            bio TEXT NOT NULL,
            schedule_days TEXT NOT NULL DEFAULT '0,1,2,3,4,5',
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            slot_minutes INTEGER NOT NULL DEFAULT 30,
            off_dates TEXT DEFAULT '',
            rating_avg REAL DEFAULT 5.0,
            rating_count INTEGER DEFAULT 1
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
                CHECK(status IN ('MENUNGGU', 'DIKONFIRMASI', 'HADIR', 'DIPERIKSA', 'SELESAI', 'TIDAK_HADIR', 'DIBATALKAN')),
            payment_status TEXT NOT NULL DEFAULT 'BELUM_BAYAR',
            fee_amount INTEGER NOT NULL DEFAULT 85000,
            admin_note TEXT DEFAULT '',
            doctor_note TEXT DEFAULT '',
            rating_score INTEGER DEFAULT 0,
            rating_review TEXT DEFAULT '',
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
        WHERE status NOT IN ('DIBATALKAN', 'TIDAK_HADIR');
        """)
    conn.close()
