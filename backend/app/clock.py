"""Satu-satunya sumber waktu aplikasi. Zona klinik: WITA (UTC+8).

Semua waktu disimpan sebagai string lokal tanpa zona (YYYY-MM-DDTHH:MM),
sehingga modul lain cukup memanggil clock.now(). Tes mengganti fungsi ini.
"""
from datetime import datetime, timedelta, timezone

CLINIC_TZ = timezone(timedelta(hours=8))
SLOT_FMT = "%Y-%m-%dT%H:%M"


def now() -> datetime:
    return datetime.now(CLINIC_TZ).replace(tzinfo=None)


def fmt(dt: datetime) -> str:
    return dt.strftime(SLOT_FMT)


def stamp() -> str:
    """Timestamp detik untuk created_at / updated_at."""
    return now().strftime("%Y-%m-%dT%H:%M:%S")
