# PRD: API Reservasi Klinik

Mata Kuliah Vibe Coding · Tugas Individu · Versi 1.0 · 13 Desember 2026

## 1. Informasi Proyek

| Item | Isi |
|---|---|
| Nama proyek | Klinik Reservasi API |
| Penyusun (nama, NIM) | [isi nama dan NIM] |
| Repository | https://github.com/ulfiyahhuriyah-lgtm/klinik-kesehatan |
| Fokus tantangan | Anti double booking, generator slot otomatis, state machine status, RBAC |

## 2. Ringkasan

Backend API untuk reservasi klinik. Pasien melihat dokter dan slot kosong, memesan, membatalkan, atau menjadwal ulang. Admin mengelola dokter, jadwal praktik, hari libur, dan status kunjungan. Masalah utama yang diselesaikan: jadwal tidak boleh bentrok walau banyak pasien memesan bersamaan, dan setiap reservasi hanya bisa berpindah status lewat jalur yang sah.

## 3. Tujuan Terukur

1. Dua permintaan bersamaan ke slot yang sama menghasilkan tepat satu reservasi (diuji dengan 12 thread).
2. Slot dihitung otomatis dari jadwal praktik dokter, dengan pengecualian hari libur, slot yang sudah dipesan, dan waktu yang sudah lewat.
3. Transisi status di luar aturan selalu ditolak dengan status code yang tepat.
4. Pasien tidak dapat membaca atau mengubah reservasi pasien lain.
5. Semua endpoint terdokumentasi di `docs/API-CONTRACT.md` dan lulus tes otomatis.

## 4. Pengguna dan Peran

| Peran | Hak akses |
|---|---|
| PATIENT | Daftar, login, lihat dokter dan slot, buat, lihat, batalkan, dan jadwal ulang reservasi miliknya |
| ADMIN | Semua hal pasien pada seluruh reservasi, kelola dokter, jadwal, dan hari libur, ubah status (konfirmasi, selesai, tidak hadir) |

## 5. Ruang Lingkup

Dikerjakan: autentikasi, dokter, jadwal praktik, generator slot, hari libur, reservasi, jadwal ulang, riwayat status, halaman web sederhana.

Tidak dikerjakan: pembayaran, notifikasi, rekam medis, antrean realtime, multi-klinik.

## 6. Technology Stack

| Komponen | Pilihan | Alasan |
|---|---|---|
| Backend | Python 3.13 + Starlette | Ringan, dasar yang sama dengan FastAPI, tersedia di lingkungan pengerjaan |
| Database | SQLite (relasional) | Mendukung transaksi dan partial unique index untuk anti double booking |
| Autentikasi | JWT (PyJWT) + scrypt | Hash password bawaan standar library |
| Format API | HTTP/JSON | Ketentuan tugas |
| Alat uji | pytest + Postman | Tes otomatis dan manual |
| AI assistant | Claude | Pembuat draf awal, seluruh hasil direview |

## 7. Kebutuhan Fungsional

Setiap FR memiliki kriteria penerimaan yang dapat dicek.

**FR-01 Registrasi dan login.** Pasien mendaftar dengan nama, email, password (minimal 8 karakter). Login menghasilkan token JWT.
Penerimaan: email ganda 409; kredensial salah 401 dengan pesan generik yang sama untuk email tidak dikenal; lima kali gagal beruntun 429.

**FR-02 Melihat dokter dan slot.** Daftar dokter, detail beserta jadwal, dan slot per tanggal.
Penerimaan: dokter tidak ada 404; tanggal tidak valid 422; slot hari tanpa jadwal atau hari libur kosong.

**FR-03 Membuat reservasi.** Pasien memilih dokter dan slot.
Penerimaan: sukses 201 status `BOOKED`; slot di luar jadwal 400; slot sudah lewat 400; slot sudah terisi 409.

**FR-04 Melihat reservasi.** Pasien melihat miliknya, admin melihat semua dengan filter.
Penerimaan: reservasi pasien lain 403; tanpa token 401.

**FR-05 Membatalkan reservasi.** Pasien maksimal sampai 2 jam sebelum jadwal, admin kapan saja selama status aktif.
Penerimaan: terlalu mepet 400; status sudah final 400; milik orang lain 403; slot kembali tersedia.

**FR-06 Mengubah status (admin).** Konfirmasi, selesai, tidak hadir.
Penerimaan: transisi tidak sah 400; selesai atau tidak hadir sebelum jam slot 400; pasien 403.

**FR-07 Jadwal ulang.** Pindah ke slot lain pada dokter yang sama, maksimal satu kali.
Penerimaan: kedua kalinya 400; mengikuti semua aturan slot dan pembatalan; status kembali `BOOKED`.

**FR-08 Kelola dokter, jadwal, hari libur (admin).**
Penerimaan: jadwal yang tumpang tindih untuk dokter dan hari yang sama 409; pasien 403.

## 8. Business Rule

| ID | Aturan |
|---|---|
| BR-01 | Slot hanya valid jika berada pada grid jadwal praktik dokter (kelipatan durasi sejak jam mulai). |
| BR-02 | Waktu memakai zona WITA (UTC+8). Slot yang sudah lewat tidak dapat dipesan. |
| BR-03 | Satu slot dokter hanya boleh punya satu reservasi aktif (`BOOKED` atau `CONFIRMED`). |
| BR-04 | Satu pasien maksimal 3 reservasi aktif. |
| BR-05 | Satu pasien tidak boleh punya dua reservasi aktif yang waktunya beririsan. |
| BR-06 | Pasien hanya boleh membatalkan atau menjadwal ulang paling lambat 2 jam sebelum slot. |
| BR-07 | Jadwal ulang maksimal 1 kali per reservasi. |
| BR-08 | Hari libur menghapus seluruh slot pada tanggal itu. |

