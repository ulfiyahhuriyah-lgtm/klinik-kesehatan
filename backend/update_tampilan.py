from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"
FRONTEND_DIR.mkdir(parents=True, exist_ok=True)

html_code = '''<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Klinik Pratama & Spesialis Hijau — Portal Pelayanan Terpadu</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg-page: #F1F5F9;
      --bg-white: #FFFFFF;
      --bg-soft: #F8FAFC;
      --navy: #0A3D62;
      --navy-mid: #125688;
      --navy-dark: #062840;
      --teal: #0D9488;
      --teal-dark: #0F766E;
      --amber: #D97706;
      --amber-dark: #B45309;
      --indigo: #4338CA;
      --rose: #DC2626;
      --ink: #0F172A;
      --muted: #475569;
      --border: #CBD5E1;
      --border-soft: #E2E8F0;
    }

    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
      background-color: var(--bg-page);
      color: var(--ink);
      font-size: 14px;
      line-height: 1.55;
    }
    .mono { font-family: 'JetBrains Mono', monospace; }

    /* ==================== UTILITY TOPBAR ==================== */
    .top-strip {
      background: var(--navy-dark);
      color: #CBD5E1;
      font-size: 12px;
      padding: 7px 0;
    }
    .top-strip .container {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
    }
    .status-dot {
      display: inline-block;
      width: 8px;
      height: 8px;
      background: #10B981;
      border-radius: 50%;
      margin-right: 6px;
    }

    /* ==================== HEADER & COLORED BUTTON NAVBAR ==================== */
    header {
      background: var(--bg-white);
      border-bottom: 1px solid var(--border);
      position: sticky;
      top: 0;
      z-index: 50;
      box-shadow: 0 2px 10px rgba(15, 23, 42, 0.05);
    }
    .header-top {
      max-width: 1360px;
      margin: 0 auto;
      padding: 13px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      flex-wrap: wrap;
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
      cursor: pointer;
    }
    .brand-icon {
      width: 42px;
      height: 42px;
      background: linear-gradient(135deg, var(--navy) 0%, var(--teal) 100%);
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #FFFFFF;
      flex-shrink: 0;
    }
    .brand-title {
      font-size: 20px;
      font-weight: 800;
      color: var(--navy);
      letter-spacing: -0.02em;
      line-height: 1.1;
    }
    .brand-sub {
      font-size: 12px;
      color: var(--muted);
      font-weight: 500;
      margin-top: 2px;
    }

    /* Bar Navigasi Tombol Berwarna */
    .nav-ribbon {
      background: #F8FAFC;
      border-top: 1px solid var(--border-soft);
      padding: 9px 0;
    }
    .nav-btn-row {
      max-width: 1360px;
      margin: 0 auto;
      padding: 0 20px;
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }
    .nav-pill {
      appearance: none;
      border: 1px solid var(--border);
      background: #FFFFFF;
      color: var(--ink);
      font-family: inherit;
      font-size: 12.5px;
      font-weight: 600;
      padding: 8px 14px;
      border-radius: 6px;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 7px;
      transition: all 0.14s ease;
    }
    .nav-pill:hover { background: #E2E8F0; border-color: #94A3B8; }
    .nav-pill.active {
      background: var(--navy);
      border-color: var(--navy);
      color: #FFFFFF;
      box-shadow: 0 2px 6px rgba(10, 61, 98, 0.25);
    }

    /* Warna Tombol Khusus di Navbar */
    .nav-pill.pill-teal {
      background: var(--teal);
      border-color: var(--teal-dark);
      color: #FFFFFF;
    }
    .nav-pill.pill-teal:hover { background: var(--teal-dark); }
    .nav-pill.pill-teal.active { background: #065F46; box-shadow: 0 0 0 2px #A7F3D0; }

    .nav-pill.pill-indigo {
      background: #EEF2FF;
      border-color: #A5B4FC;
      color: #3730A3;
    }
    .nav-pill.pill-indigo:hover { background: #E0E7FF; }
    .nav-pill.pill-indigo.active { background: var(--indigo); border-color: var(--indigo); color: #FFFFFF; }

    .nav-pill.pill-amber {
      background: #FEF3C7;
      border-color: #FCD34D;
      color: #92400E;
    }
    .nav-pill.pill-amber:hover { background: #FDE68A; }
    .nav-pill.pill-amber.active { background: var(--amber); border-color: var(--amber-dark); color: #FFFFFF; }

    .user-chip {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: #E0F2FE;
      border: 1px solid #7DD3FC;
      color: #0369A1;
      padding: 6px 12px;
      border-radius: 6px;
      font-size: 12.5px;
      font-weight: 700;
    }

    /* ==================== BUTTONS ==================== */
    .btn {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      padding: 9px 16px;
      border-radius: 6px;
      font-size: 13px;
      font-weight: 600;
      cursor: pointer;
      border: 1px solid transparent;
      font-family: inherit;
      text-decoration: none;
      transition: all 0.14s ease;
    }
    .btn-primary { background: var(--navy); color: #FFFFFF; }
    .btn-primary:hover { background: var(--navy-mid); }
    .btn-success { background: var(--teal); color: #FFFFFF; }
    .btn-success:hover { background: var(--teal-dark); }
    .btn-warning { background: var(--amber); color: #FFFFFF; }
    .btn-outline { background: #FFFFFF; border-color: var(--navy); color: var(--navy); }
    .btn-outline:hover { background: #F0F9FF; }
    .btn-ghost { background: #F1F5F9; color: var(--ink); border-color: var(--border); }
    .btn-ghost:hover { background: #E2E8F0; }
    .btn-danger { background: #FEF2F2; color: var(--rose); border-color: #FECACA; }
    .btn-danger:hover { background: #FEE2E2; }
    .btn-sm { padding: 6px 11px; font-size: 12px; }

    /* ==================== CONTAINER & HERO PORTAL ==================== */
    .container { max-width: 1360px; margin: 0 auto; padding: 0 20px; }
    .page-wrap { padding: 24px 0 64px; }

    .hero-layout {
      display: grid;
      grid-template-columns: 1.3fr 0.85fr;
      gap: 22px;
      margin-bottom: 26px;
      align-items: stretch;
    }
    .hero-card {
      background: linear-gradient(135deg, var(--navy) 0%, #0E5A7A 100%);
      color: #FFFFFF;
      border-radius: 10px;
      padding: 28px 30px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      position: relative;
      overflow: hidden;
    }
    .hero-card::after {
      content: "";
      position: absolute;
      right: -40px;
      bottom: -40px;
      width: 220px;
      height: 220px;
      border-radius: 50%;
      background: rgba(255, 255, 255, 0.06);
      pointer-events: none;
    }
    .hero-badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: rgba(255, 255, 255, 0.14);
      border: 1px solid rgba(255, 255, 255, 0.24);
      padding: 4px 11px;
      border-radius: 99px;
      font-size: 11.5px;
      font-weight: 600;
      margin-bottom: 14px;
      width: fit-content;
    }
    .hero-card h1 {
      font-size: clamp(24px, 2.8vw, 33px);
      font-weight: 800;
      line-height: 1.2;
      margin-bottom: 10px;
    }
    .hero-card p {
      color: #E2E8F0;
      font-size: 14.5px;
      max-width: 560px;
      margin-bottom: 22px;
    }
    .hero-stats {
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 12px;
      margin-top: 24px;
      padding-top: 18px;
      border-top: 1px solid rgba(255, 255, 255, 0.18);
    }
    .hstat-num { font-size: 18px; font-weight: 800; color: #FFFFFF; }
    .hstat-lbl { font-size: 11.5px; color: #CBD5E1; }

    /* Monitor Antrean Sisi Kanan */
    .monitor-card {
      background: var(--bg-white);
      border: 1px solid var(--border);
      border-radius: 10px;
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }
    .monitor-head {
      padding: 15px 18px;
      background: #F8FAFC;
      border-bottom: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .monitor-body {
      padding: 16px 18px;
      overflow-y: auto;
      max-height: 390px;
      flex: 1;
    }
    .queue-item {
      border: 1px solid var(--border-soft);
      border-left: 4px solid var(--teal);
      border-radius: 6px;
      padding: 10px 12px;
      margin-bottom: 10px;
      background: var(--bg-soft);
    }
    .queue-item:last-child { margin-bottom: 0; }

    /* Alur 4 Langkah & Kartu Poli */
    .steps-bar {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 14px;
      margin-bottom: 26px;
    }
    .step-card {
      background: var(--bg-white);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 15px 16px;
      display: flex;
      align-items: flex-start;
      gap: 12px;
    }
    .step-num {
      width: 28px;
      height: 28px;
      border-radius: 6px;
      background: #E0F2FE;
      color: var(--navy);
      font-weight: 800;
      font-size: 13px;
      display: grid;
      place-items: center;
      flex-shrink: 0;
    }

    /* Poli Quick Grid */
    .poli-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 14px;
      margin-bottom: 28px;
    }
    .poli-card {
      background: var(--bg-white);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 16px 18px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 12px;
      transition: border-color 0.15s, transform 0.15s;
    }
    .poli-card:hover { border-color: var(--navy); transform: translateY(-2px); }

    /* Kartu Direktori Dokter */
    .doc-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 16px;
    }
    .doc-card {
      background: var(--bg-white);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 18px 20px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 14px;
    }
    .doc-top {
      display: flex;
      gap: 14px;
      align-items: flex-start;
    }
    .doc-avatar {
      width: 48px;
      height: 48px;
      border-radius: 8px;
      background: #E0F2FE;
      color: var(--navy);
      font-weight: 800;
      font-size: 16px;
      display: grid;
      place-items: center;
      flex-shrink: 0;
      border: 1px solid #BAE6FD;
    }

    /* ==================== PANELS, FORMS & TABLES ==================== */
    .panel {
      background: var(--bg-white);
      border: 1px solid var(--border);
      border-radius: 8px;
      margin-bottom: 20px;
      overflow: hidden;
    }
    .panel-head {
      padding: 14px 18px;
      background: var(--bg-soft);
      border-bottom: 1px solid var(--border);
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
    }
    .panel-title { font-size: 15.5px; font-weight: 700; color: var(--navy); }
    .panel-body { padding: 20px; }

    .form-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
    .form-grid-3 { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 14px; }
    .form-group { display: flex; flex-direction: column; gap: 5px; margin-bottom: 14px; }
    label { font-size: 12px; font-weight: 700; color: #334155; }
    input, select, textarea {
      width: 100%;
      padding: 9px 12px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: #FFFFFF;
      font-family: inherit;
      font-size: 13.5px;
      color: var(--ink);
    }
    input:focus, select:focus, textarea:focus {
      outline: none;
      border-color: var(--navy);
      box-shadow: 0 0 0 3px rgba(10, 61, 98, 0.12);
    }

    .slot-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(80px, 1fr)); gap: 8px; margin-top: 4px; }
    .slot-btn {
      padding: 8px 4px;
      border-radius: 5px;
      border: 1px solid var(--border);
      background: #F8FAFC;
      font-family: 'JetBrains Mono', monospace;
      font-size: 12px;
      font-weight: 600;
      cursor: pointer;
      text-align: center;
    }
    .slot-btn:hover:not(:disabled) { border-color: var(--navy); background: #E0F2FE; }
    .slot-btn.selected { background: var(--navy); color: #FFFFFF; border-color: var(--navy); }
    .slot-btn:disabled { opacity: 0.35; cursor: not-allowed; text-decoration: line-through; background: #E2E8F0; }

    .tag {
      display: inline-block;
      padding: 3px 8px;
      border-radius: 5px;
      font-family: 'JetBrains Mono', monospace;
      font-size: 11px;
      font-weight: 700;
    }
    .tag-MENUNGGU { color: #92400E; background: #FEF3C7; }
    .tag-DIKONFIRMASI { color: #1E40AF; background: #DBEAFE; }
    .tag-HADIR { color: #0F766E; background: #CCFBF1; }
    .tag-DIPERIKSA { color: #075985; background: #E0F2FE; }
    .tag-SELESAI, .tag-LUNAS { color: #166534; background: #DCFCE7; }
    .tag-DIBATALKAN, .tag-TIDAK_HADIR, .tag-BELUM_BAYAR { color: #991B1B; background: #FEE2E2; }

    .table-wrap { overflow-x: auto; }
    table { width: 100%; border-collapse: collapse; font-size: 13px; }
    th, td { text-align: left; padding: 11px 12px; border-bottom: 1px solid var(--border-soft); vertical-align: middle; }
    th {
      font-size: 11.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.03em;
      color: #334155;
      background: #F8FAFC;
    }
    tr:hover td { background: #F8FAFC; }

    .metric-strip { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 20px; }
    .metric-cell {
      background: var(--bg-white);
      border: 1px solid var(--border);
      border-left: 4px solid var(--navy);
      border-radius: 8px;
      padding: 15px 18px;
    }
    .metric-label { font-size: 12px; font-weight: 600; color: var(--muted); }
    .metric-val { font-size: 27px; font-weight: 800; color: var(--ink); margin-top: 4px; }

    .queue-strip {
      background: linear-gradient(135deg, var(--navy) 0%, #0E5A7A 100%);
      color: #FFFFFF;
      border-radius: 8px;
      padding: 20px 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
      margin-bottom: 20px;
    }
    .queue-box {
      background: rgba(255,255,255,0.14);
      border: 1px solid rgba(255,255,255,0.28);
      border-radius: 6px;
      padding: 8px 16px;
      text-align: center;
      min-width: 115px;
    }
    .queue-box .num { font-family: 'JetBrains Mono', monospace; font-size: 25px; font-weight: 700; }

    .modal-backdrop { position: fixed; inset: 0; background: rgba(15, 23, 42, 0.55); backdrop-filter: blur(2px); display: none; align-items: center; justify-content: center; padding: 16px; z-index: 100; }
    .modal-backdrop.open { display: flex; }
    .modal-box { background: #FFFFFF; max-width: 480px; width: 100%; border-radius: 8px; border: 1px solid var(--border); overflow: hidden; max-height: 92vh; overflow-y: auto; box-shadow: 0 12px 32px rgba(15,23,42,0.18); }
    .modal-head { padding: 14px 18px; background: #F8FAFC; border-bottom: 1px solid var(--border); display: flex; justify-content: space-between; align-items: center; }
    .modal-body { padding: 18px; }

    .slip-paper { background: #FFFFFF; border: 1px solid var(--border); padding: 18px; border-radius: 6px; }
    .slip-row { display: flex; justify-content: space-between; padding: 8px 0; border-bottom: 1px dashed var(--border); font-size: 13px; gap: 12px; }
    .slip-row span:first-child { color: var(--muted); }
    .slip-row span:last-child { font-weight: 700; text-align: right; }

    .tv-screen { background: #0F172A; color: #FFFFFF; min-height: 86vh; padding: 32px 24px; }
    .tv-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; margin-top: 24px; }
    .tv-card { border: 2px solid #334155; border-radius: 10px; padding: 26px; background: #1E293B; }

    .hidden { display: none !important; }
    .alert { padding: 10px 14px; border-radius: 6px; font-size: 13px; margin-bottom: 14px; background: #E0F2FE; border: 1px solid #7DD3FC; color: #0369A1; }

    footer { background: var(--bg-white); border-top: 1px solid var(--border); padding: 20px 0; margin-top: 52px; font-size: 12.5px; color: var(--muted); }

    @media (max-width: 1024px) {
      .hero-layout, .steps-bar, .poli-grid, .doc-grid, .form-grid, .form-grid-3, .metric-strip, .tv-grid { grid-template-columns: 1fr; }
    }

    @media print {
      body * { visibility: hidden; }
      #receiptModal, #receiptModal *, #admin-sec-reports, #admin-sec-reports * { visibility: visible; }
      #receiptModal { position: fixed; inset: 0; background: #fff; padding: 0; }
      .no-print { display: none !important; }
    }
  </style>
</head>
<body>

<div class="top-strip">
  <div class="container">
    <div><span class="status-dot"></span>Pendaftaran Online & Poliklinik Buka • Jl. Meranti Sehat No. 18</div>
    <div class="mono">Telp. (0541) 778-900 • Operasional: Senin–Sabtu, 08.00–17.00 WITA</div>
  </div>
</div>

<header>
  <div class="header-top">
    <div class="brand" onclick="handleBrandClick()">
      <div class="brand-icon">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round">
          <path d="M12 5v14M5 12h14"/>
        </svg>
      </div>
      <div>
        <div class="brand-title">Klinik Pratama & Spesialis Hijau</div>
        <div class="brand-sub" id="brandSub">Sistem Reservasi Dokter, Antrean Poliklinik & Rekam Medis</div>
      </div>
    </div>

    <div style="display:flex; align-items:center; gap:8px; flex-wrap:wrap;" id="authArea">
      <button class="btn btn-outline btn-sm" onclick="openAuthModal('login')">Masuk Akun</button>
      <button class="btn btn-success btn-sm" onclick="openAuthModal('register')">Daftar Pasien Baru</button>
    </div>
  </div>

  <!-- BAR TOMBOL NAVIGASI BERWARNA -->
  <div class="nav-ribbon">
    <!-- Navigasi Pasien / Publik -->
    <nav class="nav-btn-row" id="publicNav">
      <button type="button" class="nav-pill active" onclick="showView('home')" id="nav-home">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M3 9l9-7 9 7v11a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/></svg>
        Beranda & Dokter
      </button>
      <button type="button" class="nav-pill" onclick="showView('services')" id="nav-services">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2"/><rect x="9" y="3" width="6" height="4" rx="1"/></svg>
        Tarif & Layanan Poli
      </button>
      <button type="button" class="nav-pill pill-teal" onclick="goToBooking()" id="nav-booking">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 5v14M5 12h14"/></svg>
        Buat Reservasi Online
      </button>
      <button type="button" class="nav-pill pill-indigo" onclick="goToPatientDash()" id="nav-patient">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>
        Antrean & Riwayat Saya
      </button>
      <button type="button" class="nav-pill pill-amber" onclick="showView('tv')" id="nav-tv">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2"><rect x="2" y="3" width="20" height="14" rx="2"/><line x1="8" y1="21" x2="16" y2="21"/><line x1="12" y1="17" x2="12" y2="21"/></svg>
        Layar Antrean TV
      </button>
    </nav>

    <!-- Navigasi Dokter -->
    <nav class="nav-btn-row hidden" id="doctorTopNav">
      <button type="button" class="nav-pill active" onclick="showView('doctor')" id="dnav-schedule">Jadwal Pasien Hari Ini</button>
      <button type="button" class="nav-pill pill-amber" onclick="showView('tv')" id="dnav-tv">Layar Antrean TV</button>
    </nav>

    <!-- Navigasi Admin / Resepsionis -->
    <nav class="nav-btn-row hidden" id="adminTopNav">
      <button type="button" class="nav-pill active" onclick="switchAdminSection('dashboard')" id="anav-dashboard">Dashboard</button>
      <button type="button" class="nav-pill pill-teal" onclick="switchAdminSection('walkin')" id="anav-walkin">+ Pendaftaran Loket</button>
      <button type="button" class="nav-pill" onclick="switchAdminSection('reservations')" id="anav-reservations">Kelola Reservasi</button>
      <button type="button" class="nav-pill" onclick="switchAdminSection('patients')" id="anav-patients">Data Pasien</button>
      <button type="button" class="nav-pill" onclick="switchAdminSection('doctors')" id="anav-doctors">Dokter & Jadwal</button>
      <button type="button" class="nav-pill pill-indigo" onclick="switchAdminSection('records')" id="anav-records">Rekam Medis</button>
      <button type="button" class="nav-pill" onclick="switchAdminSection('services')" id="anav-services">Poli & Layanan</button>
      <button type="button" class="nav-pill" onclick="switchAdminSection('users')" id="anav-users">User & Role</button>
      <button type="button" class="nav-pill pill-amber" onclick="switchAdminSection('reports')" id="anav-reports">Laporan & Ekspor</button>
    </nav>
  </div>
</header>

<!-- ==================== VIEW 1: BERANDA UTAMA ==================== -->
<main id="view-home">
  <div class="container page-wrap">

    <!-- Hero Portal + Monitor Antrean -->
    <div class="hero-layout">
      <div class="hero-card">
        <div>
          <div class="hero-badge">Layanan Poliklinik Umum & Spesialis</div>
          <h1>Pendaftaran Konsultasi Dokter & Pemantauan Antrean Real-Time</h1>
          <p>
            Pilih poli tujuan, cek slot jam praktik dokter yang masih tersedia hari ini atau hari berikutnya, dan pantau giliran nomor antrean ruang periksa secara langsung.
          </p>
          <div style="display:flex; gap:10px; flex-wrap:wrap;">
            <button class="btn btn-success" onclick="goToBooking()">Buat Janji Periksa Sekarang</button>
            <button class="btn" style="background:rgba(255,255,255,0.16); color:#fff; border-color:rgba(255,255,255,0.3);" onclick="goToPatientDash()">Cek Status Antrean Saya</button>
          </div>
        </div>

        <div class="hero-stats">
          <div>
            <div class="hstat-num">4 Poliklinik</div>
            <div class="hstat-lbl">Umum, Gigi, Anak, Kandungan</div>
          </div>
          <div>
            <div class="hstat-num">Slot 30 Menit</div>
            <div class="hstat-lbl">Terjadwal & Bebas Bentrok</div>
          </div>
          <div>
            <div class="hstat-num">EMR Digital</div>
            <div class="hstat-lbl">Riwayat Medis & Resep Tersimpan</div>
          </div>
        </div>
      </div>

      <div class="monitor-card">
        <div class="monitor-head">
          <div>
            <div style="font-weight:800; color:var(--navy); font-size:15px;">Monitor Antrean Ruang Periksa</div>
            <div style="font-size:11.5px; color:var(--muted);">Status panggilan pasien tiap poli</div>
          </div>
          <span class="tag tag-DIPERIKSA">● LANGSUNG</span>
        </div>
        <div class="monitor-body" id="publicQueueList">
          <div style="color:var(--muted);">Memuat data antrean...</div>
        </div>
      </div>
    </div>

    <!-- Alur Pendaftaran 4 Langkah -->
    <div class="steps-bar">
      <div class="step-card">
        <div class="step-num">1</div>
        <div>
          <div style="font-weight:700; font-size:13.5px;">Pilih Poli & Dokter</div>
          <div style="font-size:12px; color:var(--muted);">Sesuaikan dengan keluhan dan jadwal praktik dokter.</div>
        </div>
      </div>
      <div class="step-card">
        <div class="step-num">2</div>
        <div>
          <div style="font-weight:700; font-size:13.5px;">Tentukan Jam Kosong</div>
          <div style="font-size:12px; color:var(--muted);">Sistem otomatis mengunci slot yang sudah dipesan.</div>
        </div>
      </div>
      <div class="step-card">
        <div class="step-num">3</div>
        <div>
          <div style="font-weight:700; font-size:13.5px;">Terima Nomor Antrean</div>
          <div style="font-size:12px; color:var(--muted);">Kode booking dan tiket antrean terbit seketika.</div>
        </div>
      </div>
      <div class="step-card">
        <div class="step-num">4</div>
        <div>
          <div style="font-weight:700; font-size:13.5px;">Pantau Giliran Masuk</div>
          <div style="font-size:12px; color:var(--muted);">Lihat sisa antrean di depan Anda sebelum datang.</div>
        </div>
      </div>
    </div>

    <!-- Pilihan Cepat 4 Poliklinik -->
    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
      <h2 style="font-size:18px; font-weight:800; color:var(--navy);">Layanan Poliklinik</h2>
      <button class="btn btn-outline btn-sm" onclick="showView('services')">Lihat Daftar Tarif Lengkap →</button>
    </div>
    <div class="poli-grid">
      <div class="poli-card">
        <div>
          <span class="tag tag-DIPERIKSA" style="margin-bottom:6px;">POLI 01</span>
          <h3 style="font-size:16px; font-weight:700; color:var(--ink);">Poli Umum</h3>
          <p style="font-size:12.5px; color:var(--muted); margin-top:4px;">Pemeriksaan kesehatan umum, surat keterangan sehat, cek gula darah & kolesterol.</p>
        </div>
        <button class="btn btn-primary btn-sm" onclick="quickBookByPoli('Poli Umum')">Daftar Poli Umum</button>
      </div>
      <div class="poli-card">
        <div>
          <span class="tag tag-HADIR" style="margin-bottom:6px;">POLI 02</span>
          <h3 style="font-size:16px; font-weight:700; color:var(--ink);">Poli Gigi & Mulut</h3>
          <p style="font-size:12.5px; color:var(--muted); margin-top:4px;">Pembersihan karang gigi (scaling), penambalan estetik, dan konsultasi gigi.</p>
        </div>
        <button class="btn btn-primary btn-sm" onclick="quickBookByPoli('Poli Gigi')">Daftar Poli Gigi</button>
      </div>
      <div class="poli-card">
        <div>
          <span class="tag tag-DIKONFIRMASI" style="margin-bottom:6px;">POLI 03</span>
          <h3 style="font-size:16px; font-weight:700; color:var(--ink);">Poli Anak</h3>
          <p style="font-size:12.5px; color:var(--muted); margin-top:4px;">Konsultasi kesehatan anak, imunisasi dasar & lanjutan, serta pemantauan tumbuh kembang.</p>
        </div>
        <button class="btn btn-primary btn-sm" onclick="quickBookByPoli('Poli Anak')">Daftar Poli Anak</button>
      </div>
      <div class="poli-card">
        <div>
          <span class="tag tag-MENUNGGU" style="margin-bottom:6px;">POLI 04</span>
          <h3 style="font-size:16px; font-weight:700; color:var(--ink);">Poli Kandungan</h3>
          <p style="font-size:12.5px; color:var(--muted); margin-top:4px;">Pemeriksaan kehamilan rutin (ANC), USG 4D, dan konsultasi kesehatan reproduksi.</p>
        </div>
        <button class="btn btn-primary btn-sm" onclick="quickBookByPoli('Poli Kandungan')">Daftar Poli Kandungan</button>
      </div>
    </div>

    <!-- Direktori Dokter & Filter -->
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:14px;">
      <div>
        <h2 style="font-size:18px; font-weight:800; color:var(--navy);">Direktori Dokter & Jadwal Praktik</h2>
        <div style="font-size:12.5px; color:var(--muted);">Pilih dokter untuk langsung melihat ketersediaan slot jam periksa</div>
      </div>
      <div style="display:flex; gap:8px; align-items:center;">
        <select id="filterHomePoli" onchange="renderDoctorCards()" style="width:auto; padding:7px 12px;">
          <option value="">Semua Poliklinik</option>
          <option value="Poli Umum">Poli Umum</option>
          <option value="Poli Gigi">Poli Gigi</option>
          <option value="Poli Anak">Poli Anak</option>
          <option value="Poli Kandungan">Poli Kandungan</option>
        </select>
      </div>
    </div>
    <div class="doc-grid" id="doctorCatalog"></div>

  </div>
</main>

<!-- ==================== VIEW: LAYAR ANTREAN TV ==================== -->
<main id="view-tv" class="hidden">
  <div class="tv-screen">
    <div class="container">
      <div style="display:flex; justify-content:space-between; align-items:center; border-bottom:1px solid #334155; padding-bottom:16px;">
        <div>
          <div class="mono" style="font-size:12px; color:#38BDF8;">DISPLAY ANTREAN RUANG TUNGGU</div>
          <h1 style="font-size:32px; font-weight:800;">KLINIK HIJAU — PANGGILAN PASIEN</h1>
        </div>
        <div style="text-align:right;">
          <div class="mono" id="tvClock" style="font-size:28px; font-weight:700; color:#FBBF24;">--:--:--</div>
          <button class="btn btn-ghost btn-sm" style="margin-top:6px;" onclick="handleBrandClick()">Tutup Layar TV</button>
        </div>
      </div>
      <div class="tv-grid" id="tvQueueGrid"></div>
    </div>
  </div>
</main>

<!-- ==================== VIEW: LAYANAN & TARIF ==================== -->
<main id="view-services" class="hidden">
  <div class="container page-wrap">
    <div class="panel">
      <div class="panel-head">
        <div class="panel-title">Daftar Tarif Tindakan & Layanan Poliklinik</div>
        <button class="btn btn-success btn-sm" onclick="goToBooking()">+ Buat Reservasi</button>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Kode</th>
              <th>Poli</th>
              <th>Nama Layanan</th>
              <th>Estimasi Durasi</th>
              <th>Tarif</th>
              <th>Keterangan</th>
            </tr>
          </thead>
          <tbody id="publicServicesBody"></tbody>
        </table>
      </div>
    </div>
  </div>
</main>

<!-- ==================== VIEW: FORM RESERVASI PASIEN ==================== -->
<main id="view-booking" class="hidden">
  <div class="container page-wrap" style="max-width:820px;">
    <div class="panel">
      <div class="panel-head">
        <div class="panel-title">Formulir Pendaftaran Kunjungan Pasien</div>
        <button class="btn btn-ghost btn-sm" onclick="showView('home')">Kembali</button>
      </div>
      <div class="panel-body">
        <form id="bookingForm" onsubmit="submitBooking(event)">
          <div class="form-grid">
            <div class="form-group">
              <label>Nama Lengkap Pasien *</label>
              <input type="text" id="bookName" required placeholder="Nama sesuai KTP" />
            </div>
            <div class="form-group">
              <label>Nomor HP / WhatsApp *</label>
              <input type="tel" id="bookPhone" required placeholder="0812xxxxxxxx" />
            </div>
          </div>

          <div class="form-grid">
            <div class="form-group">
              <label>Poli Tujuan *</label>
              <select id="bookPoli" required onchange="onPoliChange('bookPoli', 'bookDoctor', 'bookDate', 'slotContainer', 'bookSlot')">
                <option value="">-- Pilih Poli --</option>
                <option value="Poli Umum">Poli Umum</option>
                <option value="Poli Gigi">Poli Gigi</option>
                <option value="Poli Anak">Poli Anak</option>
                <option value="Poli Kandungan">Poli Kandungan</option>
              </select>
            </div>
            <div class="form-group">
              <label>Dokter Pemeriksa *</label>
              <select id="bookDoctor" required onchange="loadSlotsGeneric('bookDoctor', 'bookDate', 'slotContainer', 'bookSlot')">
                <option value="">-- Pilih Poli Terlebih Dahulu --</option>
              </select>
            </div>
          </div>

          <div class="form-group">
            <label>Tanggal Kunjungan *</label>
            <input type="date" id="bookDate" required onchange="loadSlotsGeneric('bookDoctor', 'bookDate', 'slotContainer', 'bookSlot')" />
          </div>

          <div class="form-group">
            <label>Pilih Slot Jam Tersedia (Real-Time) *</label>
            <div id="slotContainer" class="slot-grid">
              <span style="font-size:13px; color:var(--muted); grid-column:1/-1;">Pilih poli, dokter, dan tanggal kunjungan untuk melihat jam yang tersedia.</span>
            </div>
            <input type="hidden" id="bookSlot" required />
          </div>

          <div class="form-group">
            <label>Keluhan Singkat *</label>
            <textarea id="bookComplaint" rows="3" required placeholder="Tuliskan keluhan utama yang dirasakan..."></textarea>
          </div>

          <div style="display:flex; justify-content:flex-end; gap:10px; padding-top:12px; border-top:1px solid var(--border-soft);">
            <button type="button" class="btn btn-ghost" onclick="showView('home')">Batal</button>
            <button type="submit" class="btn btn-success">Simpan & Terbitkan Nomor Antrean</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</main>

<!-- ==================== VIEW: DASHBOARD PASIEN ==================== -->
<main id="view-patient" class="hidden">
  <div class="container page-wrap">
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px; margin-bottom:18px;">
      <div>
        <h2 style="font-size:22px; font-weight:800; color:var(--navy);">Portal Pasien — Antrean, Riwayat & Rekam Medis</h2>
      </div>
      <div style="display:flex; gap:8px;">
        <button class="btn btn-outline btn-sm" onclick="openProfileModal()">Edit Profil Pasien</button>
        <button class="btn btn-success btn-sm" onclick="showView('booking')">+ Buat Reservasi Baru</button>
      </div>
    </div>

    <div id="patientQueueBanner"></div>

    <div class="panel">
      <div class="panel-head">
        <div class="panel-title">Riwayat & Status Reservasi</div>
      </div>
      <div class="panel-body" id="patientReservationsList" style="display:flex; flex-direction:column; gap:12px;"></div>
    </div>

    <div class="panel">
      <div class="panel-head">
        <div class="panel-title">Catatan Rekam Medis Elektronik</div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Tanggal</th>
              <th>Poli & Dokter</th>
              <th>Keluhan</th>
              <th>Diagnosis</th>
              <th>Tindakan & Resep</th>
            </tr>
          </thead>
          <tbody id="patientRecordsBody"></tbody>
        </table>
      </div>
    </div>
  </div>
</main>

<!-- ==================== VIEW: PORTAL DOKTER ==================== -->
<main id="view-doctor" class="hidden">
  <div class="container page-wrap">
    <div class="panel">
      <div class="panel-head">
        <div class="panel-title">Jadwal Pemeriksaan Pasien Hari Ini</div>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>No. Antrean</th>
              <th>Tanggal & Jam</th>
              <th>Nama Pasien</th>
              <th>Keluhan</th>
              <th>Status</th>
              <th>Tindakan Pemeriksaan</th>
            </tr>
          </thead>
          <tbody id="doctorPatientsBody"></tbody>
        </table>
      </div>
    </div>
  </div>
</main>

<!-- ==================== VIEW: WORKSPACE ADMIN / RESEPSIONIS ==================== -->
<main id="view-admin" class="hidden">
  <div class="container page-wrap">

    <!-- SECTION A: DASHBOARD -->
    <div id="admin-sec-dashboard">
      <div class="metric-strip" id="adminDashMetrics"></div>

      <div class="panel">
        <div class="panel-head">
          <div class="panel-title">Antrean Aktif Berjalan Hari Ini</div>
          <button class="btn btn-success btn-sm" onclick="switchAdminSection('walkin')">+ Pendaftaran Pasien Loket</button>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Antrean</th>
                <th>Tanggal & Jam</th>
                <th>Nama Pasien</th>
                <th>Poli & Dokter</th>
                <th>Status</th>
                <th>Aksi Cepat</th>
              </tr>
            </thead>
            <tbody id="adminDashRecentBody"></tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- SECTION B: PENDAFTARAN LOKET -->
    <div id="admin-sec-walkin" class="hidden">
      <div class="panel" style="max-width:860px;">
        <div class="panel-head">
          <div class="panel-title">Input Pendaftaran Pasien & Antrean Loket</div>
        </div>
        <div class="panel-body">
          <form id="walkinForm" onsubmit="submitWalkin(event)">
            <div class="form-grid">
              <div class="form-group">
                <label>Nama Lengkap Pasien *</label>
                <input type="text" id="wkName" required placeholder="Nama pasien" />
              </div>
              <div class="form-group">
                <label>Nomor HP / WhatsApp *</label>
                <input type="tel" id="wkPhone" required placeholder="0812xxxxxxxx" />
              </div>
            </div>

            <div class="form-grid">
              <div class="form-group">
                <label>NIK (Opsional)</label>
                <input type="text" id="wkNik" placeholder="16 digit NIK" />
              </div>
              <div class="form-group">
                <label>Alamat Domisili</label>
                <input type="text" id="wkAddress" placeholder="Alamat lengkap" />
              </div>
            </div>

            <div class="form-grid-3">
              <div class="form-group">
                <label>Poli Tujuan *</label>
                <select id="wkPoli" required onchange="onPoliChange('wkPoli', 'wkDoctor', 'wkDate', 'wkSlotContainer', 'wkSlot')">
                  <option value="">-- Pilih Poli --</option>
                  <option value="Poli Umum">Poli Umum</option>
                  <option value="Poli Gigi">Poli Gigi</option>
                  <option value="Poli Anak">Poli Anak</option>
                  <option value="Poli Kandungan">Poli Kandungan</option>
                </select>
              </div>
              <div class="form-group">
                <label>Dokter *</label>
                <select id="wkDoctor" required onchange="loadSlotsGeneric('wkDoctor', 'wkDate', 'wkSlotContainer', 'wkSlot')">
                  <option value="">-- Pilih Poli --</option>
                </select>
              </div>
              <div class="form-group">
                <label>Tanggal Periksa *</label>
                <input type="date" id="wkDate" required onchange="loadSlotsGeneric('wkDoctor', 'wkDate', 'wkSlotContainer', 'wkSlot')" />
              </div>
            </div>

            <div class="form-group">
              <label>Pilih Slot Jam *</label>
              <div id="wkSlotContainer" class="slot-grid">
                <span style="font-size:13px; color:var(--muted); grid-column:1/-1;">Pilih poli, dokter, dan tanggal untuk memuat slot jam.</span>
              </div>
              <input type="hidden" id="wkSlot" required />
            </div>

            <div class="form-group">
              <label>Keluhan Pasien *</label>
              <textarea id="wkComplaint" rows="2" required placeholder="Keluhan utama pasien..."></textarea>
            </div>

            <button type="submit" class="btn btn-success">Simpan & Cetak Nomor Antrean</button>
          </form>
        </div>
      </div>
    </div>

    <!-- SECTION C: DATA PASIEN -->
    <div id="admin-sec-patients" class="hidden">
      <div class="panel">
        <div class="panel-head">
          <div class="panel-title">Master Data Pasien Terdaftar</div>
          <button class="btn btn-success btn-sm" onclick="switchAdminSection('walkin')">+ Tambah Pasien</button>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>No. RM</th>
                <th>Nama Pasien</th>
                <th>NIK</th>
                <th>No. HP & Email</th>
                <th>Alamat</th>
                <th>Kunjungan</th>
                <th>Aksi</th>
              </tr>
            </thead>
            <tbody id="adminPatientsBody"></tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- SECTION D: DOKTER & JADWAL -->
    <div id="admin-sec-doctors" class="hidden">
      <div class="panel">
        <div class="panel-head"><div class="panel-title">Tambah Dokter & Jadwal Praktik</div></div>
        <div class="panel-body">
          <form onsubmit="submitNewDoctor(event)">
            <div class="form-grid-3">
              <div class="form-group">
                <label>Nama & Gelar Dokter *</label>
                <input type="text" id="docNewName" required placeholder="dr. Nama Dokter, Sp.PD" />
              </div>
              <div class="form-group">
                <label>Poli *</label>
                <select id="docNewPoli" required>
                  <option value="Poli Umum">Poli Umum</option>
                  <option value="Poli Gigi">Poli Gigi</option>
                  <option value="Poli Anak">Poli Anak</option>
                  <option value="Poli Kandungan">Poli Kandungan</option>
                </select>
              </div>
              <div class="form-group">
                <label>Spesialisasi *</label>
                <input type="text" id="docNewSpec" required placeholder="Spesialis Penyakit Dalam" />
              </div>
            </div>
            <div class="form-grid-3">
              <div class="form-group">
                <label>Jam Mulai *</label>
                <input type="time" id="docNewStart" value="08:00" required />
              </div>
              <div class="form-group">
                <label>Jam Selesai *</label>
                <input type="time" id="docNewEnd" value="16:00" required />
              </div>
              <div class="form-group">
                <label>Tanggal Cuti / Libur (Pisah Koma)</label>
                <input type="text" id="docNewOff" placeholder="2026-12-25, 2026-12-26" />
              </div>
            </div>
            <div class="form-group">
              <label>Keterangan Singkat</label>
              <input type="text" id="docNewBio" placeholder="Keterangan jadwal atau fokus layanan..." />
            </div>
            <button type="submit" class="btn btn-primary btn-sm">Simpan Data Dokter</button>
          </form>
        </div>
      </div>

      <div class="panel">
        <div class="panel-head"><div class="panel-title">Daftar Dokter & Jadwal Praktik</div></div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Dokter</th>
                <th>Poli</th>
                <th>Jam Praktik</th>
                <th>Tanggal Cuti / Libur</th>
                <th>Rating</th>
                <th>Aksi</th>
              </tr>
            </thead>
            <tbody id="adminDoctorsBody"></tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- SECTION E: KELOLA RESERVASI -->
    <div id="admin-sec-reservations" class="hidden">
      <div class="panel">
        <div class="panel-head"><div class="panel-title">Manajemen Reservasi & Antrean Pasien</div></div>
        <div class="panel-body">
          <div style="display:flex; gap:12px; flex-wrap:wrap; align-items:flex-end; margin-bottom:16px;">
            <div style="min-width:170px;">
              <label>Filter Tanggal</label>
              <input type="date" id="adminDateFilter" onchange="loadAdminReservations()" />
            </div>
            <div style="min-width:170px;">
              <label>Filter Poli</label>
              <select id="adminPoliFilter" onchange="loadAdminReservations()">
                <option value="">Semua Poli</option>
                <option value="Poli Umum">Poli Umum</option>
                <option value="Poli Gigi">Poli Gigi</option>
                <option value="Poli Anak">Poli Anak</option>
                <option value="Poli Kandungan">Poli Kandungan</option>
              </select>
            </div>
            <button class="btn btn-outline btn-sm" onclick="setTodayAdminFilter()">Hari Ini</button>
            <button class="btn btn-ghost btn-sm" onclick="resetAdminFilter()">Semua Tanggal</button>
          </div>

          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Antrean & Kode</th>
                  <th>Jadwal</th>
                  <th>Pasien</th>
                  <th>Poli & Dokter</th>
                  <th>Status & Pembayaran</th>
                  <th>Tindakan Resepsionis</th>
                </tr>
              </thead>
              <tbody id="adminTableBody"></tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

    <!-- SECTION F: REKAM MEDIS -->
    <div id="admin-sec-records" class="hidden">
      <div class="panel">
        <div class="panel-head"><div class="panel-title">Input Rekam Medis Elektronik</div></div>
        <div class="panel-body">
          <form onsubmit="submitMedicalRecord(event)">
            <div class="form-grid-3">
              <div class="form-group">
                <label>Nama Pasien *</label>
                <input type="text" id="rmPatientName" required placeholder="Nama pasien" />
              </div>
              <div class="form-group">
                <label>No. HP Pasien</label>
                <input type="text" id="rmPatientPhone" placeholder="0812xxxxxxxx" />
              </div>
              <div class="form-group">
                <label>Tanggal Periksa *</label>
                <input type="date" id="rmVisitDate" required />
              </div>
            </div>
            <div class="form-grid">
              <div class="form-group">
                <label>Poli *</label>
                <select id="rmPoli" required>
                  <option value="Poli Umum">Poli Umum</option>
                  <option value="Poli Gigi">Poli Gigi</option>
                  <option value="Poli Anak">Poli Anak</option>
                  <option value="Poli Kandungan">Poli Kandungan</option>
                </select>
              </div>
              <div class="form-group">
                <label>Dokter Pemeriksa *</label>
                <input type="text" id="rmDoctorName" required placeholder="dr. Aruna Wijaya" />
              </div>
            </div>
            <div class="form-grid">
              <div class="form-group">
                <label>Keluhan *</label>
                <input type="text" id="rmComplaint" required />
              </div>
              <div class="form-group">
                <label>Diagnosis Medis *</label>
                <input type="text" id="rmDiagnosis" required />
              </div>
            </div>
            <div class="form-grid">
              <div class="form-group">
                <label>Tindakan Medis *</label>
                <input type="text" id="rmTreatment" required />
              </div>
              <div class="form-group">
                <label>Resep Obat</label>
                <input type="text" id="rmPrescription" />
              </div>
            </div>
            <button type="submit" class="btn btn-primary btn-sm">Simpan Rekam Medis</button>
          </form>
        </div>
      </div>

      <div class="panel">
        <div class="panel-head"><div class="panel-title">Arsip Rekam Medis Pasien</div></div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Tanggal</th>
                <th>Pasien</th>
                <th>Poli & Dokter</th>
                <th>Diagnosis</th>
                <th>Tindakan & Resep</th>
                <th>Aksi</th>
              </tr>
            </thead>
            <tbody id="adminRecordsBody"></tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- SECTION G: POLI & LAYANAN -->
    <div id="admin-sec-services" class="hidden">
      <div class="panel">
        <div class="panel-head"><div class="panel-title">Tambah Layanan & Tarif Baru</div></div>
        <div class="panel-body">
          <form onsubmit="submitNewService(event)">
            <div class="form-grid-3">
              <div class="form-group">
                <label>Kode Layanan *</label>
                <input type="text" id="srvCode" required placeholder="LYN-07" />
              </div>
              <div class="form-group">
                <label>Nama Layanan *</label>
                <input type="text" id="srvName" required placeholder="Pemeriksaan EKG" />
              </div>
              <div class="form-group">
                <label>Poli *</label>
                <select id="srvPoli" required>
                  <option value="Poli Umum">Poli Umum</option>
                  <option value="Poli Gigi">Poli Gigi</option>
                  <option value="Poli Anak">Poli Anak</option>
                  <option value="Poli Kandungan">Poli Kandungan</option>
                </select>
              </div>
            </div>
            <div class="form-grid-3">
              <div class="form-group">
                <label>Tarif (Rp) *</label>
                <input type="number" id="srvPrice" required placeholder="150000" />
              </div>
              <div class="form-group">
                <label>Durasi (Menit)</label>
                <input type="number" id="srvDuration" value="30" required />
              </div>
              <div class="form-group">
                <label>Deskripsi</label>
                <input type="text" id="srvDesc" placeholder="Keterangan layanan..." />
              </div>
            </div>
            <button type="submit" class="btn btn-primary btn-sm">Tambah Layanan</button>
          </form>
        </div>
      </div>

      <div class="panel">
        <div class="panel-head"><div class="panel-title">Daftar Layanan Aktif</div></div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Kode</th>
                <th>Poli</th>
                <th>Layanan</th>
                <th>Durasi</th>
                <th>Tarif</th>
                <th>Aksi</th>
              </tr>
            </thead>
            <tbody id="adminServicesBody"></tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- SECTION H: USER & ROLE -->
    <div id="admin-sec-users" class="hidden">
      <div class="panel">
        <div class="panel-head"><div class="panel-title">Manajemen Pengguna & Hak Akses</div></div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>ID</th>
                <th>Nama Pengguna</th>
                <th>Email</th>
                <th>No. HP</th>
                <th>Role Aktif</th>
                <th>Ubah Hak Akses</th>
              </tr>
            </thead>
            <tbody id="adminUsersBody"></tbody>
          </table>
        </div>
      </div>
    </div>

    <!-- SECTION I: LAPORAN PERIODIK -->
    <div id="admin-sec-reports" class="hidden">
      <div class="panel">
        <div class="panel-head">
          <div class="panel-title">Laporan Kunjungan & Pendapatan per Periode</div>
          <div style="display:flex; gap:8px;">
            <button class="btn btn-success btn-sm" onclick="downloadExcelCsv()">Ekspor Excel (CSV)</button>
            <button class="btn btn-primary btn-sm" onclick="window.print()">Cetak / Simpan PDF</button>
          </div>
        </div>
        <div class="panel-body">
          <div style="display:flex; gap:12px; flex-wrap:wrap; margin-bottom:18px;">
            <div>
              <label>Dari Tanggal</label>
              <input type="date" id="reportStart" onchange="loadPeriodicReport()" />
            </div>
            <div>
              <label>Sampai Tanggal</label>
              <input type="date" id="reportEnd" onchange="loadPeriodicReport()" />
            </div>
          </div>

          <div class="metric-strip" id="reportSummaryCards"></div>

          <h3 style="font-size:15px; font-weight:700; margin-bottom:8px;">Rekapitulasi per Poli</h3>
          <div class="table-wrap" style="margin-bottom:22px;">
            <table>
              <thead>
                <tr>
                  <th>Poli Layanan</th>
                  <th>Total Kunjungan</th>
                  <th>Selesai Diperiksa</th>
                  <th>Pendapatan Lunas</th>
                </tr>
              </thead>
              <tbody id="reportPoliBody"></tbody>
            </table>
          </div>

          <h3 style="font-size:15px; font-weight:700; margin-bottom:8px;">Rincian Kunjungan Pasien</h3>
          <div class="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Tanggal & Jam</th>
                  <th>No. Antrean</th>
                  <th>Nama Pasien</th>
                  <th>Poli</th>
                  <th>Dokter</th>
                  <th>Status</th>
                  <th>Pembayaran</th>
                </tr>
              </thead>
              <tbody id="reportDetailBody"></tbody>
            </table>
          </div>
        </div>
      </div>
    </div>

  </div>
</main>

<!-- ==================== MODAL LOGIN / REGISTER ==================== -->
<div class="modal-backdrop" id="authModal">
  <div class="modal-box">
    <div class="modal-head">
      <strong id="authModalTitle">Masuk Akun</strong>
      <button class="btn btn-ghost btn-sm" onclick="closeModal('authModal')">✕</button>
    </div>
    <div class="modal-body">
      <div id="authNotice" class="alert hidden"></div>

      <form id="authForm" onsubmit="submitAuth(event)">
        <div class="form-group hidden" id="regNameGroup">
          <label>Nama Lengkap</label>
          <input type="text" id="authName" placeholder="Nama lengkap pasien" />
        </div>
        <div class="form-group hidden" id="regPhoneGroup">
          <label>Nomor HP / WhatsApp</label>
          <input type="tel" id="authPhone" placeholder="0812xxxxxxxx" />
        </div>
        <div class="form-group">
          <label>Alamat Email</label>
          <input type="email" id="authEmail" required placeholder="nama@email.com" />
        </div>
        <div class="form-group">
          <label>Kata Sandi</label>
          <input type="password" id="authPassword" required placeholder="Minimal 6 karakter" />
        </div>
        <button type="submit" class="btn btn-primary" style="width:100%;" id="authSubmitBtn">Masuk</button>
      </form>

      <div style="margin-top:12px; padding-top:12px; border-top:1px solid var(--border-soft);">
        <button type="button" class="btn btn-outline" style="width:100%;" onclick="loginWithGooglePrompt()">
          Masuk dengan Akun Google
        </button>
      </div>

      <p style="text-align:center; font-size:13px; color:var(--muted); margin-top:14px;">
        <span id="authSwitchText">Belum terdaftar sebagai pasien?</span>
        <a href="#" onclick="toggleAuthMode(event)" style="color:var(--navy); font-weight:700;" id="authSwitchLink">Buat Akun</a>
      </p>
    </div>
  </div>
</div>

<!-- ==================== MODAL PROFIL PASIEN ==================== -->
<div class="modal-backdrop" id="profileModal">
  <div class="modal-box">
    <div class="modal-head">
      <strong>Edit Profil & Data Diri Pasien</strong>
      <button class="btn btn-ghost btn-sm" onclick="closeModal('profileModal')">✕</button>
    </div>
    <div class="modal-body">
      <form onsubmit="submitProfileUpdate(event)">
        <div class="form-group">
          <label>Nama Lengkap</label>
          <input type="text" id="profName" required />
        </div>
        <div class="form-group">
          <label>Nomor HP / WhatsApp</label>
          <input type="tel" id="profPhone" required />
        </div>
        <div class="form-group">
          <label>NIK (16 Digit)</label>
          <input type="text" id="profNik" />
        </div>
        <div class="form-group">
          <label>Alamat Domisili</label>
          <textarea id="profAddress" rows="2"></textarea>
        </div>
        <button type="submit" class="btn btn-primary" style="width:100%;">Simpan Profil</button>
      </form>
    </div>
  </div>
</div>

<!-- ==================== MODAL PEMERIKSAAN DOKTER ==================== -->
<div class="modal-backdrop" id="doctorExamModal">
  <div class="modal-box">
    <div class="modal-head">
      <strong>Input Hasil Pemeriksaan Dokter</strong>
      <button class="btn btn-ghost btn-sm" onclick="closeModal('doctorExamModal')">✕</button>
    </div>
    <div class="modal-body">
      <form onsubmit="submitDoctorExam(event)">
        <input type="hidden" id="examResId" />
        <input type="hidden" id="examPatientName" />
        <input type="hidden" id="examPatientPhone" />
        <input type="hidden" id="examPoli" />
        <input type="hidden" id="examDoctorName" />
        <input type="hidden" id="examVisitDate" />
        <input type="hidden" id="examComplaint" />

        <div class="form-group">
          <label>Diagnosis Medis *</label>
          <input type="text" id="examDiagnosis" required placeholder="Contoh: Gastritis Akut / ISPA" />
        </div>
        <div class="form-group">
          <label>Tindakan / Anjuran *</label>
          <textarea id="examTreatment" rows="2" required placeholder="Pemeriksaan fisik, edukasi istirahat..."></textarea>
        </div>
        <div class="form-group">
          <label>Resep Obat</label>
          <textarea id="examPrescription" rows="2" placeholder="Nama obat, dosis, aturan pakai..."></textarea>
        </div>
        <button type="submit" class="btn btn-success" style="width:100%;">Simpan & Tandai Selesai</button>
      </form>
    </div>
  </div>
</div>

<!-- ==================== MODAL RATING DOKTER ==================== -->
<div class="modal-backdrop" id="ratingModal">
  <div class="modal-box">
    <div class="modal-head">
      <strong>Rating & Ulasan Dokter</strong>
      <button class="btn btn-ghost btn-sm" onclick="closeModal('ratingModal')">✕</button>
    </div>
    <div class="modal-body">
      <form onsubmit="submitRating(event)">
        <input type="hidden" id="rateResId" />
        <div class="form-group">
          <label>Penilaian (1 - 5 Bintang)</label>
          <select id="rateScore" required>
            <option value="5">★★★★★ (5 - Sangat Memuaskan)</option>
            <option value="4">★★★★☆ (4 - Baik)</option>
            <option value="3">★★★☆☆ (3 - Cukup)</option>
            <option value="2">★★☆☆☆ (2 - Kurang)</option>
            <option value="1">★☆☆☆☆ (1 - Tidak Memuaskan)</option>
          </select>
        </div>
        <div class="form-group">
          <label>Ulasan Singkat</label>
          <textarea id="rateReview" rows="3" placeholder="Tuliskan ulasan pelayanan dokter..."></textarea>
        </div>
        <button type="submit" class="btn btn-primary" style="width:100%;">Kirim Ulasan</button>
      </form>
    </div>
  </div>
</div>

<!-- ==================== MODAL STRUK & BUKTI PEMBAYARAN ==================== -->
<div class="modal-backdrop" id="receiptModal">
  <div class="modal-box">
    <div class="modal-body">
      <div class="slip-paper" id="receiptContent"></div>
      <div class="no-print" style="display:flex; gap:8px; margin-top:14px; flex-wrap:wrap;">
        <button class="btn btn-primary" style="flex:1;" onclick="window.print()">Cetak Tiket</button>
        <button class="btn btn-outline" style="flex:1;" onclick="closeReceiptAndGoDash()">Selesai</button>
      </div>
    </div>
  </div>
</div>

<!-- ==================== MODAL EDIT / JADWAL ULANG RESERVASI ==================== -->
<div class="modal-backdrop" id="editModal">
  <div class="modal-box">
    <div class="modal-head">
      <strong>Jadwal Ulang / Ubah Data Reservasi</strong>
      <button class="btn btn-ghost btn-sm" onclick="closeModal('editModal')">✕</button>
    </div>
    <div class="modal-body">
      <form onsubmit="submitEditReservation(event)">
        <input type="hidden" id="editId" />
        <div class="form-group">
          <label>Nama Pasien</label>
          <input type="text" id="editName" required />
        </div>
        <div class="form-group">
          <label>Nomor HP</label>
          <input type="tel" id="editPhone" required />
        </div>
        <div class="form-grid">
          <div class="form-group">
            <label>Tanggal Baru</label>
            <input type="date" id="editDate" required />
          </div>
          <div class="form-group">
            <label>Jam Baru (HH:MM)</label>
            <input type="text" id="editSlot" required />
          </div>
        </div>
        <div class="form-group">
          <label>Keluhan</label>
          <textarea id="editComplaint" rows="2" required></textarea>
        </div>
        <div class="form-grid hidden" id="editAdminGroup">
          <div class="form-group">
            <label>Status Reservasi</label>
            <select id="editStatus">
              <option value="MENUNGGU">MENUNGGU</option>
              <option value="DIKONFIRMASI">DIKONFIRMASI</option>
              <option value="HADIR">HADIR</option>
              <option value="DIPERIKSA">DIPERIKSA</option>
              <option value="SELESAI">SELESAI</option>
              <option value="TIDAK_HADIR">TIDAK_HADIR</option>
              <option value="DIBATALKAN">DIBATALKAN</option>
            </select>
          </div>
          <div class="form-group">
            <label>Status Pembayaran</label>
            <select id="editPayment">
              <option value="BELUM_BAYAR">BELUM_BAYAR</option>
              <option value="LUNAS">LUNAS</option>
            </select>
          </div>
        </div>
        <div style="display:flex; justify-content:flex-end; gap:8px; margin-top:12px;">
          <button type="button" class="btn btn-ghost" onclick="closeModal('editModal')">Batal</button>
          <button type="submit" class="btn btn-primary">Simpan Perubahan</button>
        </div>
      </form>
    </div>
  </div>
</div>

<footer>
  <div class="container" style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:10px;">
    <div><strong>Klinik Pratama & Spesialis Hijau</strong> — Pelayanan Rawat Jalan Terpadu</div>
    <div class="mono">Jl. Meranti Sehat No. 18 • Telp. (0541) 778-900</div>
  </div>
</footer>

<script>
  let state = {
    token: localStorage.getItem('kh_token') || null,
    user: JSON.parse(localStorage.getItem('kh_user') || 'null'),
    doctors: [],
    authMode: 'login',
    pendingBookingRedirect: false,
    cachedReservations: []
  };

  function todayStr() {
    const d = new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  }

  function formatRupiah(num) {
    return 'Rp ' + Number(num || 0).toLocaleString('id-ID');
  }

  function getInitials(name) {
    return (name || 'DR').replace(/^dr\.\s*/i, '').split(' ').slice(0, 2).map(w => w[0]).join('').toUpperCase();
  }

  async function api(path, options = {}) {
    const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) };
    if (state.token) headers['Authorization'] = `Bearer ${state.token}`;
    const res = await fetch(path, { ...options, headers });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || 'Terjadi kesalahan sistem.');
    return data;
  }

  function handleBrandClick() {
    if (state.user?.role === 'ADMIN') {
      showView('admin');
      switchAdminSection('dashboard');
    } else if (state.user?.role === 'DOCTOR') {
      showView('doctor');
    } else {
      showView('home');
    }
  }

  function updateNavbar() {
    const authArea = document.getElementById('authArea');
    const publicNav = document.getElementById('publicNav');
    const doctorTopNav = document.getElementById('doctorTopNav');
    const adminTopNav = document.getElementById('adminTopNav');
    const brandSub = document.getElementById('brandSub');

    publicNav.classList.add('hidden');
    doctorTopNav.classList.add('hidden');
    adminTopNav.classList.add('hidden');

    if (state.user && state.user.role === 'ADMIN') {
      adminTopNav.classList.remove('hidden');
      brandSub.textContent = 'Loket Resepsionis, Manajemen Antrean & Rekam Medis';
      authArea.innerHTML = `<span class="user-chip">Petugas: ${state.user.name}</span><button class="btn btn-danger btn-sm" onclick="logout()">Keluar</button>`;
    } else if (state.user && state.user.role === 'DOCTOR') {
      doctorTopNav.classList.remove('hidden');
      brandSub.textContent = 'Ruang Praktik Dokter & Rekam Medis Pasien';
      authArea.innerHTML = `<span class="user-chip">Dokter: ${state.user.name}</span><button class="btn btn-danger btn-sm" onclick="logout()">Keluar</button>`;
    } else if (state.user) {
      publicNav.classList.remove('hidden');
      brandSub.textContent = 'Sistem Reservasi Dokter, Antrean Poliklinik & Rekam Medis';
      authArea.innerHTML = `<span class="user-chip">Pasien: ${state.user.name}</span><button class="btn btn-danger btn-sm" onclick="logout()">Keluar</button>`;
    } else {
      publicNav.classList.remove('hidden');
      brandSub.textContent = 'Sistem Reservasi Dokter, Antrean Poliklinik & Rekam Medis';
      authArea.innerHTML = `<button class="btn btn-outline btn-sm" onclick="openAuthModal('login')">Masuk Akun</button><button class="btn btn-success btn-sm" onclick="openAuthModal('register')">Daftar Pasien Baru</button>`;
    }
  }

  function showView(view) {
    ['home', 'tv', 'services', 'booking', 'patient', 'doctor', 'admin'].forEach(v => {
      document.getElementById(`view-${v}`).classList.add('hidden');
      const navEl = document.getElementById(`nav-${v}`);
      if (navEl) navEl.classList.remove('active');
    });
    document.getElementById(`view-${view}`).classList.remove('hidden');
    const activeNav = document.getElementById(`nav-${view}`);
    if (activeNav) activeNav.classList.add('active');
    window.scrollTo({ top: 0, behavior: 'smooth' });

    if (view === 'home') loadPublicQueue();
    else if (view === 'tv') loadTvBoard();
    else if (view === 'services') loadPublicServices();
    else if (view === 'booking') {
      document.getElementById('bookName').value = state.user?.name || '';
      document.getElementById('bookPhone').value = state.user?.phone || '';
      if (!document.getElementById('bookDate').value) document.getElementById('bookDate').value = todayStr();
    } else if (view === 'patient') loadPatientDashboard();
    else if (view === 'doctor') loadDoctorDashboard();
    else if (view === 'admin') switchAdminSection('dashboard');
  }

  function switchAdminSection(sec) {
    const sections = ['dashboard', 'walkin', 'patients', 'doctors', 'reservations', 'records', 'services', 'users', 'reports'];
    sections.forEach(s => {
      document.getElementById(`admin-sec-${s}`).classList.add('hidden');
      const nav = document.getElementById(`anav-${s}`);
      if (nav) nav.classList.remove('active');
    });
    document.getElementById(`admin-sec-${sec}`).classList.remove('hidden');
    const activeNav = document.getElementById(`anav-${sec}`);
    if (activeNav) activeNav.classList.add('active');

    if (sec === 'dashboard') loadAdminDashboard();
    else if (sec === 'walkin') { if (!document.getElementById('wkDate').value) document.getElementById('wkDate').value = todayStr(); }
    else if (sec === 'patients') loadAdminPatients();
    else if (sec === 'doctors') loadAdminDoctors();
    else if (sec === 'reservations') loadAdminReservations();
    else if (sec === 'records') { document.getElementById('rmVisitDate').value = todayStr(); loadAdminMedicalRecords(); }
    else if (sec === 'services') loadAdminServices();
    else if (sec === 'users') loadAdminUsers();
    else if (sec === 'reports') {
      const t = todayStr();
      document.getElementById('reportStart').value = t.slice(0, 7) + '-01';
      document.getElementById('reportEnd').value = t;
      loadPeriodicReport();
    }
  }

  // --- AUTH ---
  function goToBooking() {
    if (!state.user) {
      state.pendingBookingRedirect = true;
      openAuthModal('login', 'Silakan masuk atau daftar akun pasien terlebih dahulu sebelum membuat reservasi.');
      return;
    }
    showView('booking');
  }

  function goToPatientDash() {
    if (!state.user) {
      openAuthModal('login', 'Masuk untuk melihat tiket antrean, riwayat reservasi, dan rekam medis.');
      return;
    }
    showView('patient');
  }

  function openAuthModal(mode, notice = '') {
    state.authMode = mode;
    const noticeEl = document.getElementById('authNotice');
    if (notice) { noticeEl.textContent = notice; noticeEl.classList.remove('hidden'); }
    else noticeEl.classList.add('hidden');
    renderAuthFormMode();
    document.getElementById('authModal').classList.add('open');
  }

  function closeModal(id) { document.getElementById(id).classList.remove('open'); }
  function toggleAuthMode(e) { e.preventDefault(); state.authMode = state.authMode === 'login' ? 'register' : 'login'; renderAuthFormMode(); }

  function renderAuthFormMode() {
    const isReg = state.authMode === 'register';
    document.getElementById('authModalTitle').textContent = isReg ? 'Registrasi Pasien Baru' : 'Login Sistem Klinik';
    document.getElementById('regNameGroup').classList.toggle('hidden', !isReg);
    document.getElementById('regPhoneGroup').classList.toggle('hidden', !isReg);
    document.getElementById('authSubmitBtn').textContent = isReg ? 'Daftar Akun' : 'Masuk';
    document.getElementById('authSwitchText').textContent = isReg ? 'Sudah punya akun?' : 'Belum punya akun pasien?';
    document.getElementById('authSwitchLink').textContent = isReg ? 'Masuk di sini' : 'Daftar sekarang';
  }

  async function submitAuth(e) {
    e.preventDefault();
    try {
      const email = document.getElementById('authEmail').value;
      const password = document.getElementById('authPassword').value;
      let res;
      if (state.authMode === 'register') {
        res = await api('/api/auth/register', {
          method: 'POST',
          body: JSON.stringify({
            name: document.getElementById('authName').value,
            email,
            phone: document.getElementById('authPhone').value,
            password
          })
        });
      } else {
        res = await api('/api/auth/login', { method: 'POST', body: JSON.stringify({ email, password }) });
      }
      completeAuth(res);
    } catch (err) {
      alert(err.message);
    }
  }

  async function loginWithGooglePrompt() {
    const email = prompt('Masukkan alamat Gmail Anda:', 'pasien.google@gmail.com');
    if (!email) return;
    const name = prompt('Nama Lengkap sesuai akun Google:', 'Pasien Google');
    try {
      const res = await api('/api/auth/google', { method: 'POST', body: JSON.stringify({ email, name }) });
      completeAuth(res);
    } catch (err) {
      alert(err.message);
    }
  }

  function completeAuth(res) {
    state.token = res.token;
    state.user = res.user;
    localStorage.setItem('kh_token', res.token);
    localStorage.setItem('kh_user', JSON.stringify(res.user));
    updateNavbar();
    closeModal('authModal');

    if (res.user.role === 'ADMIN') showView('admin');
    else if (res.user.role === 'DOCTOR') showView('doctor');
    else if (state.pendingBookingRedirect) { state.pendingBookingRedirect = false; showView('booking'); }
    else showView('patient');
  }

  function logout() {
    state.token = null;
    state.user = null;
    localStorage.removeItem('kh_token');
    localStorage.removeItem('kh_user');
    updateNavbar();
    showView('home');
  }

  // --- PROFIL PASIEN ---
  function openProfileModal() {
    if (!state.user) return;
    document.getElementById('profName').value = state.user.name || '';
    document.getElementById('profPhone').value = state.user.phone || '';
    document.getElementById('profNik').value = state.user.nik || '';
    document.getElementById('profAddress').value = state.user.address || '';
    document.getElementById('profileModal').classList.add('open');
  }

  async function submitProfileUpdate(e) {
    e.preventDefault();
    try {
      const res = await api('/api/auth/profile', {
        method: 'PUT',
        body: JSON.stringify({
          name: document.getElementById('profName').value,
          phone: document.getElementById('profPhone').value,
          nik: document.getElementById('profNik').value,
          address: document.getElementById('profAddress').value,
        })
      });
      state.token = res.token;
      state.user = res.user;
      localStorage.setItem('kh_token', res.token);
      localStorage.setItem('kh_user', JSON.stringify(res.user));
      updateNavbar();
      closeModal('profileModal');
      alert('Profil berhasil diperbarui.');
    } catch (err) {
      alert(err.message);
    }
  }

  // --- PUBLIK & DIREKTORI DOKTER ---
  async function loadDoctors() {
    state.doctors = await api('/api/doctors');
    renderDoctorCards();
  }

  function renderDoctorCards() {
    const filterPoli = document.getElementById('filterHomePoli')?.value || '';
    const list = filterPoli ? state.doctors.filter(d => d.poli === filterPoli) : state.doctors;

    document.getElementById('doctorCatalog').innerHTML = list.map(doc => `
      <div class="doc-card">
        <div class="doc-top">
          <div class="doc-avatar">${getInitials(doc.name)}</div>
          <div style="flex:1;">
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; flex-wrap:wrap;">
              <span class="tag tag-DIPERIKSA">${doc.poli}</span>
              <span class="mono" style="font-size:11.5px; font-weight:700; color:#B45309;">★ ${doc.rating_avg} (${doc.rating_count} ulasan)</span>
            </div>
            <h3 style="font-size:17px; font-weight:700; color:var(--ink); margin-top:4px;">${doc.name}</h3>
            <div style="font-size:12.5px; font-weight:600; color:var(--navy-mid);">${doc.specialty}</div>
            <p style="font-size:12.5px; color:var(--muted); margin-top:4px;">${doc.bio}</p>
            ${doc.off_dates ? `<div class="mono" style="font-size:11px; color:var(--rose); margin-top:4px;">Cuti/Libur: ${doc.off_dates}</div>` : ''}
          </div>
        </div>
        <div style="display:flex; justify-content:space-between; align-items:center; padding-top:12px; border-top:1px solid var(--border-soft);">
          <span class="mono" style="font-size:12px; color:var(--muted);">Praktik: <strong>${doc.start_time}–${doc.end_time} WITA</strong></span>
          <button class="btn btn-primary btn-sm" onclick="quickBook('${doc.poli}', ${doc.id})">Pilih Jadwal →</button>
        </div>
      </div>
    `).join('');
  }

  async function loadPublicServices() {
    const list = await api('/api/services');
    document.getElementById('publicServicesBody').innerHTML = list.map(s => `
      <tr>
        <td class="mono">${s.code}</td>
        <td><strong>${s.poli}</strong></td>
        <td>${s.name}</td>
        <td class="mono">${s.duration_minutes} menit</td>
        <td class="mono" style="font-weight:700; color:var(--navy);">${formatRupiah(s.price)}</td>
        <td style="color:var(--muted);">${s.description}</td>
      </tr>
    `).join('');
  }

  function quickBookByPoli(poli) {
    goToBooking();
    if (state.user) {
      document.getElementById('bookPoli').value = poli;
      onPoliChange('bookPoli', 'bookDoctor', 'bookDate', 'slotContainer', 'bookSlot');
    }
  }

  function quickBook(poli, doctorId) {
    goToBooking();
    if (state.user) {
      document.getElementById('bookPoli').value = poli;
      onPoliChange('bookPoli', 'bookDoctor', 'bookDate', 'slotContainer', 'bookSlot');
      document.getElementById('bookDoctor').value = doctorId;
      loadSlotsGeneric('bookDoctor', 'bookDate', 'slotContainer', 'bookSlot');
    }
  }

  async function loadPublicQueue() {
    try {
      const list = await api('/api/queue/live');
      const el = document.getElementById('publicQueueList');
      const polis = ['Poli Umum', 'Poli Gigi', 'Poli Anak', 'Poli Kandungan'];

      el.innerHTML = polis.map(p => {
        const poliItems = list.filter(x => x.poli === p);
        const serving = poliItems.find(x => x.status === 'DIPERIKSA');
        const waitingList = poliItems.filter(x => x.status !== 'DIPERIKSA');

        const badgesHtml = poliItems.length === 0
          ? `<div style="font-size:12px; color:var(--muted); margin-top:4px;">Belum ada reservasi aktif</div>`
          : poliItems.map(item => `
            <div style="display:flex; justify-content:space-between; align-items:center; gap:8px; margin-top:6px; padding-top:6px; border-top:1px dashed var(--border);">
              <span class="mono" style="font-size:12px; font-weight:700; color:var(--navy);">
                ${item.queue_number} • ${item.reservation_date} (${item.slot_time})
              </span>
              <span class="tag tag-${item.status}">${item.status}</span>
            </div>
          `).join('');

        return `
          <div class="queue-item">
            <div style="display:flex; justify-content:space-between; align-items:center;">
              <strong style="color:var(--ink);">${p}</strong>
              <span class="mono" style="font-size:11px; font-weight:700; color:${poliItems.length > 0 ? 'var(--amber-dark)' : 'var(--muted)'};">
                ${serving ? '1 Diperiksa • ' : ''}${waitingList.length} Menunggu
              </span>
            </div>
            ${badgesHtml}
          </div>
        `;
      }).join('');
    } catch (e) {}
  }

  async function loadTvBoard() {
    document.getElementById('tvClock').textContent = new Date().toLocaleTimeString('id-ID');
    const list = await api('/api/queue/live');
    const polis = ['Poli Umum', 'Poli Gigi', 'Poli Anak', 'Poli Kandungan'];
    document.getElementById('tvQueueGrid').innerHTML = polis.map(p => {
      const items = list.filter(x => x.poli === p);
      const current = items.find(x => x.status === 'DIPERIKSA') || items[0];
      return `
        <div class="tv-card">
          <div class="mono" style="font-size:13px; color:#38BDF8; font-weight:700; text-transform:uppercase;">${p}</div>
          <div class="mono" style="font-size:60px; font-weight:700; margin:10px 0; color:#FFFFFF;">
            ${current ? current.queue_number : '—'}
          </div>
          <div style="font-size:16px; color:#CBD5E1;">
            ${current ? `${current.patient_name} (${current.status})` : 'Tidak ada antrean aktif'}
          </div>
        </div>
      `;
    }).join('');
  }

  function onPoliChange(poliId, docId, dateId, slotContainerId, hiddenSlotId) {
    const poli = document.getElementById(poliId).value;
    const docSel = document.getElementById(docId);
    const filtered = state.doctors.filter(d => d.poli === poli);
    docSel.innerHTML = filtered.length
      ? filtered.map(d => `<option value="${d.id}">${d.name} (${d.start_time} - ${d.end_time})</option>`).join('')
      : `<option value="">-- Pilih Poli Terlebih Dahulu --</option>`;
    loadSlotsGeneric(docId, dateId, slotContainerId, hiddenSlotId);
  }

  async function loadSlotsGeneric(docId, dateId, slotContainerId, hiddenSlotId) {
    const doctorId = document.getElementById(docId).value;
    const dateVal = document.getElementById(dateId).value;
    const container = document.getElementById(slotContainerId);
    document.getElementById(hiddenSlotId).value = '';
    if (!doctorId || !dateVal) return;

    container.innerHTML = `<span style="font-size:13px; color:var(--muted);">Memeriksa slot jam...</span>`;
    try {
      const data = await api(`/api/slots?doctor_id=${doctorId}&date=${dateVal}`);
      if (!data.slots || data.slots.length === 0) {
        container.innerHTML = `<span style="font-size:13px; color:var(--rose); grid-column:1/-1;">${data.note || 'Tidak ada slot tersedia.'}</span>`;
        return;
      }
      container.innerHTML = data.slots.map(s => `
        <button type="button" class="slot-btn" ${s.available ? '' : 'disabled'} onclick="selectSlotGeneric(this, '${s.time}', '${slotContainerId}', '${hiddenSlotId}')">
          ${s.time}
        </button>
      `).join('');
    } catch (err) {
      container.innerHTML = `<span style="font-size:13px; color:var(--rose);">${err.message}</span>`;
    }
  }

  function selectSlotGeneric(btn, timeStr, containerId, hiddenId) {
    document.querySelectorAll(`#${containerId} .slot-btn`).forEach(b => b.classList.remove('selected'));
    btn.classList.add('selected');
    document.getElementById(hiddenId).value = timeStr;
  }

  async function submitBooking(e) {
    e.preventDefault();
    const slotTime = document.getElementById('bookSlot').value;
    if (!slotTime) return alert('Pilih salah satu slot jam konsultasi.');

    try {
      const created = await api('/api/reservations', {
        method: 'POST',
        body: JSON.stringify({
          patient_name: document.getElementById('bookName').value,
          patient_phone: document.getElementById('bookPhone').value,
          poli: document.getElementById('bookPoli').value,
          doctor_id: Number(document.getElementById('bookDoctor').value),
          reservation_date: document.getElementById('bookDate').value,
          slot_time: slotTime,
          complaint: document.getElementById('bookComplaint').value
        })
      });
      document.getElementById('bookingForm').reset();
      showReceiptModal(created);
    } catch (err) {
      alert(err.message);
    }
  }

  function showReceiptModal(r) {
    document.getElementById('receiptContent').innerHTML = `
      <div style="border-bottom:2px solid var(--navy); padding-bottom:10px; margin-bottom:12px; display:flex; justify-content:space-between; align-items:center;">
        <div>
          <div style="font-size:11px; font-weight:700; color:var(--muted);">BUKTI PENDAFTARAN & ANTREAN</div>
          <div style="font-size:18px; font-weight:800; color:var(--navy);">KLINIK HIJAU</div>
        </div>
        <div class="mono" style="font-size:12px; font-weight:700;">${r.booking_code}</div>
      </div>

      <div style="background:#F0F9FF; border:1px solid #7DD3FC; border-radius:6px; padding:12px; margin-bottom:14px; display:flex; justify-content:space-between; align-items:center;">
        <div>
          <div style="font-size:11px; font-weight:700; color:var(--navy);">NOMOR ANTREAN POLI</div>
          <div style="font-size:13px; font-weight:600;">${r.poli}</div>
        </div>
        <div class="mono" style="font-size:30px; font-weight:800; color:var(--navy);">${r.queue_number}</div>
      </div>

      <div class="slip-row"><span>Nama Pasien</span><span>${r.patient_name}</span></div>
      <div class="slip-row"><span>Dokter</span><span>${r.doctor_name}</span></div>
      <div class="slip-row"><span>Jadwal Periksa</span><span>${r.reservation_date}, ${r.slot_time} WITA</span></div>
      <div class="slip-row"><span>Biaya Konsultasi</span><span>${formatRupiah(r.fee_amount)}</span></div>
      <div class="slip-row"><span>Status Bayar</span><span class="tag tag-${r.payment_status}">${r.payment_status}</span></div>
      <div class="slip-row" style="border:none;"><span>Status Antrean</span><span class="mono">${r.status}</span></div>

      <div class="no-print" style="margin-top:14px; display:flex; gap:8px;">
        ${r.payment_status === 'BELUM_BAYAR' ? `<button class="btn btn-warning btn-sm" style="flex:1;" onclick="payReservation(${r.id})">Konfirmasi Pembayaran</button>` : ''}
        <a class="btn btn-success btn-sm" style="flex:1;" target="_blank" href="https://wa.me/${(r.patient_phone || '').replace(/^0/, '62')}?text=${encodeURIComponent(`Pengingat Klinik Hijau: Kode ${r.booking_code}, Antrean ${r.queue_number} (${r.poli} - ${r.doctor_name}) pada ${r.reservation_date} pukul ${r.slot_time} WITA.`)}">Kirim Pengingat WA</a>
      </div>
    `;
    document.getElementById('receiptModal').classList.add('open');
  }

  async function payReservation(id) {
    const updated = await api(`/api/reservations/${id}`, {
      method: 'PUT',
      body: JSON.stringify({ payment_status: 'LUNAS' })
    });
    showReceiptModal(updated);
    if (state.user?.role === 'PATIENT') loadPatientDashboard();
    if (state.user?.role === 'ADMIN') loadAdminReservations();
  }

  function closeReceiptAndGoDash() {
    closeModal('receiptModal');
    if (state.user?.role === 'ADMIN') switchAdminSection('reservations');
    else showView('patient');
  }

  // --- DASHBOARD PASIEN ---
  async function loadPatientDashboard() {
    const [list, records] = await Promise.all([
      api('/api/reservations'),
      api('/api/medical-records')
    ]);
    state.cachedReservations = list;

    const active = list.find(r => ['MENUNGGU', 'DIKONFIRMASI', 'HADIR', 'DIPERIKSA'].includes(r.status));
    const banner = document.getElementById('patientQueueBanner');

    if (active) {
      const servingInfo = active.currently_serving
        ? `Pasien sebelumnya (${active.currently_serving.queue_number}) sedang diperiksa`
        : 'Ruang periksa siap';

      banner.innerHTML = `
        <div class="queue-strip">
          <div>
            <div class="mono" style="font-size:11px; opacity:0.85;">MONITOR ANTREAN • ${active.poli}</div>
            <div style="font-size:19px; font-weight:800; margin:3px 0;">
              ${active.status === 'DIPERIKSA' ? 'Giliran Anda — Silakan masuk ke ruang dokter.' : `Status Saat Ini: ${active.status}`}
            </div>
            <div style="font-size:13px; opacity:0.9;">
              ${servingInfo} • Sisa antrean di depan Anda: <strong>${active.patients_ahead} pasien</strong>
            </div>
          </div>
          <div style="display:flex; gap:10px;">
            <div class="queue-box"><div style="font-size:10px; opacity:0.85;">NOMOR ANDA</div><div class="num">${active.queue_number}</div></div>
            <div class="queue-box"><div style="font-size:10px; opacity:0.85;">DIPERIKSA</div><div class="num">${active.currently_serving ? active.currently_serving.queue_number : '—'}</div></div>
          </div>
        </div>
      `;
    } else {
      banner.innerHTML = '';
    }

    const container = document.getElementById('patientReservationsList');
    container.innerHTML = list.length === 0
      ? `<p style="color:var(--muted);">Belum ada riwayat reservasi.</p>`
      : list.map(r => `
        <div style="border:1px solid var(--border); border-radius:6px; padding:15px 18px; background:var(--bg-soft); display:flex; justify-content:space-between; align-items:flex-start; flex-wrap:wrap; gap:12px;">
          <div>
            <span class="tag tag-${r.status}">${r.status}</span>
            <span class="tag tag-${r.payment_status}" style="margin-left:4px;">${r.payment_status}</span>
            <span class="mono" style="font-size:12px; color:var(--muted); margin-left:6px;">${r.booking_code} • ANTREAN ${r.queue_number}</span>
            <div style="font-size:16px; font-weight:700; color:var(--navy); margin-top:4px;">${r.poli} — ${r.doctor_name}</div>
            <div style="font-size:13px; color:var(--muted);">Jadwal: <strong>${r.reservation_date}, ${r.slot_time} WITA</strong> • Biaya: ${formatRupiah(r.fee_amount)}</div>
            <div style="font-size:13px; margin-top:3px;">Keluhan: "${r.complaint}"</div>
            ${r.doctor_note ? `<div class="alert" style="margin-top:8px; margin-bottom:0;">Catatan Dokter: ${r.doctor_note}</div>` : ''}
          </div>
          <div style="display:flex; gap:6px; flex-wrap:wrap;">
            <button class="btn btn-outline btn-sm" onclick='showReceiptModal(${JSON.stringify(r)})'>Tiket & Bayar</button>
            ${['MENUNGGU', 'DIKONFIRMASI'].includes(r.status) ? `
              <button class="btn btn-ghost btn-sm" onclick="openEditModal(${r.id}, false)">Jadwal Ulang</button>
              <button class="btn btn-danger btn-sm" onclick="cancelByPatient(${r.id})">Batalkan</button>
            ` : ''}
            ${r.status === 'SELESAI' ? `<button class="btn btn-warning btn-sm" onclick="openRatingModal(${r.id})">${r.rating_score ? `★ ${r.rating_score}/5` : 'Beri Rating'}</button>` : ''}
          </div>
        </div>
      `).join('');

    document.getElementById('patientRecordsBody').innerHTML = records.length === 0
      ? `<tr><td colspan="5" style="color:var(--muted);">Belum ada catatan rekam medis.</td></tr>`
      : records.map(rec => `
        <tr>
          <td class="mono">${rec.visit_date}</td>
          <td><strong>${rec.poli}</strong><div style="font-size:12px;">${rec.doctor_name}</div></td>
          <td>${rec.complaint}</td>
          <td><strong>${rec.diagnosis}</strong></td>
          <td>${rec.treatment}<div style="font-size:12px; color:var(--navy);">Resep: ${rec.prescription || '-'}</div></td>
        </tr>
      `).join('');
  }

  async function cancelByPatient(id) {
    if (!confirm('Batalkan jadwal reservasi ini?')) return;
    await api(`/api/reservations/${id}`, { method: 'PUT', body: JSON.stringify({ status: 'DIBATALKAN' }) });
    loadPatientDashboard();
  }

  function openRatingModal(id) {
    document.getElementById('rateResId').value = id;
    document.getElementById('ratingModal').classList.add('open');
  }

  async function submitRating(e) {
    e.preventDefault();
    const id = document.getElementById('rateResId').value;
    await api(`/api/reservations/${id}`, {
      method: 'PUT',
      body: JSON.stringify({
        rating_score: Number(document.getElementById('rateScore').value),
        rating_review: document.getElementById('rateReview').value,
      })
    });
    closeModal('ratingModal');
    loadPatientDashboard();
    loadDoctors();
  }

  // --- PORTAL DOKTER ---
  async function loadDoctorDashboard() {
    const rows = await api('/api/reservations');
    document.getElementById('doctorPatientsBody').innerHTML = rows.length === 0
      ? `<tr><td colspan="6" style="color:var(--muted);">Belum ada jadwal pasien.</td></tr>`
      : rows.map(r => `
        <tr>
          <td><strong class="mono">${r.queue_number}</strong></td>
          <td>${r.reservation_date} <span class="mono">(${r.slot_time})</span></td>
          <td><strong>${r.patient_name}</strong><div style="font-size:12px; color:var(--muted);">${r.patient_phone}</div></td>
          <td>${r.complaint}</td>
          <td><span class="tag tag-${r.status}">${r.status}</span></td>
          <td>
            ${r.status !== 'SELESAI' && r.status !== 'DIBATALKAN' ? `
              <button class="btn btn-success btn-sm" onclick='openDoctorExamModal(${JSON.stringify(r)})'>Input Hasil & Selesai</button>
            ` : `<span style="font-size:12px; color:var(--muted);">${r.doctor_note || 'Selesai'}</span>`}
          </td>
        </tr>
      `).join('');
  }

  function openDoctorExamModal(r) {
    document.getElementById('examResId').value = r.id;
    document.getElementById('examPatientName').value = r.patient_name;
    document.getElementById('examPatientPhone').value = r.patient_phone;
    document.getElementById('examPoli').value = r.poli;
    document.getElementById('examDoctorName').value = r.doctor_name;
    document.getElementById('examVisitDate').value = r.reservation_date;
    document.getElementById('examComplaint').value = r.complaint;
    document.getElementById('doctorExamModal').classList.add('open');
  }

  async function submitDoctorExam(e) {
    e.preventDefault();
    await api('/api/medical-records', {
      method: 'POST',
      body: JSON.stringify({
        reservation_id: Number(document.getElementById('examResId').value),
        patient_name: document.getElementById('examPatientName').value,
        patient_phone: document.getElementById('examPatientPhone').value,
        poli: document.getElementById('examPoli').value,
        doctor_name: document.getElementById('examDoctorName').value,
        visit_date: document.getElementById('examVisitDate').value,
        complaint: document.getElementById('examComplaint').value,
        diagnosis: document.getElementById('examDiagnosis').value,
        treatment: document.getElementById('examTreatment').value,
        prescription: document.getElementById('examPrescription').value,
      })
    });
    e.target.reset();
    closeModal('doctorExamModal');
    loadDoctorDashboard();
  }

  // --- ADMIN MODULES ---
  async function loadAdminDashboard() {
    const [reservations, patients, doctors] = await Promise.all([
      api('/api/reservations'),
      api('/api/patients'),
      api('/api/doctors')
    ]);
    state.cachedReservations = reservations;
    const today = todayStr();
    const todayCount = reservations.filter(r => r.reservation_date === today).length;
    const activeCount = reservations.filter(r => ['MENUNGGU', 'DIKONFIRMASI', 'HADIR', 'DIPERIKSA'].includes(r.status)).length;

    document.getElementById('adminDashMetrics').innerHTML = `
      <div class="metric-cell"><div class="metric-label">Reservasi Hari Ini</div><div class="metric-val">${todayCount}</div></div>
      <div class="metric-cell" style="border-left-color:var(--amber);"><div class="metric-label">Antrean Berjalan</div><div class="metric-val">${activeCount}</div></div>
      <div class="metric-cell" style="border-left-color:var(--teal);"><div class="metric-label">Total Pasien Terdaftar</div><div class="metric-val">${patients.length}</div></div>
      <div class="metric-cell" style="border-left-color:var(--indigo);"><div class="metric-label">Dokter Praktik</div><div class="metric-val">${doctors.length}</div></div>
    `;

    const activeList = reservations.filter(r => ['MENUNGGU', 'DIKONFIRMASI', 'HADIR', 'DIPERIKSA'].includes(r.status));
    document.getElementById('adminDashRecentBody').innerHTML = activeList.length === 0
      ? `<tr><td colspan="6" style="text-align:center; color:var(--muted);">Tidak ada antrean aktif.</td></tr>`
      : activeList.map(r => `
        <tr>
          <td><strong class="mono">${r.queue_number}</strong></td>
          <td>${r.reservation_date} <span class="mono">(${r.slot_time})</span></td>
          <td><strong>${r.patient_name}</strong></td>
          <td>${r.poli} — ${r.doctor_name}</td>
          <td><span class="tag tag-${r.status}">${r.status}</span></td>
          <td>
            ${r.status === 'MENUNGGU' ? `<button class="btn btn-outline btn-sm" onclick="quickStatus(${r.id}, 'DIKONFIRMASI')">Konfirmasi</button>` : ''}
            ${['DIKONFIRMASI', 'HADIR'].includes(r.status) ? `<button class="btn btn-primary btn-sm" onclick="quickStatus(${r.id}, 'DIPERIKSA')">Panggil</button>` : ''}
            ${r.status === 'DIPERIKSA' ? `<button class="btn btn-success btn-sm" onclick="quickStatus(${r.id}, 'SELESAI')">Selesai</button>` : ''}
          </td>
        </tr>
      `).join('');
  }

  async function submitWalkin(e) {
    e.preventDefault();
    const slotTime = document.getElementById('wkSlot').value;
    if (!slotTime) return alert('Pilih slot jam terlebih dahulu.');
    try {
      const patient = await api('/api/patients', {
        method: 'POST',
        body: JSON.stringify({
          name: document.getElementById('wkName').value,
          phone: document.getElementById('wkPhone').value,
          nik: document.getElementById('wkNik').value,
          address: document.getElementById('wkAddress').value,
        })
      });
      const created = await api('/api/reservations', {
        method: 'POST',
        body: JSON.stringify({
          user_id: patient.id,
          patient_name: patient.name,
          patient_phone: patient.phone,
          poli: document.getElementById('wkPoli').value,
          doctor_id: Number(document.getElementById('wkDoctor').value),
          reservation_date: document.getElementById('wkDate').value,
          slot_time: slotTime,
          complaint: document.getElementById('wkComplaint').value
        })
      });
      document.getElementById('walkinForm').reset();
      showReceiptModal(created);
    } catch (err) {
      alert(err.message);
    }
  }

  async function loadAdminPatients() {
    const rows = await api('/api/patients');
    document.getElementById('adminPatientsBody').innerHTML = rows.map(p => `
      <tr>
        <td class="mono">RM-${String(p.id).padStart(4, '0')}</td>
        <td><strong>${p.name}</strong></td>
        <td class="mono">${p.nik || '-'}</td>
        <td>${p.phone}<div style="font-size:12px; color:var(--muted);">${p.email}</div></td>
        <td>${p.address || '-'}</td>
        <td class="mono">${p.total_visits}x</td>
        <td><button class="btn btn-danger btn-sm" onclick="deletePatient(${p.id})">Hapus</button></td>
      </tr>
    `).join('');
  }

  async function deletePatient(id) {
    if (!confirm('Hapus data pasien ini?')) return;
    await api(`/api/patients/${id}`, { method: 'DELETE' });
    loadAdminPatients();
  }

  async function loadAdminDoctors() {
    const docs = await api('/api/doctors');
    state.doctors = docs;
    document.getElementById('adminDoctorsBody').innerHTML = docs.map(d => `
      <tr>
        <td><strong>${d.name}</strong><div style="font-size:12px; color:var(--muted);">${d.specialty}</div></td>
        <td><span class="tag tag-DIPERIKSA">${d.poli}</span></td>
        <td class="mono">${d.start_time} – ${d.end_time}</td>
        <td class="mono" style="font-size:12px;">${d.off_dates || 'Tidak ada cuti'}</td>
        <td class="mono">★ ${d.rating_avg}</td>
        <td>
          <button class="btn btn-outline btn-sm" onclick="editDoctorLeave(${d.id}, '${d.off_dates || ''}')">Atur Cuti</button>
          <button class="btn btn-danger btn-sm" onclick="deleteDoctor(${d.id})">Hapus</button>
        </td>
      </tr>
    `).join('');
  }

  async function editDoctorLeave(id, currentOff) {
    const val = prompt('Masukkan tanggal cuti/libur dokter (format YYYY-MM-DD, pisahkan dengan koma):', currentOff);
    if (val === null) return;
    await api(`/api/doctors/${id}`, { method: 'PUT', body: JSON.stringify({ off_dates: val }) });
    loadAdminDoctors();
    loadDoctors();
  }

  async function submitNewDoctor(e) {
    e.preventDefault();
    await api('/api/doctors', {
      method: 'POST',
      body: JSON.stringify({
        name: document.getElementById('docNewName').value,
        poli: document.getElementById('docNewPoli').value,
        specialty: document.getElementById('docNewSpec').value,
        start_time: document.getElementById('docNewStart').value,
        end_time: document.getElementById('docNewEnd').value,
        off_dates: document.getElementById('docNewOff').value,
        bio: document.getElementById('docNewBio').value,
      })
    });
    e.target.reset();
    loadAdminDoctors();
    loadDoctors();
  }

  async function deleteDoctor(id) {
    if (!confirm('Hapus dokter ini?')) return;
    await api(`/api/doctors/${id}`, { method: 'DELETE' });
    loadAdminDoctors();
    loadDoctors();
  }

  function setTodayAdminFilter() { document.getElementById('adminDateFilter').value = todayStr(); loadAdminReservations(); }
  function resetAdminFilter() { document.getElementById('adminDateFilter').value = ''; document.getElementById('adminPoliFilter').value = ''; loadAdminReservations(); }

  async function loadAdminReservations() {
    const date = document.getElementById('adminDateFilter').value;
    const poli = document.getElementById('adminPoliFilter').value;
    const params = new URLSearchParams();
    if (date) params.set('date', date);
    if (poli) params.set('poli', poli);

    const rows = await api(`/api/reservations?${params.toString()}`);
    state.cachedReservations = rows;
    const tbody = document.getElementById('adminTableBody');

    if (rows.length === 0) {
      tbody.innerHTML = `<tr><td colspan="6" style="text-align:center; color:var(--muted);">Belum ada data reservasi.</td></tr>`;
      return;
    }

    tbody.innerHTML = rows.map(r => `
      <tr>
        <td><strong class="mono">${r.queue_number}</strong><div class="mono" style="font-size:11px; color:var(--muted);">${r.booking_code}</div></td>
        <td>${r.reservation_date}<div class="mono" style="font-size:12px;">${r.slot_time}</div></td>
        <td><strong>${r.patient_name}</strong><div style="font-size:12px; color:var(--muted);">${r.patient_phone}</div></td>
        <td><strong>${r.poli}</strong><div style="font-size:12px;">${r.doctor_name}</div></td>
        <td><span class="tag tag-${r.status}">${r.status}</span> <span class="tag tag-${r.payment_status}">${r.payment_status}</span></td>
        <td>
          <div style="display:flex; gap:5px; flex-wrap:wrap;">
            ${r.status === 'MENUNGGU' ? `<button class="btn btn-outline btn-sm" onclick="quickStatus(${r.id}, 'DIKONFIRMASI')">Konfirmasi</button>` : ''}
            ${r.status === 'DIKONFIRMASI' ? `<button class="btn btn-ghost btn-sm" onclick="quickStatus(${r.id}, 'HADIR')">Hadir</button>` : ''}
            ${['DIKONFIRMASI', 'HADIR'].includes(r.status) ? `<button class="btn btn-primary btn-sm" onclick="quickStatus(${r.id}, 'DIPERIKSA')">Periksa</button>` : ''}
            ${r.status === 'DIPERIKSA' ? `<button class="btn btn-success btn-sm" onclick="quickStatus(${r.id}, 'SELESAI')">Selesai</button>` : ''}
            <button class="btn btn-ghost btn-sm" onclick="openEditModal(${r.id}, true)">Edit</button>
            <button class="btn btn-danger btn-sm" onclick="quickStatus(${r.id}, 'TIDAK_HADIR')">Tdk Hadir</button>
          </div>
        </td>
      </tr>
    `).join('');
  }

  async function quickStatus(id, newStatus) {
    await api(`/api/reservations/${id}`, { method: 'PUT', body: JSON.stringify({ status: newStatus }) });
    loadAdminReservations();
    loadAdminDashboard();
  }

  async function loadAdminMedicalRecords() {
    const rows = await api('/api/medical-records');
    document.getElementById('adminRecordsBody').innerHTML = rows.map(rec => `
      <tr>
        <td class="mono">${rec.visit_date}</td>
        <td><strong>${rec.patient_name}</strong></td>
        <td>${rec.poli}<div style="font-size:12px;">${rec.doctor_name}</div></td>
        <td><strong>${rec.diagnosis}</strong></td>
        <td>${rec.treatment}<div style="font-size:12px; color:var(--navy);">Resep: ${rec.prescription || '-'}</div></td>
        <td><button class="btn btn-danger btn-sm" onclick="deleteMedicalRecord(${rec.id})">Hapus</button></td>
      </tr>
    `).join('');
  }

  async function submitMedicalRecord(e) {
    e.preventDefault();
    await api('/api/medical-records', {
      method: 'POST',
      body: JSON.stringify({
        patient_name: document.getElementById('rmPatientName').value,
        patient_phone: document.getElementById('rmPatientPhone').value,
        visit_date: document.getElementById('rmVisitDate').value,
        poli: document.getElementById('rmPoli').value,
        doctor_name: document.getElementById('rmDoctorName').value,
        complaint: document.getElementById('rmComplaint').value,
        diagnosis: document.getElementById('rmDiagnosis').value,
        treatment: document.getElementById('rmTreatment').value,
        prescription: document.getElementById('rmPrescription').value,
      })
    });
    e.target.reset();
    document.getElementById('rmVisitDate').value = todayStr();
    loadAdminMedicalRecords();
  }

  async function deleteMedicalRecord(id) {
    if (!confirm('Hapus rekam medis ini?')) return;
    await api(`/api/medical-records/${id}`, { method: 'DELETE' });
    loadAdminMedicalRecords();
  }

  async function loadAdminServices() {
    const rows = await api('/api/services');
    document.getElementById('adminServicesBody').innerHTML = rows.map(s => `
      <tr>
        <td class="mono">${s.code}</td>
        <td><strong>${s.poli}</strong></td>
        <td>${s.name}</td>
        <td class="mono">${s.duration_minutes} mnt</td>
        <td class="mono" style="font-weight:700; color:var(--navy);">${formatRupiah(s.price)}</td>
        <td><button class="btn btn-danger btn-sm" onclick="deleteService(${s.id})">Hapus</button></td>
      </tr>
    `).join('');
  }

  async function submitNewService(e) {
    e.preventDefault();
    await api('/api/services', {
      method: 'POST',
      body: JSON.stringify({
        code: document.getElementById('srvCode').value,
        name: document.getElementById('srvName').value,
        poli: document.getElementById('srvPoli').value,
        price: Number(document.getElementById('srvPrice').value),
        duration_minutes: Number(document.getElementById('srvDuration').value),
        description: document.getElementById('srvDesc').value,
      })
    });
    e.target.reset();
    loadAdminServices();
  }

  async function deleteService(id) {
    if (!confirm('Hapus layanan ini?')) return;
    await api(`/api/services/${id}`, { method: 'DELETE' });
    loadAdminServices();
  }

  async function loadAdminUsers() {
    const rows = await api('/api/users');
    document.getElementById('adminUsersBody').innerHTML = rows.map(u => `
      <tr>
        <td class="mono">#${u.id}</td>
        <td><strong>${u.name}</strong></td>
        <td>${u.email}</td>
        <td>${u.phone || '-'}</td>
        <td><span class="tag tag-DIPERIKSA">${u.role}</span></td>
        <td>
          <select style="width:auto; padding:5px 8px;" onchange="changeUserRole(${u.id}, this.value)">
            <option value="PATIENT" ${u.role === 'PATIENT' ? 'selected' : ''}>PATIENT</option>
            <option value="DOCTOR" ${u.role === 'DOCTOR' ? 'selected' : ''}>DOCTOR</option>
            <option value="ADMIN" ${u.role === 'ADMIN' ? 'selected' : ''}>ADMIN</option>
          </select>
        </td>
      </tr>
    `).join('');
  }

  async function changeUserRole(uid, role) {
    await api(`/api/users/${uid}/role`, { method: 'PUT', body: JSON.stringify({ role }) });
    loadAdminUsers();
  }

  function openEditModal(resId, isAdmin) {
    const r = state.cachedReservations.find(x => x.id === resId);
    if (!r) return;
    document.getElementById('editId').value = r.id;
    document.getElementById('editName').value = r.patient_name;
    document.getElementById('editPhone').value = r.patient_phone;
    document.getElementById('editDate').value = r.reservation_date;
    document.getElementById('editSlot').value = r.slot_time;
    document.getElementById('editComplaint').value = r.complaint;

    document.getElementById('editAdminGroup').classList.toggle('hidden', !isAdmin);
    if (isAdmin) {
      document.getElementById('editStatus').value = r.status;
      document.getElementById('editPayment').value = r.payment_status;
    }
    document.getElementById('editModal').classList.add('open');
  }

  async function submitEditReservation(e) {
    e.preventDefault();
    const id = document.getElementById('editId').value;
    const isAdmin = state.user?.role === 'ADMIN';
    const payload = {
      patient_name: document.getElementById('editName').value,
      patient_phone: document.getElementById('editPhone').value,
      reservation_date: document.getElementById('editDate').value,
      slot_time: document.getElementById('editSlot').value,
      complaint: document.getElementById('editComplaint').value,
    };
    if (isAdmin) {
      payload.status = document.getElementById('editStatus').value;
      payload.payment_status = document.getElementById('editPayment').value;
    }
    try {
      await api(`/api/reservations/${id}`, { method: 'PUT', body: JSON.stringify(payload) });
      closeModal('editModal');
      if (isAdmin) loadAdminReservations();
      else loadPatientDashboard();
    } catch (err) {
      alert(err.message);
    }
  }

  async function loadPeriodicReport() {
    const start = document.getElementById('reportStart').value;
    const end = document.getElementById('reportEnd').value;
    const data = await api(`/api/admin/reports?start=${start}&end=${end}`);
    const s = data.summary;

    document.getElementById('reportSummaryCards').innerHTML = `
      <div class="metric-cell"><div class="metric-label">Total Reservasi</div><div class="metric-val">${s.total}</div></div>
      <div class="metric-cell" style="border-left-color:var(--teal);"><div class="metric-label">Selesai Diperiksa</div><div class="metric-val">${s.selesai}</div></div>
      <div class="metric-cell" style="border-left-color:var(--rose);"><div class="metric-label">Batal / Tidak Hadir</div><div class="metric-val">${s.batal}</div></div>
      <div class="metric-cell" style="border-left-color:var(--amber);"><div class="metric-label">Pendapatan Lunas</div><div class="metric-val" style="font-size:21px;">${formatRupiah(s.pendapatan)}</div></div>
    `;

    document.getElementById('reportPoliBody').innerHTML = data.per_poli.length
      ? data.per_poli.map(p => `<tr><td><strong>${p.poli}</strong></td><td>${p.jumlah} pasien</td><td>${p.selesai} selesai</td><td>${formatRupiah(p.pendapatan)}</td></tr>`).join('')
      : `<tr><td colspan="4" style="color:var(--muted);">Belum ada data pada periode ini.</td></tr>`;

    document.getElementById('reportDetailBody').innerHTML = data.details.length
      ? data.details.map(d => `
          <tr>
            <td>${d.reservation_date} (${d.slot_time})</td>
            <td><strong class="mono">${d.queue_number}</strong></td>
            <td>${d.patient_name}</td>
            <td>${d.poli}</td>
            <td>${d.doctor_name}</td>
            <td><span class="tag tag-${d.status}">${d.status}</span></td>
            <td><span class="tag tag-${d.payment_status}">${d.payment_status}</span></td>
          </tr>
        `).join('')
      : `<tr><td colspan="7" style="color:var(--muted);">Belum ada rincian kunjungan.</td></tr>`;
  }

  function downloadExcelCsv() {
    const start = document.getElementById('reportStart').value;
    const end = document.getElementById('reportEnd').value;
    window.location.href = `/api/admin/reports/export?start=${start}&end=${end}`;
  }

  (async function init() {
    updateNavbar();
    await loadDoctors();
    if (state.user?.role === 'ADMIN') showView('admin');
    else if (state.user?.role === 'DOCTOR') showView('doctor');
    else await loadPublicQueue();
  })();
</script>
</body>
</html>
'''

(FRONTEND_DIR / "index.html").write_text(html_code, encoding="utf-8")
print("Tampilan portal klinik berhasil diperbarui!")