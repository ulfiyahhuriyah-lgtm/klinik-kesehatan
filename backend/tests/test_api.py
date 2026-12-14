"""Tes integrasi: server uvicorn sungguhan di thread + urllib (httpx tidak terpasang)."""
import json
import socket
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

import pytest
import uvicorn

FAKE_NOW = {"v": datetime(2026, 12, 13, 12, 0)}  # Minggu; 14 Des 2026 = Senin


@pytest.fixture(scope="module")
def base(tmp_path_factory):
    import os
    os.environ["CLINIC_DB"] = str(tmp_path_factory.mktemp("db") / "t.db")
    from app import clock, seed
    clock.now = lambda: FAKE_NOW["v"]
    seed.seed()
    from app.main import app
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
    th = threading.Thread(target=server.run, daemon=True)
    th.start()
    for _ in range(100):
        if server.started:
            break
        time.sleep(0.05)
    yield f"http://127.0.0.1:{port}"
    server.should_exit = True
    th.join(5)


def call(base, method, path, body=None, token=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base + path, data=data, method=method)
    req.add_header("Content-Type", "application/json")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def login(base, email, pw):
    st, b = call(base, "POST", "/api/auth/login", {"email": email, "password": pw})
    assert st == 200, b
    return b["token"]


@pytest.fixture(scope="module")
def tok(base):
    return {"admin": login(base, "admin@klinik.test", "Admin#12345"),
            "budi": login(base, "budi@pasien.test", "Pasien#12345"),
            "sari": login(base, "sari@pasien.test", "Pasien#12345")}


def book(base, token, slot, doctor=1):
    return call(base, "POST", "/api/reservations", {"doctor_id": doctor, "slot_start": slot}, token)


@pytest.fixture(scope="module")
def dina(base):
    call(base, "POST", "/api/auth/register", {"name": "Dina", "email": "dina@x.com", "password": "password123"})
    return login(base, "dina@x.com", "password123")


# ---- auth ----
def test_register_and_duplicate(base):
    st, b = call(base, "POST", "/api/auth/register", {"name": "Tes", "email": "Tes@x.com", "password": "password123"})
    assert st == 201 and b["role"] == "PATIENT" and "password" not in json.dumps(b)
    st, b = call(base, "POST", "/api/auth/register", {"name": "Tes", "email": "tes@x.com", "password": "password123"})
    assert st == 409


def test_register_validation(base):
    st, _ = call(base, "POST", "/api/auth/register", {"name": "A", "email": "bukan-email", "password": "1"})
    assert st == 422


def test_register_cannot_choose_role(base):
    st, b = call(base, "POST", "/api/auth/register",
                 {"name": "Hacker", "email": "h@x.com", "password": "password123", "role": "ADMIN"})
    assert st == 201 and b["role"] == "PATIENT"


def test_login_generic_error(base):
    s1, b1 = call(base, "POST", "/api/auth/login", {"email": "budi@pasien.test", "password": "salah"})
    s2, b2 = call(base, "POST", "/api/auth/login", {"email": "tidakada@x.com", "password": "salah"})
    assert s1 == s2 == 401 and b1 == b2


def test_login_rate_limit(base):
    for _ in range(5):
        assert call(base, "POST", "/api/auth/login", {"email": "rl@x.com", "password": "x"})[0] == 401
    assert call(base, "POST", "/api/auth/login", {"email": "rl@x.com", "password": "x"})[0] == 429


def test_requires_token(base):
    assert call(base, "GET", "/api/reservations")[0] == 401
    assert call(base, "GET", "/api/reservations", token="sampah")[0] == 401


# ---- slot generator ----
def test_slots_monday(base, tok):
    st, b = call(base, "GET", "/api/doctors/1/slots?date=2026-12-14", token=tok["budi"])
    assert st == 200 and len(b["slots"]) == 6
    assert b["slots"][0]["start"] == "2026-12-14T09:00" and b["slots"][-1]["end"] == "2026-12-14T12:00"


def test_slots_no_schedule_day(base, tok):
    st, b = call(base, "GET", "/api/doctors/1/slots?date=2026-12-15", token=tok["budi"])  # Selasa
    assert st == 200 and b["slots"] == []


def test_slots_bad_date(base, tok):
    assert call(base, "GET", "/api/doctors/1/slots?date=abc", token=tok["budi"])[0] == 422