### State machine status

```
BOOKED ──confirm──> CONFIRMED ──complete──> COMPLETED
   │                    │  └────no-show───> NO_SHOW
   └──cancel──> CANCELLED <──cancel──┘
```

`COMPLETED`, `NO_SHOW`, dan `CANCELLED` bersifat final. `COMPLETED` dan `NO_SHOW` hanya boleh setelah jam mulai slot. Setiap perubahan dicatat di tabel `status_log`.

## 9. Model Data

| Tabel | Kolom utama | Relasi |
|---|---|---|
| users | id, name, email (unik), password_hash, role | |
| doctors | id, name, specialty, active | |
| schedules | id, doctor_id, weekday, start_time, end_time, slot_minutes | N:1 doctors |
| holidays | date (PK), description | |
| reservations | id, user_id, doctor_id, slot_start, slot_end, status, complaint, reschedule_count | N:1 users, N:1 doctors |
| status_log | id, reservation_id, from_status, to_status, actor_id, note | N:1 reservations |

Pengaman anti double booking di level database: partial unique index `(doctor_id, slot_start) WHERE status IN ('BOOKED','CONFIRMED')`. Skema lengkap: `database/schema.sql`.

## 10. Rancangan Endpoint

Ringkasan di bawah, detail request dan response di `docs/API-CONTRACT.md`.

| Method | Endpoint | Fungsi | Login |
|---|---|---|---|
| POST | /api/auth/register | Daftar pasien | Tidak |
| POST | /api/auth/login | Login | Tidak |
| GET | /api/auth/me | Profil | Ya |
| GET | /api/doctors | Daftar dokter | Tidak |
| GET | /api/doctors/{id} | Detail dan jadwal | Tidak |
| GET | /api/doctors/{id}/slots?date= | Slot per tanggal | Tidak |
| POST | /api/doctors | Tambah dokter | Admin |
| POST | /api/doctors/{id}/schedules | Tambah jadwal | Admin |
| POST | /api/holidays | Tambah hari libur | Admin |
| POST | /api/reservations | Buat reservasi | Ya |
| GET | /api/reservations | Daftar reservasi | Ya |
| GET | /api/reservations/{id} | Detail dan riwayat | Ya |
| POST | /api/reservations/{id}/cancel | Batalkan | Ya |
| POST | /api/reservations/{id}/reschedule | Jadwal ulang | Ya |
| PATCH | /api/reservations/{id}/status | Ubah status | Admin |

## 11. Rencana Pengujian

Seluruh skenario ada di `backend/tests/test_api.py` (otomatis) dan `api-test/` (Postman).

| ID | Skenario | Hasil diharapkan |
|---|---|---|
| T-01 | Login valid | 200 + token |
| T-02 | Password salah / email tidak dikenal | 401, pesan sama |
| T-03 | Lima kali gagal login | 429 |
| T-04 | Slot hari praktik, hari tanpa jadwal, hari libur | 6 slot, 0, 0 |
| T-05 | Pesan slot valid | 201, slot tidak tersedia lagi |
| T-06 | Pesan slot terisi | 409 |
| T-07 | Slot di luar grid atau sudah lewat | 400 |
| T-08 | Reservasi aktif ke-4 | 400 |
| T-09 | Waktu beririsan beda dokter | 409 |
| T-10 | Batal milik sendiri, milik orang lain, terlalu mepet, dua kali | 200, 403, 400, 400 |
| T-11 | Transisi status sah dan tidak sah | 200 / 400 / 403 |
| T-12 | Jadwal ulang pertama dan kedua | 200, 400 |
| T-13 | RBAC: tanpa token, pasien akses admin, pasien lihat milik lain | 401, 403, 403 |
| T-14 | 12 permintaan bersamaan ke satu slot | tepat 1x 201, sisanya 409 |

## 12. Rencana Penggunaan AI

Alur: Requirement → Prompt → Output AI → Review manusia → Testing → Iterasi.

| No | Pekerjaan | Context ke AI | Hasil review |
|---|---|---|---|
| 1 | Skema database | PRD bagian 8 dan 9 | Lihat CODE_REVIEW_LOG |
| 2 | Generator slot | BR-01, BR-02, BR-08 | Diuji T-04 |
| 3 | Reservasi dan state machine | BR-03 sampai BR-07 | Diuji T-05 sampai T-14 |
| 4 | Autentikasi dan RBAC | FR-01, peran | Diuji T-01 sampai T-03, T-13 |

Prompt penting disimpan di `docs/PROMPTS.md`.

## 13. Definition of Done

Kriteria penerimaan terpenuhi, tes lulus termasuk kasus gagal, kode AI sudah direview dan dicatat di Code Review Log, API Contract dan README terbarui.

## 14. Risiko

| Risiko | Penanganan |
|---|---|
| Race condition pada booking | Transaksi `BEGIN IMMEDIATE` + unique index + tes 12 thread |
| Kesalahan zona waktu | Satu zona (WITA) dan satu modul `clock` |
| Scope creep | Fitur di luar bagian 5 tidak dikerjakan |

