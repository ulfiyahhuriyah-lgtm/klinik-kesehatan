"""Generator slot: menghitung slot praktik dokter dari jadwal mingguan."""
from datetime import date, datetime, time, timedelta

from . import clock
from .errors import ApiError

ACTIVE_STATUSES = ("BOOKED", "CONFIRMED")


def parse_hhmm(value: str) -> time:
    return datetime.strptime(value, "%H:%M").time()


def parse_slot(value: str) -> datetime:
    try:
        return datetime.strptime(value, clock.SLOT_FMT)
    except (ValueError, TypeError):
        raise ApiError(422, "INVALID_SLOT", "slot_start harus berformat YYYY-MM-DDTHH:MM")


def parse_date(value: str | None) -> date:
    try:
        return datetime.strptime(value or "", "%Y-%m-%d").date()
    except ValueError:
        raise ApiError(422, "INVALID_DATE", "Parameter date harus berformat YYYY-MM-DD")


def day_grid(conn, doctor_id: int, day: date) -> list[tuple[datetime, datetime]]:
    """Seluruh slot teoretis pada satu tanggal (tanpa memperhitungkan pemesanan)."""
    if conn.execute("SELECT 1 FROM holidays WHERE date = ?", (day.isoformat(),)).fetchone():
        return []
    rows = conn.execute(
        "SELECT start_time, end_time, slot_minutes FROM schedules "
        "WHERE doctor_id = ? AND weekday = ?",
        (doctor_id, day.weekday()),
    ).fetchall()
    grid: set[tuple[datetime, datetime]] = set()
    for row in rows:
        cur = datetime.combine(day, parse_hhmm(row["start_time"]))
        end = datetime.combine(day, parse_hhmm(row["end_time"]))
        step = timedelta(minutes=row["slot_minutes"])
        while cur + step <= end:
            grid.add((cur, cur + step))
            cur += step
    return sorted(grid)


def booked_starts(conn, doctor_id: int, day: date) -> set[str]:
    rows = conn.execute(
        "SELECT slot_start FROM reservations WHERE doctor_id = ? "
        "AND slot_start LIKE ? AND status IN ('BOOKED', 'CONFIRMED')",
        (doctor_id, day.isoformat() + "T%"),
    ).fetchall()
    return {r["slot_start"] for r in rows}


def day_slots(conn, doctor_id: int, day: date) -> list[dict]:
    now = clock.now()
    taken = booked_starts(conn, doctor_id, day)
    result = []
    for start, end in day_grid(conn, doctor_id, day):
        s = clock.fmt(start)
        result.append({
            "start": s,
            "end": clock.fmt(end),
            "available": start > now and s not in taken,
        })
    return result


def resolve_slot(conn, doctor_id: int, start: datetime) -> datetime:
    """Pastikan `start` tepat di grid jadwal dokter; kembalikan waktu selesai."""
    for s, e in day_grid(conn, doctor_id, start.date()):
        if s == start:
            return e
    raise ApiError(400, "SLOT_NOT_IN_SCHEDULE",
                   "Waktu tersebut bukan slot praktik dokter (jadwal, hari libur, atau jam tidak sesuai)")
