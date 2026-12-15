# Training Block · Ryan 🏃‍♂️

Web app latihan pribadi Ryan (@ryanepwijaya): **satu training block per tahun, satu race utama**, plus riwayat race detail.
Live: https://ryan-training-block.vercel.app (link lama jrf-fm-2027.vercel.app tetap jalan).

**Block aktif: Jakarta Running Festival 2027 – Full Marathon** (Minggu, 24 Oktober 2027).
Target finish ≤ 4:30 (COT 5 jam, cadangan 30 menit untuk sholat, WS & darurat).

- **Pra-blok · Persiapan Umum** — 1 Des 2026 – 6 Jun 2027: latihan biasa (diet, base aerobik, gym), bukan bagian training block; minggunya tanpa nomor (lari Sel/Rab/Sab, Aerobic Rebuild tambah easy Minggu; Senin & Kamis puasa = gym)
- **Training Block JRF 2027 · Persiapan Spesifik** — W1–W20, 7 Jun – 24 Okt 2027 (lari Sel/Rab/Sab/Min)
- Pra-blok: Base Awal → Base & Diet → Aerobic Rebuild. Block: Tahap 1 Base Building → 2 Build → 3 Peak → 4 Taper & Race
- Libur nasional & cuti bersama 2027 (SKB 3 Menteri) dikosongkan; Ramadhan ± 8 Feb – 9 Mar = deload

## Struktur

| File | Isi |
|---|---|
| `index.html` | Halaman jadi (static, langsung di-serve Vercel) |
| `src/plan.py` | Semua data program: sesi, WU/Main/CD, zona, libur, blok |
| `src/template.html` | Tampilan (HTML/CSS/JS) |
| `build.py` | Gabungkan data + tampilan → `index.html` |
| `DESIGN.md` | **Design system**: token, tipografi, komponen, larangan. Wajib dibaca sebelum mengubah tampilan |
| `src/design.html` | Katalog komponen → `/design.html` (dibangun `build.py` dari CSS app) |
| `CLAUDE.md` | Instruksi untuk sesi Claude berikutnya |

## Ubah program

1. Edit `src/plan.py` (menu/jarak) atau `src/template.html` (tampilan)
2. `python3 build.py`
3. Commit & push ke `main` → Vercel deploy otomatis

## Realisasi (Progres)

Data realisasi **tidak diinput manual di web**. Setiap minggu Claude menarik data dari Coros/Strava, mencocokkan dengan program, lalu memperbarui:

- `data/actuals.json` → `updated` (tanggal data terakhir) + `activities`: `{date, type: "run"|"gym", km, dur (detik), hr}`; untuk sesi Time Trial / race tambahkan `tt: {km, dur}` = hasil segmen utamanya (dari data lap), supaya benchmark tidak memakai total sesi yang termasuk WU/CD
- `data/body.json` → `entries`: `{date, weight, bodyfat?, smm?, source}` (InBody / timbangan / Coros)

Yang dipublikasikan hanya tanggal, jenis, jarak, durasi, pace, dan HR rata-rata. **Tanpa** peta rute, jam mulai, nama, atau deskripsi aktivitas.
Lalu `python3 build.py` → commit → push.

### Tombol "Sinkronkan" (menu Progres)

Tombol → PIN 6 digit → `api/sync.js` (fungsi Vercel) cek PIN → menjalankan routine Claude **"JRF 2027 · Sinkronkan realisasi"** lewat API → sesi Claude di cloud menarik Strava & Coros 30 hari terakhir, mengikuti `SYNC.md` (lari: step workout & split per km dari Coros untuk rencana vs realisasi), `build.py`, commit, push → Vercel deploy ulang (±3–5 menit).

Env Vercel: `SYNC_PIN`, `ROUTINE_ID` (trig_…), `ROUTINE_TOKEN` (dibuat di claude.ai/code/routines → routine → Add trigger → API → Generate token).
Pengaman: salah PIN 5× → terkunci 15 menit; jeda 3 menit antar-sinkron; routine maks 30×/jam. Berat badan/InBody tetap manual.

### Penyesuaian otomatis sesi terlewat (tiap pagi)

Scheduled task **"Training Block · Sesuaikan sesi terlewat"** (± 03:00 WIB) mengikuti `ADJUST.md`: sinkron realisasi → `src/adjust.py` cek sesi 2 hari terakhir → kalau kosong, terapkan aturan "sesi terlewat bukan utang" ke `data/adjust.json` (lapisan di atas program; `plan.py` memanggil `adjust.apply`) → perbarui plan Coros → build, commit, push. Penyesuaian dibatalkan otomatis kalau sesi aslinya ternyata tercatat belakangan (juga dicek saat tombol Sinkronkan, `SYNC.md` 4b). Di web tampil sebagai catatan ↻ di card sesi. Selain itu, kalau realisasi beda total dari menu (lari ↔ gym, workout Coros lain lewat `wname`, quality yang dijalankan sebagai lari bebas, atau gym bagian lain menurut gerakan di Hevy), `adjust.substitute` mengganti menu hari itu dengan realisasinya saat build; rencana awal disimpan di `sub` dan ditampilkan sebagai catatan, dan Progres menghitung jumlah sesi yang diganti. Realisasi kurang (menu sama) tidak diganti.


## Races (riwayat race)

- `data/races_meta.json` — daftar race, ditulis manual (nama, tanggal, sepatu, target, catatan/pelajaran).
- `python3 src/race_process.py <slug> <stream.json>` — olah stream Strava (resolusi penuh) jadi `races/<slug>.json` (split per km & 5 km, grafik per 100 m, rute) dan `data/races_stats.json` (ringkasan, paruh 1 vs 2, HR drift, zona, best effort, jalan kaki).
- `data/seasons.json` — daftar training block (aktif / arsip).
- `python3 src/archive_import.py <id> <history.json> <recap.md> <tahun>` — impor arsip training block lama (plan vs realisasi per sesi) jadi `archive/<id>.json`, tampil di Races → Training blocks.
