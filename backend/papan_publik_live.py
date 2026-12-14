import re
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
MAIN_PY = BASE_DIR / "app" / "main.py"
INDEX_HTML = BASE_DIR.parent / "frontend" / "index.html"

# 1. Endpoint /api/queue/live terbuka untuk publik (tanpa login) & memuat semua antrean aktif
main_text = MAIN_PY.read_text(encoding="utf-8")

new_live_fn = '''async def live_queue_board(request):
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_db()
    rows = conn.execute(
        """SELECT poli, queue_number, patient_name, reservation_date, slot_time, status
           FROM reservations
           WHERE reservation_date >= ? AND status IN ('MENUNGGU', 'DIPERIKSA')
           ORDER BY reservation_date ASC, slot_time ASC, queue_number ASC""",
        (today,)
    ).fetchall()
    conn.close()
    return JSONResponse([dict(r) for r in rows])'''

main_text = re.sub(
    r"async def live_queue_board\(request\):[\s\S]*?return JSONResponse\(\[dict\(r\) for r in rows\]\)",
    new_live_fn,
    main_text,
    count=1
)
MAIN_PY.write_text(main_text, encoding="utf-8")

# 2. Perbarui fungsi loadPublicQueue di frontend/index.html agar langsung tampil detail nomor & statusnya
html_text = INDEX_HTML.read_text(encoding="utf-8")

new_public_queue = '''  async function loadPublicQueue() {
    try {
      const list = await api('/api/queue/live');
      const el = document.getElementById('publicQueueList');
      const polis = ['Poli Umum', 'Poli Gigi', 'Poli Anak', 'Poli Kandungan'];

      el.innerHTML = polis.map(p => {
        const poliItems = list.filter(x => x.poli === p);
        const serving = poliItems.find(x => x.status === 'DIPERIKSA');
        const waitingList = poliItems.filter(x => x.status === 'MENUNGGU');

        let badgesHtml = '';
        if (poliItems.length === 0) {
          badgesHtml = `<div class="mono" style="font-size:12px; color:var(--muted);">Belum ada reservasi</div>`;
        } else {
          badgesHtml = poliItems.slice(0, 3).map(item => `
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-top:6px; padding-top:6px; border-top:1px dashed var(--rule);">
              <span class="mono" style="font-size:12.5px; font-weight:600; color:var(--pine);">
                ${item.queue_number} • ${item.reservation_date} (${item.slot_time})
              </span>
              <span class="tag tag-${item.status}">${item.status}</span>
            </div>
          `).join('');
        }

        return `
          <div class="board-row" style="display:block;">
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <div style="font-weight:700; font-size:15px; color:var(--pine);">${p}</div>
              <div class="mono" style="font-size:11.5px; color:${poliItems.length > 0 ? 'var(--ochre)' : 'var(--muted)'};">
                ${serving ? '1 Sedang Diperiksa • ' : ''}${waitingList.length} Menunggu
              </div>
            </div>
            ${badgesHtml}
          </div>
        `;
      }).join('');
    } catch (e) {
      console.error(e);
    }
  }'''

html_text, count = re.subn(
    r"async function loadPublicQueue\(\) \{[\s\S]*?catch \(e\) \{\s*(?:console\.error\(e\);\s*)?\}",
    new_public_queue.strip(),
    html_text,
    count=1
)
INDEX_HTML.write_text(html_text, encoding="utf-8")
print(f"Papan antrean publik diperbarui ({count} bagian)!")