-- Skema Klinik Reservasi (SQLite)

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('PATIENT', 'ADMIN')),
    created_at    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS doctors (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT NOT NULL,
    specialty TEXT NOT NULL,
    active    INTEGER NOT NULL DEFAULT 1
);

-- Jadwal praktik mingguan. weekday: 0 = Senin ... 6 = Minggu
CREATE TABLE IF NOT EXISTS schedules (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    doctor_id    INTEGER NOT NULL REFERENCES doctors(id),
    weekday      INTEGER NOT NULL CHECK (weekday BETWEEN 0 AND 6),
    start_time   TEXT NOT NULL,  -- HH:MM
    end_time     TEXT NOT NULL,  -- HH:MM
    slot_minutes INTEGER NOT NULL CHECK (slot_minutes BETWEEN 5 AND 120),
    UNIQUE (doctor_id, weekday, start_time)
);

CREATE TABLE IF NOT EXISTS holidays (
    date        TEXT PRIMARY KEY,  -- YYYY-MM-DD
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS reservations (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id          INTEGER NOT NULL REFERENCES users(id),
    doctor_id        INTEGER NOT NULL REFERENCES doctors(id),
    slot_start       TEXT NOT NULL,  -- YYYY-MM-DDTHH:MM (WITA)
    slot_end         TEXT NOT NULL,
    status           TEXT NOT NULL CHECK (status IN
                     ('BOOKED', 'CONFIRMED', 'COMPLETED', 'CANCELLED', 'NO_SHOW')),
    complaint        TEXT,
    reschedule_count INTEGER NOT NULL DEFAULT 0,
    created_at       TEXT NOT NULL,
    updated_at       TEXT NOT NULL
);

-- Pengaman terakhir anti double booking: satu slot dokter, satu reservasi aktif.
CREATE UNIQUE INDEX IF NOT EXISTS uq_active_doctor_slot
    ON reservations (doctor_id, slot_start)
    WHERE status IN ('BOOKED', 'CONFIRMED');

CREATE INDEX IF NOT EXISTS idx_reservations_user ON reservations (user_id);

-- Jejak audit perubahan status
CREATE TABLE IF NOT EXISTS status_log (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id INTEGER NOT NULL REFERENCES reservations(id),
    from_status    TEXT,
    to_status      TEXT NOT NULL,
    actor_id       INTEGER NOT NULL REFERENCES users(id),
    note           TEXT,
    created_at     TEXT NOT NULL
);