def test_holiday_removes_slots(base, tok):
    st, _ = call(base, "POST", "/api/holidays", {"date": "2026-12-21", "description": "Libur uji"}, tok["admin"])
    assert st == 201
    st, b = call(base, "GET", "/api/doctors/1/slots?date=2026-12-21", token=tok["budi"])
    assert b["slots"] == []
    assert book(base, tok["budi"], "2026-12-21T09:00")[0] == 400
    assert call(base, "POST", "/api/holidays", {"date": "2026-12-21", "description": "dobel"}, tok["admin"])[0] == 409


def test_schedule_overlap(base, tok):
    st, _ = call(base, "POST", "/api/doctors/1/schedules",
                 {"weekday": 0, "start_time": "11:00", "end_time": "13:00", "slot_minutes": 30}, tok["admin"])
    assert st == 409
    st, _ = call(base, "POST", "/api/doctors/1/schedules",
                 {"weekday": 0, "start_time": "13:00", "end_time": "12:00", "slot_minutes": 30}, tok["admin"])
    assert st == 422


# ---- booking & aturan bisnis ----
def test_booking_flow_and_taken(base, tok):
    st, b = book(base, tok["budi"], "2026-12-14T09:00")
    assert st == 201 and b["status"] == "BOOKED"
    st, b = book(base, tok["sari"], "2026-12-14T09:00")
    assert st == 409 and b["error"]["code"] == "SLOT_TAKEN"
    _, s = call(base, "GET", "/api/doctors/1/slots?date=2026-12-14", token=tok["sari"])
    assert s["slots"][0]["available"] is False


def test_off_grid_and_past(base, tok):
    assert book(base, tok["sari"], "2026-12-14T09:10")[0] == 400
    assert book(base, tok["sari"], "2026-12-14T13:00")[0] == 400
    FAKE_NOW["v"] = datetime(2026, 12, 14, 10, 0)
    try:
        assert book(base, tok["sari"], "2026-12-14T09:30")[1]["error"]["code"] == "SLOT_IN_PAST"
    finally:
        FAKE_NOW["v"] = datetime(2026, 12, 13, 12, 0)
    assert book(base, tok["sari"], "bukan-tanggal")[0] == 422


def test_overlap_same_patient_other_doctor(base, tok):
    # dokter 2 praktik Selasa/Kamis; buat jadwal Senin 09:00 agar beririsan dgn reservasi Budi
    call(base, "POST", "/api/doctors/2/schedules",
         {"weekday": 0, "start_time": "09:00", "end_time": "10:00", "slot_minutes": 20}, tok["admin"])
    st, b = book(base, tok["budi"], "2026-12-14T09:20", doctor=2)  # irisan dgn 09:00-09:30
    assert st == 409 and b["error"]["code"] == "PATIENT_TIME_CONFLICT"


def test_max_three_active(base, tok):
    t = tok["sari"]
    assert book(base, t, "2026-12-16T09:00")[0] == 201   # Rabu
    assert book(base, t, "2026-12-16T09:30")[0] == 201
    assert book(base, t, "2026-12-16T10:00")[0] == 201
    st, b = book(base, t, "2026-12-16T10:30")
    assert st == 400 and b["error"]["code"] == "MAX_ACTIVE_REACHED"


def test_cancel_rules(base, tok, dina):
    st, b = book(base, tok["budi"], "2026-12-18T13:00")  # Jumat
    rid = b["id"]
    assert call(base, "POST", f"/api/reservations/{rid}/cancel", token=tok["sari"])[0] == 403
    assert call(base, "GET", f"/api/reservations/{rid}", token=tok["sari"])[0] == 403
    st, b = call(base, "POST", f"/api/reservations/{rid}/cancel", token=tok["budi"])
    assert st == 200 and b["status"] == "CANCELLED"
    assert call(base, "POST", f"/api/reservations/{rid}/cancel", token=tok["budi"])[0] == 400
    # slot bebas lagi
    assert book(base, dina, "2026-12-18T13:00")[0] == 201


def test_cancel_too_late_but_admin_ok(base, tok):
    st, b = book(base, tok["budi"], "2026-12-18T14:00")
    rid = b["id"]
    FAKE_NOW["v"] = datetime(2026, 12, 18, 12, 30)  # 1,5 jam sebelum
    try:
        st, e = call(base, "POST", f"/api/reservations/{rid}/cancel", token=tok["budi"])
        assert st == 400 and e["error"]["code"] == "CANCEL_TOO_LATE"
        st, b = call(base, "POST", f"/api/reservations/{rid}/cancel", token=tok["admin"])
        assert st == 200 and b["status"] == "CANCELLED"
    finally:
        FAKE_NOW["v"] = datetime(2026, 12, 13, 12, 0)


