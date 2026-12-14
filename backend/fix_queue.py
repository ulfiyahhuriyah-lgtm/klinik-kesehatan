from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MAIN_PY = BASE_DIR / "app" / "main.py"
INDEX_HTML = BASE_DIR.parent / "frontend" / "index.html"

# 1. Perbarui endpoint /api/queue/live di app/main.py agar menampilkan antrean aktif hari ini & terdekat
main_text = MAIN_PY.read_text(encoding="utf-8")

old_live_fn = '''async def live_queue_board(request):
    today = request.query_params.get("date") or datetime.now().strftime("%Y-%m-%d")
    conn = get_db()
    rows = conn.execute(
        """SELECT poli, queue_number, patient_name, slot_time, status
           FROM reservations
           WHERE reservation_date = ? AND status IN ('MENUNGGU', 'DIPERIKSA')
           ORDER BY poli, queue_number ASC""",
        (today,)
    ).fetchall()
    conn.close()
    return JSONResponse([dict(r) for r in rows])'''

new_live_fn = '''async def live_queue_board(request):
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_db()
    rows = conn.execute(
        """SELECT poli, queue_number, patient_name, reservation_date, slot_time, status
           FROM reservations
           WHERE reservation_date >= ? AND status IN ('MENUNGGU', 'DIPERIKSA')
           ORDER BY reservation_date ASC, queue_number ASC""",
        (today,)
    ).fetchall()
    conn.close()
    return JSONResponse([dict(r) for r in rows])'''

assert old_live_fn in main_text, "Fungsi live_queue_board tidak ditemukan di main.py"
MAIN_PY.write_text(main_text.replace(old_live_fn, new_live_fn), encoding="utf-8")

# 2. Perbarui todayStr() (pakai waktu lokal laptop) dan tampilan kartu Status Ruang Periksa di index.html
html_text = INDEX_HTML.read_text(encoding="utf-8")

old_today = '''  function todayStr() {
    const d = new Date();
    return d.toISOString().split('T')[0];
  }'''

new_today = '''  function todayStr() {
    const d = new Date();
    const yyyy = d.getFullYear();
    const mm = String(d.getMonth() + 1).padStart(2, '0');
    const dd = String(d.getDate()).padStart(2, '0');
    return `${yyyy}-${mm}-${dd}`;
  }'''

old_public_queue = '''  async function loadPublicQueue() {
    try {
      const list = await api(`/api/queue/live?date=${todayStr()}`);
      const el = document.getElementById('publicQueueList');
      const polis = ['Poli Umum', 'Poli Gigi', 'Poli Anak', 'Poli Kandungan'];
      el.innerHTML = polis.map(p => {
        const serving = list.find(x => x.poli === p && x.status === 'DIPERIKSA');
        const waitingCount = list.filter(x => x.poli === p && x.status === 'MENUNGGU').length;
        return `
          <div style="display:flex; justify-content:space-between; align-items:center; padding:10px 14px; background:var(--bg-cream); border-radius:12px; border:1px solid var(--border-hairline);">
            <div>
              <div style="font-weight:700; font-size:13.5px; color:var(--sage-deep);">${p}</div>
              <div style="font-size:12px; color:var(--ink-muted);">${waitingCount} pasien menunggu</div>
            </div>
            <div style="text-align:right;">
              <div style="font-size:11px; color:var(--ink-muted);">Sedang Diperiksa</div>
              <div style="font-weight:700; color:var(--terracotta);">${serving ? serving.queue_number : 'Belum ada'}</div>
            </div>
          </div>
        `;
      }).join('');
    } catch (e) {}
  }'''

new_public_queue = '''  async function loadPublicQueue() {
    try {
      const list = await api('/api/queue/live');
      const el = document.getElementById('publicQueueList');
      const polis = ['Poli Umum', 'Poli Gigi', 'Poli Anak', 'Poli Kandungan'];
      el.innerHTML = polis.map(p => {
        const serving = list.find(x => x.poli === p && x.status === 'DIPERIKSA');
        const waitingList = list.filter(x => x.poli === p && x.status === 'MENUNGGU');
        const nextWait = waitingList[0];

        let rightLabel = 'Sedang Diperiksa';
        let rightValue = 'Belum ada';
        let rightColor = 'var(--ink-muted)';

        if (serving) {
          rightLabel = 'Sedang Diperiksa';
          rightValue = `${serving.queue_number} (${serving.slot_time})`;
          rightColor = 'var(--sage-deep)';
        } else if (nextWait) {
          rightLabel = 'Antrean Menunggu';
          rightValue = `${nextWait.queue_number} • ${nextWait.reservation_date}`;
          rightColor = 'var(--terracotta)';
        }

        return `
          <div style="display:flex; justify-content:space-between; align-items:center; padding:10px 14px; background:var(--bg-cream); border-radius:12px; border:1px solid var(--border-hairline);">
            <div>
              <div style="font-weight:700; font-size:13.5px; color:var(--sage-deep);">${p}</div>
              <div style="font-size:12px; color:var(--ink-muted);">${waitingList.length} pasien menunggu</div>
            </div>
            <div style="text-align:right;">
              <div style="font-size:11px; color:var(--ink-muted);">${rightLabel}</div>
              <div style="font-weight:700; font-size:13px; color:${rightColor};">${rightValue}</div>
            </div>
          </div>
        `;
      }).join('');
    } catch (e) {}
  }'''

assert old_today in html_text, "todayStr tidak ditemukan"
assert old_public_queue in html_text, "loadPublicQueue tidak ditemukan"

html_text = html_text.replace(old_today, new_today).replace(old_public_queue, new_public_queue)
INDEX_HTML.write_text(html_text, encoding="utf-8")

print("Status Ruang Periksa berhasil diperbarui!")