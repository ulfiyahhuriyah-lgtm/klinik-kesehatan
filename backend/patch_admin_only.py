from pathlib import Path

index_path = Path(__file__).resolve().parent.parent / "frontend" / "index.html"
html = index_path.read_text(encoding="utf-8")

# 1. Pastikan klik logo Klinik Hijau mengarah ke Admin jika role == ADMIN
html = html.replace(
    '''<div class="brand" onclick="showView('home')">''',
    '''<div class="brand" onclick="handleBrandClick()">'''
)

# 2. Ganti fungsi updateNavbar, showView, dan init agar mode Admin terisolasi penuh
old_nav_block = """  function updateNavbar() {
    const authArea = document.getElementById('authArea');
    const navAdmin = document.getElementById('nav-admin');
    if (state.user) {
      authArea.innerHTML = `
        <span style="font-size:13px; color:var(--sage-deep); font-weight:600;">Halo, ${state.user.name.split(' ')[0]}</span>
        <button class="btn btn-ghost btn-sm" onclick="logout()">Keluar</button>
      `;
      if (state.user.role === 'ADMIN') {
        navAdmin.classList.remove('hidden');
      } else {
        navAdmin.classList.add('hidden');
      }
    } else {
      navAdmin.classList.add('hidden');
      authArea.innerHTML = `
        <button class="btn btn-outline btn-sm" onclick="openAuthModal('login')">Masuk</button>
        <button class="btn btn-primary btn-sm" onclick="openAuthModal('register')">Daftar Akun</button>
      `;
    }
  }"""

new_nav_block = """  function handleBrandClick() {
    if (state.user?.role === 'ADMIN') {
      showView('admin');
    } else {
      showView('home');
    }
  }

  function updateNavbar() {
    const authArea = document.getElementById('authArea');
    const navHome = document.getElementById('nav-home');
    const navBooking = document.getElementById('nav-booking');
    const navPatient = document.getElementById('nav-patient');
    const navAdmin = document.getElementById('nav-admin');
    const brandSub = document.querySelector('.brand-sub');

    if (state.user && state.user.role === 'ADMIN') {
      // Mode Khusus Admin: sembunyikan seluruh menu pasien
      navHome.classList.add('hidden');
      navBooking.classList.add('hidden');
      navPatient.classList.add('hidden');
      navAdmin.classList.remove('hidden');
      if (brandSub) brandSub.textContent = 'Panel Administrator';

      authArea.innerHTML = `
        <span style="font-size:12px; background:var(--sage-soft); color:var(--sage-deep); padding:5px 12px; border-radius:999px; font-weight:700;">Admin • ${state.user.name}</span>
        <button class="btn btn-ghost btn-sm" onclick="logout()">Keluar</button>
      `;
    } else if (state.user) {
      // Mode Pasien Login
      navHome.classList.remove('hidden');
      navBooking.classList.remove('hidden');
      navPatient.classList.remove('hidden');
      navAdmin.classList.add('hidden');
      if (brandSub) brandSub.textContent = 'Holistic Medical Sanctuary';

      authArea.innerHTML = `
        <span style="font-size:13px; color:var(--sage-deep); font-weight:600;">Halo, ${state.user.name.split(' ')[0]}</span>
        <button class="btn btn-ghost btn-sm" onclick="logout()">Keluar</button>
      `;
    } else {
      // Mode Pengunjung Publik
      navHome.classList.remove('hidden');
      navBooking.classList.remove('hidden');
      navPatient.classList.remove('hidden');
      navAdmin.classList.add('hidden');
      if (brandSub) brandSub.textContent = 'Holistic Medical Sanctuary';

      authArea.innerHTML = `
        <button class="btn btn-outline btn-sm" onclick="openAuthModal('login')">Masuk</button>
        <button class="btn btn-primary btn-sm" onclick="openAuthModal('register')">Daftar Akun</button>
      `;
    }
  }"""

assert old_nav_block in html, "Blok navbar tidak ditemukan."
html = html.replace(old_nav_block, new_nav_block)

# 3. Saat halaman di-refresh dalam kondisi login Admin, langsung buka view admin
old_init = """  (async function init() {
    updateNavbar();
    await loadDoctors();
    await loadPublicQueue();
  })();"""

new_init = """  (async function init() {
    updateNavbar();
    await loadDoctors();
    if (state.user?.role === 'ADMIN') {
      showView('admin');
    } else {
      await loadPublicQueue();
    }
  })();"""

assert old_init in html, "Blok init tidak ditemukan."
html = html.replace(old_init, new_init)

index_path.write_text(html, encoding="utf-8")
print("Tampilan Admin berhasil dipisahkan sepenuhnya dari tampilan Pasien!")