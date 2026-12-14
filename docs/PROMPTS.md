# Log Penggunaan AI (Prompt)

> Catatan: isi/ubah bagian ini dengan prompt asli yang kamu pakai. Di bawah ini ringkasan alur kerja pembuatan proyek ini.

| # | Tahap | Prompt (ringkas) | Hasil | Revisi manusia |
|---|---|---|---|---|
| 1 | Spesifikasi | "Aku disuruh membuat sistem reservasi klinik, tantangan apa saja yang kudapat?" | 4 tantangan inti: anti double booking, slot generator, state machine status, RBAC | Memilih semua tantangan + hari libur + rate limit login |
| 2 | PRD | Minta PRD sebelum kode (spec-driven) | `docs/PRD.md`, `database/schema.sql` | Isi nama/NIM, tinjau aturan bisnis BR-01..08 |
| 3 | Backend | Implementasi sesuai PRD | `backend/app/*` | Stack diubah dari FastAPI ke Starlette karena FastAPI tidak terpasang di lingkungan |
| 4 | Tes | Tulis tes integrasi untuk tiap aturan bisnis + tes konkurensi | `backend/tests/test_api.py` (23 tes) | Memperbaiki 2 tes yang salah asumsi (batas 3 reservasi) |
| 5 | Review | Tinjau kode untuk keamanan | `docs/CODE_REVIEW_LOG.md` | — |