def test_state_machine(base, tok):
    st, b = book(base, tok["budi"], "2026-12-23T09:00")  # Rabu
    rid = b["id"]
    patch = lambda s, t="admin": call(base, "PATCH", f"/api/reservations/{rid}/status", {"status": s}, tok[t])
    assert patch("COMPLETED")[0] == 400                 # BOOKED -> COMPLETED tidak boleh
    assert patch("CONFIRMED", "budi")[0] == 403         # pasien tak boleh
    assert patch("CONFIRMED")[0] == 200
    assert patch("COMPLETED")[1]["error"]["code"] == "TOO_EARLY"   # sebelum jam slot
    FAKE_NOW["v"] = datetime(2026, 12, 23, 9, 45)
    try:
        assert patch("COMPLETED")[0] == 200
    finally:
        FAKE_NOW["v"] = datetime(2026, 12, 13, 12, 0)
    assert patch("CANCELLED")[0] == 400                 # status final
    _, d = call(base, "GET", f"/api/reservations/{rid}", token=tok["budi"])
    assert [h["to_status"] for h in d["history"]] == ["BOOKED", "CONFIRMED", "COMPLETED"]
    assert call(base, "PATCH", f"/api/reservations/{rid}/status", {"status": "HACK"}, tok["admin"])[0] == 422


def test_reschedule_once(base, tok):
    st, b = book(base, tok["budi"], "2026-12-30T09:00")  # Rabu
    rid = b["id"]
    st, b = call(base, "POST", f"/api/reservations/{rid}/reschedule", {"slot_start": "2026-12-30T10:00"}, tok["budi"])
    assert st == 200 and b["slot_start"] == "2026-12-30T10:00" and b["reschedule_count"] == 1
    st, b = call(base, "POST", f"/api/reservations/{rid}/reschedule", {"slot_start": "2026-12-30T11:00"}, tok["budi"])
    assert st == 400 and b["error"]["code"] == "RESCHEDULE_LIMIT"
    assert call(base, "POST", f"/api/reservations/{rid}/reschedule", {"slot_start": "2026-12-30T11:00"}, tok["sari"])[0] == 403


def test_reschedule_into_taken_slot(base, tok, dina):
    _, a = book(base, tok["budi"], "2027-01-06T09:00")   # Rabu
    assert book(base, dina, "2027-01-06T09:30")[0] == 201
    st, b = call(base, "POST", f"/api/reservations/{a['id']}/reschedule", {"slot_start": "2027-01-06T09:30"}, tok["budi"])
    assert st == 409


# ---- RBAC ----
def test_rbac(base, tok):
    assert call(base, "POST", "/api/doctors", {"name": "dr X", "specialty": "Gigi"}, tok["budi"])[0] == 403
    assert call(base, "POST", "/api/doctors", {"name": "dr X", "specialty": "Gigi"})[0] == 401
    assert call(base, "POST", "/api/doctors", {"name": "dr X", "specialty": "Gigi"}, tok["admin"])[0] == 201
    assert book(base, tok["admin"], "2027-01-13T09:00")[0] == 403   # admin bukan pasien
    st, lst = call(base, "GET", "/api/reservations", token=tok["budi"])
    assert all(r["patient"]["name"] == "Budi Pasien" for r in lst)


def test_unknown_route_json(base):
    st, b = call(base, "GET", "/api/tidak-ada")
    assert st == 404 and "error" in b


# ---- concurrency ----
def test_concurrent_booking_single_winner(base, tok):
    # daftarkan 12 pasien lalu pesan slot yang sama serentak
    tokens = []
    for i in range(12):
        call(base, "POST", "/api/auth/register", {"name": f"Racer {i}", "email": f"r{i}@x.com", "password": "password123"})
        tokens.append(login(base, f"r{i}@x.com", "password123"))
    with ThreadPoolExecutor(12) as ex:
        results = list(ex.map(lambda t: book(base, t, "2027-01-20T09:00")[0], tokens))
    assert results.count(201) == 1 and results.count(409) == 11, results
