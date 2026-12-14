from pathlib import Path

index_path = Path(__file__).resolve().parent.parent / "frontend" / "index.html"
html = index_path.read_text(encoding="utf-8")

old_slice = "badgesHtml = poliItems.slice(0, 4).map(item => `"
new_all = "badgesHtml = poliItems.map(item => `"

assert old_slice in html, "Bagian poliItems.slice(0, 4) tidak ditemukan."
html = html.replace(old_slice, new_all)

# Tambahkan max-height dengan scroll halus pada daftar antrean jika pasien sangat banyak
old_div = '<div id="publicQueueList">'
new_div = '<div id="publicQueueList" style="max-height: 460px; overflow-y: auto; padding-right: 6px;">'
html = html.replace(old_div, new_div)

index_path.write_text(html, encoding="utf-8")
print("Berhasil! Semua pasien yang mendaftar kini ditampilkan di Status Ruang Periksa.")