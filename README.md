# Klinik Reservasi

Sistem reservasi klinik (backend REST API + frontend sederhana). Tugas individu mata kuliah Vibe Coding.
**Nama / NIM:** [isi nama dan NIM]

## Tantangan yang diselesaikan
1. **Anti double booking** — transaksi `BEGIN IMMEDIATE` + unique index parsial `(doctor_id, slot_start) WHERE status IN ('BOOKED','CONFIRMED')`. Teruji: 12 permintaan serentak → tepat 1 sukses.
2. **Slot generator otomatis** — slot dihitung dari jadwal mingguan dokter (+ hari libur), bukan disimpan manual.
3. **State machine status** — `BOOKED → CONFIRMED → COMPLETED/NO_SHOW`, `CANCELLED`; transisi ilegal ditolak; ada riwayat audit.
4. **RBAC** — PATIENT vs ADMIN, cek kepemilikan reservasi.
5. Tambahan: hari libur, batas 2 jam untuk batal/jadwal ulang, jadwal ulang maks 1x, maks 3 reservasi aktif, rate limit login.

## Stack & alasan
Python 3.13 · **Starlette** (inti FastAPI) · SQLite (`sqlite3`) · PyJWT · scrypt (hashlib) · pydantic · pytest.
FastAPI sendiri tidak dipakai karena tidak terpasang di lingkungan pembuatan (tanpa akses internet). Pindah ke FastAPI mudah: logika bisnis ada di `services.py` dan `slots.py`, terpisah dari routing.

## Menjalankan
```bash
cd backend
pip install -r requirements.txt
export JWT_SECRET="isi-dengan-string-acak-panjang"   # wajib di luar lokal
python -m app.seed                                     # data demo (idempoten)
python -m uvicorn app.main:app --port 8000
```
Buka http://localhost:8000 (frontend). Akun demo:
- Admin: `admin@klinik.test` / `Admin#12345`
- Pasien: `budi@pasien.test` / `Pasien#12345`

Ganti password demo sebelum dipakai di luar lokal.

## Tes
```bash
cd backend && python -m pytest tests -q     # 23 tes
```
Postman: impor `api-test/klinik-reservasi.postman_collection.json`, set variabel `slotDate` ke tanggal hari Senin mendatang, jalankan folder berurutan.

## Struktur
```
docs/ PRD.md API-CONTRACT.md CODE_REVIEW_LOG.md PROMPTS.md
backend/app/ main.py services.py slots.py security.py db.py clock.py errors.py seed.py
backend/tests/test_api.py
database/schema.sql   frontend/index.html   api-test/
```
Zona waktu klinik tetap WITA (UTC+8). Variabel env: `JWT_SECRET`, `CLINIC_DB` (path database).
