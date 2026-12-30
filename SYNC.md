# Instruksi sinkronisasi realisasi (dipakai tombol "Sinkronkan" di web)

Scheduled task "JRF 2027 · Sinkronkan realisasi" membaca file ini dan menjalankannya. Ubah file ini kalau aturan sync perlu diganti; prompt di scheduled task tidak perlu disentuh lagi.

Tidak ada orang yang menunggu: JANGAN bertanya, kerjakan sampai selesai dengan keputusan paling wajar dan catat keputusan itu di ringkasan akhir.

## 1. Jendela waktu
30 hari terakhir sampai hari ini, zona Asia/Jakarta. Abaikan aktivitas sebelum 2026-12-01.

## 2. Tarik aktivitas
- **Coros** (konektor Coros): semua lari (`sportTypeCodes` [100,101,102,103]) lewat `querySportRecords`. Catat `labelId` & `sportType` tiap lari.
- **Strava** (konektor Strava, mis. `search_activities` / `list_activities`): sesi gym (WeightTraining / Workout), plus lari sebagai cadangan kalau Coros gagal.
- Lari dari Coros biasanya juga ada di Strava → anggap satu aktivitas kalau tanggal sama dan jarak selisih ≤ 5%. Lari pakai data Coros; gym pakai Strava.
- Coros gagal → lanjut Strava saja (tanpa field detail) dan sebutkan. Strava juga gagal → berhenti tanpa commit.
- **Bentuk rute** (untuk gambar share): ambil `reduced_polyline` lari dari Strava (`list_activities` dengan `include_polyline: true`, cocokkan tanggal & jarak). Simpan polyline itu ke file sementara di luar repo, lalu `python3 src/route_shape.py < file` → hasilnya (list angka 0–1000, tanpa koordinat GPS) disimpan ke `routes/YYYY-MM-DD.json` (kalau ada dua lari di tanggal sama: `routes/YYYY-MM-DD-2.json` untuk yang kedua). Entri lari di actuals diberi `"route": true` (atau `"route": "YYYY-MM-DD-2"` untuk file kedua). Treadmill/tanpa GPS → lewati.

## 3. Skema `data/actuals.json`
Dasar (semua aktivitas):
`{"date": "YYYY-MM-DD" (lokal Asia/Jakarta), "type": "run" | "gym", "km": 2 desimal (gym = 0), "dur": workout time dalam detik (int), "hr": HR rata-rata (int) atau null}`

Gym: tambah `"ex": [{"n": nama gerakan, "sets": [...]}]`. **Sumber utama: deskripsi aktivitas Strava yang ditulis Hevy** (format `Nama Gerakan` lalu `Set 1: 36 kg x 12`), supaya nama gerakan sama persis dengan di aplikasi Hevy (mis. "Lateral Raise (Dumbbell)", "Pull Up (Assisted)", "Stretching"). Abaikan catatan dalam tanda kutip dan "@ x rpe". Hanya kalau deskripsi kosong, pakai `get_strength_workout_details`.
  - Format set: berbeban `"36 kg × 12"`; tanpa beban (bodyweight) `"× 12"`; durasi `"1:00"` (menit:detik). Tulis apa adanya, jangan dicocokkan dengan menu.

