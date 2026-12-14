# API Contract — Klinik Reservasi

Base URL: `http://localhost:8000` · Format: JSON · Zona waktu: **WITA (UTC+8)**, waktu ditulis `YYYY-MM-DDTHH:MM` tanpa offset.
Autentikasi: header `Authorization: Bearer <token>` (JWT dari `/api/auth/login`, berlaku 8 jam).

## Format error (seragam)
```json
{ "error": { "code": "SLOT_TAKEN", "message": "Slot sudah dipesan pasien lain", "details": [] } }
```
`details` hanya ada pada error 422 (`[{ "field": "email", "message": "..." }]`).

| Status | Arti |
|---|---|
| 200 / 201 | Berhasil / dibuat |
| 400 | Melanggar aturan bisnis (lihat kode error) |
| 401 | Token tidak ada/invalid, atau login salah |
| 403 | Peran tidak diizinkan, atau mengakses reservasi milik orang lain |
| 404 | Sumber daya tidak ada |
| 409 | Konflik (slot terpakai, email terdaftar, jadwal beririsan, waktu pasien bentrok) |
| 422 | Input tidak valid |
| 429 | Terlalu banyak percobaan login (5 gagal / 5 menit per email) |
| 500 | Kesalahan server (pesan generik, detail hanya di log) |

## Ringkasan endpoint
| Method | Path | Akses | Keterangan |
|---|---|---|---|
| POST | /api/auth/register | publik | Daftar (selalu role PATIENT) |
| POST | /api/auth/login | publik | Dapatkan token |
| GET | /api/auth/me | login | Profil pengguna |
| GET | /api/doctors | login | Daftar dokter + jadwal |
| GET | /api/doctors/{id} | login | Detail dokter |
| GET | /api/doctors/{id}/slots?date=YYYY-MM-DD | login | Slot hasil generator + ketersediaan |
| POST | /api/doctors | ADMIN | Tambah dokter |
| POST | /api/doctors/{id}/schedules | ADMIN | Tambah jadwal mingguan |
| POST | /api/holidays | ADMIN | Tambah hari libur (slot hari itu hilang) |
| POST | /api/reservations | PATIENT | Buat reservasi |
| GET | /api/reservations[?status=] | login | Pasien: milik sendiri; Admin: semua |
| GET | /api/reservations/{id} | pemilik/ADMIN | Detail + riwayat status |
| POST | /api/reservations/{id}/cancel | pemilik/ADMIN | Batalkan |
| POST | /api/reservations/{id}/reschedule | pemilik (PATIENT) | Pindah slot (maks 1x) |
| PATCH | /api/reservations/{id}/status | ADMIN | Ubah status |
| GET | /api/health | publik | Cek server |

## Detail

### POST /api/auth/register
Body: `{ "name": "Budi", "email": "budi@x.com", "password": "min8karakter" }` → **201** `{ "id", "name", "email", "role": "PATIENT" }`
Error: 409 `EMAIL_TAKEN`, 422 `VALIDATION_ERROR`. Field `role` pada body diabaikan.

### POST /api/auth/login
Body: `{ "email", "password" }` → **200** `{ "token": "...", "user": { "id", "name", "email", "role" } }`
Error: 401 `INVALID_CREDENTIALS` (pesan sama untuk email tak dikenal maupun password salah), 429 `TOO_MANY_ATTEMPTS`.

### GET /api/doctors/{id}/slots?date=2026-12-14
→ **200**
```json
{ "doctor_id": 1, "date": "2026-12-14",
  "slots": [ { "start": "2026-12-14T09:00", "end": "2026-12-14T09:30", "available": true } ] }
```
`available=false` bila sudah dipesan atau sudah lewat. Hari tanpa jadwal / hari libur → `slots: []`. Error: 404 `DOCTOR_NOT_FOUND`, 422 `INVALID_DATE`.

### POST /api/doctors/{id}/schedules (ADMIN)
Body: `{ "weekday": 0, "start_time": "09:00", "end_time": "12:00", "slot_minutes": 30 }` (`weekday` 0 = Senin … 6 = Minggu)
→ **201**. Error: 409 `SCHEDULE_OVERLAP`, 422 (jam mulai ≥ jam selesai, format bukan HH:MM).

### POST /api/holidays (ADMIN)
Body: `{ "date": "2026-12-25", "description": "Natal" }` → **201**. Error: 409 `HOLIDAY_EXISTS`.

### POST /api/reservations (PATIENT)
Body: `{ "doctor_id": 1, "slot_start": "2026-12-14T09:00", "complaint": "Demam" }` → **201**
```json
{ "id": 1, "doctor": {"id":1,"name":"dr. Andi Wijaya","specialty":"Umum"},
  "patient": {"id":2,"name":"Budi Pasien"}, "slot_start": "2026-12-14T09:00",
  "slot_end": "2026-12-14T09:30", "status": "BOOKED", "complaint": null,
  "reschedule_count": 0, "created_at": "...", "updated_at": "..." }
```
| Status | Kode | Sebab |
|---|---|---|
| 400 | SLOT_NOT_IN_SCHEDULE | Bukan slot di jadwal dokter / hari libur |
| 400 | SLOT_IN_PAST | Slot sudah lewat |
| 400 | MAX_ACTIVE_REACHED | Sudah ada 3 reservasi aktif |
| 409 | SLOT_TAKEN | Slot dipesan pasien lain (aman terhadap permintaan serentak) |
| 409 | PATIENT_TIME_CONFLICT | Pasien punya reservasi aktif yang jamnya beririsan |
| 404 | DOCTOR_NOT_FOUND | |

### GET /api/reservations/{id}
Sama seperti objek di atas ditambah `"history": [ { "from_status", "to_status", "actor_id", "note", "created_at" } ]`.
Pasien lain → 403 `FORBIDDEN`; tidak ada → 404 `RESERVATION_NOT_FOUND`.

### POST /api/reservations/{id}/cancel
Tanpa body. Pasien hanya ≥ 2 jam sebelum slot (400 `CANCEL_TOO_LATE`); admin selalu boleh. Status final → 400 `INVALID_TRANSITION`.

### POST /api/reservations/{id}/reschedule (PATIENT)
Body: `{ "slot_start": "2026-12-14T10:00" }` — dokter sama; status kembali `BOOKED`.
Error: 400 `RESCHEDULE_LIMIT`, `CANCEL_TOO_LATE`, `SAME_SLOT`, `SLOT_IN_PAST`, `SLOT_NOT_IN_SCHEDULE`; 409 `SLOT_TAKEN`, `PATIENT_TIME_CONFLICT`; 403 bukan pemilik.

### PATCH /api/reservations/{id}/status (ADMIN)
Body: `{ "status": "CONFIRMED" }` — nilai: `CONFIRMED | COMPLETED | NO_SHOW | CANCELLED`.

```
BOOKED ──► CONFIRMED ──► COMPLETED
  │            ├────────► NO_SHOW
  └──► CANCELLED ◄───────┘
```
Transisi lain → 400 `INVALID_TRANSITION`. `COMPLETED`/`NO_SHOW` sebelum jam slot dimulai → 400 `TOO_EARLY`.
