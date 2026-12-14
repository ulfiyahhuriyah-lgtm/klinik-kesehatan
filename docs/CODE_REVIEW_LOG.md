# Code Review Log

Review atas kode yang dihasilkan AI (checklist: keamanan, ownership, error generik, user enumeration, hash password, query terparameter, secret di env, konkurensi). Temuan dari proses build/tes nyata.

| # | Temuan | Lokasi | Dampak | Tindakan | Status |
|---|---|---|---|---|---|
| 1 | AI memakai `Starlette(on_startup=[...])` (API lama, sudah dihapus di Starlette 1.x) → server gagal start dengan `TypeError` | `app/main.py` | Aplikasi tidak jalan | Diganti dengan `lifespan` | **Diperbaiki** |
| 2 | Tes pertama gagal 2 dari 23: pasien uji sudah memegang 3 reservasi aktif dari tes sebelumnya, sehingga aturan BR-04 (maks 3) menolak pemesanan berikutnya. Kode benar, asumsi tes yang salah | `tests/test_api.py` | Tes memberi hasil palsu-gagal; menunjukkan tes saling bergantung | Pakai pasien khusus (`dina`) agar tes terisolasi | **Diperbaiki** |
| 3 | Pembatasan login memakai kunci **email** dan disimpan di memori proses. Penyerang bisa sengaja mengunci akun orang lain (DoS akun), dan batas tidak dibagi antar-worker bila dijalankan multi-proses | `app/security.py` | Akun korban terkunci 5 menit; batas lemah di multi-worker | Dicatat sebagai batasan. Untuk produksi: kunci `email+IP`, simpan di Redis/DB | **Belum (diterima untuk tugas)** |
| 4 | `JWT_SECRET` punya nilai bawaan untuk dev. Jika lupa di-set di server sungguhan, token bisa dipalsukan | `app/security.py` | Bypass autentikasi bila dipakai di produksi | Wajib set `JWT_SECRET` (ada di README); sebaiknya gagal start jika kosong di produksi | **Belum (didokumentasikan)** |
| 5 | `POST /auth/register` membalas 409 untuk email yang sudah ada → pihak luar bisa mengecek email terdaftar (user enumeration) | `app/main.py` | Kebocoran informasi ringan | Trade-off UX; login sudah memakai pesan generik + hash palsu untuk menyamakan waktu | **Diterima** |
| 6 | `GET /api/reservations` (admin) tanpa pagination | `app/main.py` | Respons membesar bila data banyak | Tambahkan `limit/offset` | **Belum** |

Pemeriksaan yang lolos: semua query memakai parameter `?` (tanpa string concatenation SQL); password di-hash scrypt + salt; pesan 500 generik; frontend memakai `textContent`/escape untuk data dari server; pendaftaran tidak bisa memilih role; ownership reservasi dicek di setiap endpoint; double booking dicegah transaksi `BEGIN IMMEDIATE` + unique index parsial (tes 12 permintaan serentak → tepat 1 sukses).

> Tambahkan temuan dari review pribadimu sendiri sebelum dikumpulkan.
