"""Logika bisnis reservasi: pembuatan, state machine, pembatalan, jadwal ulang."""
import sqlite3
from datetime import timedelta

from . import clock
from .db import tx
from .errors import ApiError
from .slots import ACTIVE_STATUSES, parse_slot, resolve_slot

MAX_ACTIVE_PER_PATIENT = 3          # BR-04
CANCEL_DEADLINE = timedelta(hours=2)  # BR-06
MAX_RESCHEDULES = 1                  # BR-07

# State machine (PRD bagian 8). Status yang tidak ada di sini bersifat final.
TRANSITIONS = {
    "BOOKED": {"CONFIRMED", "CANCELLED"},
    "CONFIRMED": {"COMPLETED", "NO_SHOW", "CANCELLED"},
}

RES_SELECT = (
    "SELECT r.*, d.name AS doctor_name, d.specialty AS specialty, u.name AS patient_name "
    "FROM reservations r JOIN doctors d ON d.id = r.doctor_id "
    "JOIN users u ON u.id = r.user_id "
)


def serialize(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "doctor": {"id": row["doctor_id"], "name": row["doctor_name"],
                   "specialty": row["specialty"]},
        "patient": {"id": row["user_id"], "name": row["patient_name"]},
        "slot_start": row["slot_start"],
        "slot_end": row["slot_end"],
        "status": row["status"],
        "complaint": row["complaint"],
        "reschedule_count": row["reschedule_count"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def load(conn, reservation_id: int) -> sqlite3.Row:
    row = conn.execute(RES_SELECT + "WHERE r.id = ?", (reservation_id,)).fetchone()
    if row is None:
        raise ApiError(404, "RESERVATION_NOT_FOUND", "Reservasi tidak ditemukan")
    return row


def assert_access(user, res) -> None:
    if user["role"] != "ADMIN" and res["user_id"] != user["id"]:
        raise ApiError(403, "FORBIDDEN", "Anda tidak berhak mengakses reservasi ini")


def _log(conn, reservation_id, from_status, to_status, actor_id, note=None) -> None:
    conn.execute(
        "INSERT INTO status_log (reservation_id, from_status, to_status, actor_id, note, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (reservation_id, from_status, to_status, actor_id, note, clock.stamp()),
    )


def history(conn, reservation_id: int) -> list[dict]:
    rows = conn.execute(
        "SELECT from_status, to_status, actor_id, note, created_at FROM status_log "
        "WHERE reservation_id = ? ORDER BY id", (reservation_id,)).fetchall()
    return [dict(r) for r in rows]


def _check_new_slot(conn, user_id, doctor_id, start, exclude_id=None):
    """Aturan slot bersama untuk pembuatan dan jadwal ulang. Dipanggil di dalam transaksi."""
    end = resolve_slot(conn, doctor_id, start)                       # BR-01, BR-08
    if start <= clock.now():                                         # BR-02
        raise ApiError(400, "SLOT_IN_PAST", "Slot tersebut sudah lewat")
    exclude = exclude_id or -1
    if conn.execute(
        "SELECT 1 FROM reservations WHERE doctor_id = ? AND slot_start = ? "
        "AND status IN ('BOOKED', 'CONFIRMED') AND id != ?",
        (doctor_id, clock.fmt(start), exclude),
    ).fetchone():                                                    # BR-03
        raise ApiError(409, "SLOT_TAKEN", "Slot sudah dipesan pasien lain")
    return end


def _check_patient_limits(conn, user_id, start, end, exclude_id=None):
    exclude = exclude_id or -1
    if conn.execute(                                                 # BR-05
        "SELECT 1 FROM reservations WHERE user_id = ? AND status IN ('BOOKED', 'CONFIRMED') "
        "AND slot_start < ? AND slot_end > ? AND id != ?",
        (user_id, clock.fmt(end), clock.fmt(start), exclude),
    ).fetchone():
        raise ApiError(409, "PATIENT_TIME_CONFLICT",
                       "Anda sudah punya reservasi aktif pada waktu yang beririsan")


def create(conn, user, doctor_id: int, slot_start: str, complaint: str | None) -> dict:
    start = parse_slot(slot_start)
    with tx(conn):
        doctor = conn.execute("SELECT id FROM doctors WHERE id = ? AND active = 1",
                              (doctor_id,)).fetchone()
        if doctor is None:
            raise ApiError(404, "DOCTOR_NOT_FOUND", "Dokter tidak ditemukan")
        end = _check_new_slot(conn, user["id"], doctor_id, start)
        active = conn.execute(
            "SELECT COUNT(*) AS n FROM reservations WHERE user_id = ? "
            "AND status IN ('BOOKED', 'CONFIRMED')", (user["id"],)).fetchone()["n"]
        if active >= MAX_ACTIVE_PER_PATIENT:                          # BR-04
            raise ApiError(400, "MAX_ACTIVE_REACHED",
                           f"Maksimal {MAX_ACTIVE_PER_PATIENT} reservasi aktif per pasien")
        _check_patient_limits(conn, user["id"], start, end)
        stamp = clock.stamp()
        try:
            cur = conn.execute(
                "INSERT INTO reservations (user_id, doctor_id, slot_start, slot_end, status, "
                "complaint, created_at, updated_at) VALUES (?, ?, ?, ?, 'BOOKED', ?, ?, ?)",
                (user["id"], doctor_id, clock.fmt(start), clock.fmt(end), complaint, stamp, stamp))
        except sqlite3.IntegrityError:  # jaring pengaman: unique index
            raise ApiError(409, "SLOT_TAKEN", "Slot sudah dipesan pasien lain")
        rid = cur.lastrowid
        _log(conn, rid, None, "BOOKED", user["id"], "reservasi dibuat")
    return serialize(load(conn, rid))


def _check_transition(res, to_status: str) -> None:
    if to_status not in TRANSITIONS.get(res["status"], set()):
        raise ApiError(400, "INVALID_TRANSITION",
                       f"Status {res['status']} tidak dapat diubah menjadi {to_status}")
    if to_status in ("COMPLETED", "NO_SHOW") and clock.now() < parse_slot(res["slot_start"]):
        raise ApiError(400, "TOO_EARLY", "Status ini baru boleh diisi setelah jam slot dimulai")


def _apply(conn, res, to_status: str, actor_id: int, note=None) -> None:
    conn.execute("UPDATE reservations SET status = ?, updated_at = ? WHERE id = ?",
                 (to_status, clock.stamp(), res["id"]))
    _log(conn, res["id"], res["status"], to_status, actor_id, note)


def change_status(conn, admin, reservation_id: int, to_status: str) -> dict:
    with tx(conn):
        res = load(conn, reservation_id)
        _check_transition(res, to_status)
        _apply(conn, res, to_status, admin["id"], "diubah admin")
    return serialize(load(conn, reservation_id))


def cancel(conn, user, reservation_id: int) -> dict:
    with tx(conn):
        res = load(conn, reservation_id)
        assert_access(user, res)
        _check_transition(res, "CANCELLED")
        if user["role"] != "ADMIN":                                  # BR-06
            if parse_slot(res["slot_start"]) - clock.now() < CANCEL_DEADLINE:
                raise ApiError(400, "CANCEL_TOO_LATE",
                               "Pembatalan hanya bisa sampai 2 jam sebelum jadwal")
        _apply(conn, res, "CANCELLED", user["id"], "dibatalkan")
    return serialize(load(conn, reservation_id))


def reschedule(conn, user, reservation_id: int, new_start_str: str) -> dict:
    new_start = parse_slot(new_start_str)
    with tx(conn):
        res = load(conn, reservation_id)
        if res["user_id"] != user["id"]:
            raise ApiError(403, "FORBIDDEN", "Hanya pemilik reservasi yang dapat menjadwal ulang")
        if res["status"] not in ACTIVE_STATUSES:
            raise ApiError(400, "INVALID_TRANSITION",
                           f"Reservasi berstatus {res['status']} tidak dapat dijadwal ulang")
        if res["reschedule_count"] >= MAX_RESCHEDULES:               # BR-07
            raise ApiError(400, "RESCHEDULE_LIMIT", "Jadwal ulang hanya boleh satu kali")
        old_start = parse_slot(res["slot_start"])
        if old_start - clock.now() < CANCEL_DEADLINE:                # BR-06
            raise ApiError(400, "CANCEL_TOO_LATE",
                           "Jadwal ulang hanya bisa sampai 2 jam sebelum jadwal")
        if new_start == old_start:
            raise ApiError(400, "SAME_SLOT", "Slot baru sama dengan slot saat ini")
        end = _check_new_slot(conn, user["id"], res["doctor_id"], new_start, res["id"])
        _check_patient_limits(conn, user["id"], new_start, end, res["id"])
        try:
            conn.execute(
                "UPDATE reservations SET slot_start = ?, slot_end = ?, status = 'BOOKED', "
                "reschedule_count = reschedule_count + 1, updated_at = ? WHERE id = ?",
                (clock.fmt(new_start), clock.fmt(end), clock.stamp(), res["id"]))
        except sqlite3.IntegrityError:
            raise ApiError(409, "SLOT_TAKEN", "Slot sudah dipesan pasien lain")
        _log(conn, res["id"], res["status"], "BOOKED", user["id"],
             f"jadwal ulang dari {res['slot_start']} ke {clock.fmt(new_start)}")
    return serialize(load(conn, reservation_id))
