import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MAIN_PY = BASE_DIR / "app" / "main.py"
INDEX_HTML = BASE_DIR.parent / "frontend" / "index.html"

# 1. Perbarui endpoint /api/queue/live di app/main.py
main_text = MAIN_PY.read_text(encoding="utf-8")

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

main_text, count_main = re.subn(
    r"async def live_queue_board\(request\):[\s\S]*?return JSONResponse\(\[dict\(r\) for r in rows\]\)",
    new_live_fn,
    main_text,
    count=1
)
MAIN_PY.write_text(main_text, encoding="utf-8")
print(f"app/main.py diperbarui: {count_main} bagian")

# 2. Perbarui fungsi loadPublicQueue di frontend/index.html
html_text = INDEX_HTML.read_text(encoding="utf-8")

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
    } catch (e) {
      console.error(e);
    }
  }'''

html_text, count_html = re.subn(
    r"async function loadPublicQueue\(\) \{[\s\S]*?catch \(e\) \{\}\s*\}",
    new_public_queue.strip(),
    html_text,
    count=1
)
INDEX_HTML.write_text(html_text, encoding="utf-8")
print(f"frontend/index.html diperbarui: {count_html} bagian")