Lari dari Coros: untuk tiap lari panggil `getActivityDetail` **dan** `queryActivityLapData` (labelId + sportType), lalu tambah:
- dari `getActivityDetail`: `cad` (Average Cadence, int), `elev` (Elevation Gain m, int), `load` (Training Load, int), `te` (Aerobic TE, 1 desimal), `feel` (Perceived Effort persis teks Coros, mis. "Very Easy"; null kalau tidak ada).
- `wname`: nama workout yang dijalankan. Sumbernya `querySportRecords` (rentang tanggal lari itu): nama aktivitas Coros muncul di baris **"Location:"** dan sama dengan nama workout kalau lari dijalankan dari workout (mis. "Easy Progresif Ringan", "Tes Ambang HR 30 Menit"). Salin persis apa adanya. Nama generik kota/wilayah/waktu ("Jakarta Run", "Jakarta Special Capital Region Run", "Morning Run") berarti lari bebas tanpa workout → jangan isi, dan jangan ditebak dari jadwal. Dipakai `src/adjust.py` untuk mendeteksi menu yang diganti.
- dari `queryActivityLapData` (distance dalam **cm** → km = distance / 100000; time dalam detik):
  - lapGroup `type -1` (total): `hrmax` = maxHr.
  - lapGroup `type 2` (lap per step workout: WU, inti, tiap repetisi & recovery, CD, berurutan): `"steps": [[km 2 desimal, detik int, avgHr, maxHr, avgCadence], ...]` urut lapIndex.
  - lapGroup `type 10` (lap per km): `"splits": [[km 2 desimal, detik int, avgHr, maxHr], ...]` urut lapIndex.
  - Tidak ada group type 2, atau nama aktivitasnya generik dan type 2 cuma lap otomatis per 1 km (lari bebas tanpa workout) → jangan isi `steps` (isi `splits` saja) dan sebutkan di ringkasan. avgHr/maxHr 0 → null.

Contoh:
```json
{"date":"2026-12-01","type":"run","km":6.5,"dur":3315,"hr":145,"hrmax":156,"cad":171,"elev":13,"load":72,"te":2.5,"feel":"Very Easy","route":true,
 "steps":[[1.0,490,133,142,171],[4.5,2238,147,156,173],[1.0,587,145,151,163]],
 "splits":[[1.0,490,132,142],[1.0,475,143,149]]}
```

Benchmark: kalau di program (`python3 src/plan.py` lalu baca `src/plan.json`, cari sesi di tanggal itu) judulnya mengandung "Time Trial" atau jenisnya "race", tambah `"tt": {"km": jarak segmen utama, "dur": detik segmen utama}` dari gabungan step inti (tanpa WU/CD). Tidak yakin → jangan isi dan sebutkan.

**Privasi** — JANGAN simpan: polyline mentah/koordinat GPS (rute hanya lewat `src/route_shape.py`), lokasi, jam mulai/timestamp, nama/deskripsi aktivitas (kecuali `wname` di atas), Workout Note/catatan, ID/labelId, foto, gear, power, atau field lain di luar skema ini. Repo ini publik.

## 4. Gabungkan
- Sudah ada entri dengan date & type sama (lari: juga km selisih ≤ 5%):
  - gym → lewati.
  - lari yang sudah punya `steps` atau `splits` → lewati, kecuali belum punya `route`: tambahkan bentuk rutenya saja.
  - lari yang belum punya field detail dan Coros berhasil → **lengkapi** field detail (hrmax, cad, elev, load, te, feel, wname, steps, splits, tt bila relevan) tanpa mengubah date/type/km/dur/hr. Hitung sebagai "dilengkapi".
- Belum ada → tambahkan.
- Urutkan `activities` menurut date. Set `updated` = hari ini (Asia/Jakarta). Pertahankan `note`. Jangan sentuh `data/body.json`.

## 4b. Batalkan penyesuaian yang keliru
Penyesuaian otomatis (lihat ADJUST.md) bisa salah kalau aktivitas telat tersinkron. Setelah actuals digabung, jalankan `python3 src/adjust.py --revert-only`. Kalau output `coros` tidak kosong, perbarui plan Coros persis seperti **ADJUST.md langkah 3**. Sebutkan penyesuaian yang dibatalkan di ringkasan.

## 5. Build & publish
`python3 src/plan.py` lalu `python3 build.py`. Tidak ada perubahan di git status → jangan commit. Ada → commit `Sinkron realisasi (tombol web): +N aktivitas, M dilengkapi`, push ke main (`git pull --rebase` dulu kalau ditolak). Kalau konektor Vercel ada: cek deployment SHA itu di project `prj_UaQEUSuk833L3NnaRb8bx5i0VaG7` sampai READY.

## 6. Ringkasan akhir
Bahasa Indonesia, singkat: aktivitas baru (lari, gym, total km lari), berapa dilengkapi, berapa dilewati, rentang tanggal, lari tanpa step workout, hasil benchmark kalau ada, status deploy, masalah kalau ada.
