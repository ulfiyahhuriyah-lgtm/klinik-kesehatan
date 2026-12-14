import hashlib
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
            ("dr. Aruna Wijaya", "aruna@klinik.test", "081211112222", "6472010505880003", "Bontang / Samarinda", hash_password("Dokter#12345"), "DOCTOR"),
            ("drg. Kalista Maharani, Sp.KG", "kalista@klinik.test", "081211113333", "6472010909900004", "Bontang / Samarinda", hash_password("Dokter#12345"), "DOCTOR"),
            ("Budi Santoso", "budi@pasien.test", "081234567890", "6472021405950002", "Jl. Pramuka No. 12", hash_password("Pasien#12345"), "PATIENT"),
            ("Nadia Putri", "nadia@pasien.test", "081298765432", "6472032208980004", "Jl. AW Syahranie No. 45", hash_password("Pasien#12345"), "PATIENT"),
        ]
        conn.executemany(
            "INSERT INTO users (name, email, phone, nik, address, password_hash, role) VALUES (?, ?, ?, ?, ?, ?, ?)",
            users
        )

        aruna_uid = conn.execute("SELECT id FROM users WHERE email='aruna@klinik.test'").fetchone()["id"]
        kalista_uid = conn.execute("SELECT id FROM users WHERE email='kalista@klinik.test'").fetchone()["id"]

        doctors = [
            (aruna_uid, "dr. Aruna Wijaya", "Poli Umum", "Dokter Umum & Kesehatan Preventif", "Berpengalaman 9 tahun menangani pemeriksaan kesehatan menyeluruh dengan pendekatan holistik.", "0,1,2,3,4,5,6", "08:00", "16:00", 30, "", 4.9, 12),
            (kalista_uid, "drg. Kalista Maharani, Sp.KG", "Poli Gigi", "Spesialis Konservasi Gigi Estetik", "Fokus pada perawatan gigi tanpa rasa cemas, restorasi estetik, dan kesehatan gusi.", "0,1,2,3,4,5,6", "09:00", "16:00", 30, "", 4.8, 9),
            (None, "dr. Bagas Pratama, Sp.A", "Poli Anak", "Spesialis Kesehatan Anak & Tumbuh Kembang", "Mendampingi pemantauan nutrisi, imunisasi, dan kesehatan anak dalam suasana ramah.", "0,1,2,3,4,5,6", "08:30", "15:30", 30, "", 4.9, 15),
            (None, "dr. Sekar Larasati, Sp.OG", "Poli Kandungan", "Spesialis Obstetri & Ginekologi", "Layanan konsultasi kehamilan, USG 4D, dan kesehatan reproduksi wanita.", "0,1,2,3,4,5,6", "10:00", "17:00", 30, "", 5.0, 18),
        ]
        conn.executemany(
            """INSERT INTO doctors (user_id, name, poli, specialty, bio, schedule_days, start_time, end_time, slot_minutes, off_dates, rating_avg, rating_count)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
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
            ("KH-2612-001", "U-001", nadia_id, "Nadia Putri", "081298765432", "Poli Umum", doc_umum, today, "09:00", "Demam ringan dan tenggorokan kering sejak kemarin", "DIPERIKSA", "LUNAS", 85000, "Pasien sudah di ruang periksa", "", 0, "", now_str),
            ("KH-2612-002", "U-002", budi_id, "Budi Santoso", "081234567890", "Poli Umum", doc_umum, today, "09:30", "Kontrol rutin tekanan darah dan cek kolesterol", "DIKONFIRMASI", "BELUM_BAYAR", 85000, "", "", 0, "", now_str),
        ]
        conn.executemany(
            """INSERT INTO reservations
               (booking_code, queue_number, user_id, patient_name, patient_phone, poli, doctor_id, reservation_date, slot_time, complaint, status, payment_status, fee_amount, admin_note, doctor_note, rating_score, rating_review, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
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
    print("Seed Sistem Klinik Hijau Lengkap selesai!")

if __name__ == "__main__":
    run_seed()
