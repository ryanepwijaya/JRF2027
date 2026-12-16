# Penyesuaian otomatis sesi terlewat (tiap pagi)

Scheduled task "Training Block · Sesuaikan sesi terlewat" membaca file ini dan menjalankannya sekitar jam 03:00 WIB. Ubah file ini kalau langkahnya perlu diganti; prompt di scheduled task tidak perlu disentuh.

Tidak ada orang yang menunggu: JANGAN bertanya, kerjakan sampai selesai dengan keputusan paling wajar, catat keputusan itu di ringkasan akhir.

Aturan (sudah ada di kode `src/adjust.py`, jangan diputuskan ulang secara manual): sesi terlewat bukan utang. Yang dikejar hanya long run (→ hari berikutnya; kalau hari itu leg day, leg day ikut geser ke Senin), time trial (→ ganti sesi kualitas minggu berikutnya), dan — hanya di jadwal gym lama (Senin lower/Kamis upper) — lower body (→ ganti easy run besoknya) dan upper body (→ ganti shoulder & core besoknya). Sisanya tidak diganti. Realisasi yang beda total dari menu membuat menu ikut realisasi (`substitute`). Penyesuaian disimpan di `data/adjust.json` sebagai lapisan; program asli di `src/plan.py` tidak diubah.

## 1. Sinkron realisasi dulu
Jalankan semua langkah **SYNC.md bagian 1–4** (tarik aktivitas, skema, gabungkan) supaya data kemarin sudah masuk. Jangan commit dulu; commit digabung di langkah 4. (Langkah 5 SYNC.md diganti langkah 4 di sini; langkah 4b SYNC.md tidak perlu karena penyesuaian dijalankan di bawah.)

## 2. Hitung penyesuaian
`python3 src/adjust.py` (tanggal hari ini otomatis Asia/Jakarta). Skrip menulis `data/adjust.json` kalau ada perubahan dan mencetak JSON:
- `added`: penyesuaian baru (`date` = hari yang diubah, `from` = sesi asli yang terlewat, `r` = aturan; `mode: "note"` = hanya catatan).
- `reverted`: penyesuaian yang dibatalkan karena sesi aslinya ternyata tercatat (sinkron telat).
- `coros`: hari lari yang harus diubah di plan Coros. Tiap item: `date` + `course` (course lengkap: courseName, courseDescription, sportType, sections) **atau** `rest: true` + courseName + courseDescription.

`added` dan `reverted` kosong → tidak ada yang perlu dilakukan; lanjut ke langkah 4 hanya kalau sinkron (langkah 1) mengubah sesuatu.

## 3. Perbarui plan Coros (hanya kalau `coros` tidak kosong)
1. `queryTrainingPlanLibrary` → pilih baris **in-progress, recordRole=execution, editable=true** yang namanya diawali "JRF 2027". Tidak ada → lewati langkah ini dan sebutkan di ringkasan.
2. `queryTrainingPlanDetails` untuk plan itu (window yang mencakup tanggal-tanggal di `coros`) → catat tanggal mulai plan.
3. Untuk tiap item: `dayNo` = selisih hari antara `date` dan tanggal mulai plan. Tanggal di luar rentang plan → lewati (sebutkan).
   - item `course` → kirim course itu apa adanya (tambah `dayNo`).
   - item `rest` → kirim course istirahat: `sportType` 4, `sections` [], `courseName` & `courseDescription` dari item.
4. Satu panggilan `updateTrainingPlan` (planInfo hanya `planId`) berisi semua hari itu. Hari yang sudah selesai dijalankan akan dilewati Coros; sebutkan kalau ada.
Jangan pernah menulis Plan ID di ringkasan, commit, atau file repo.

## 4. Build & publish
`python3 build.py`. Tidak ada perubahan di git status → jangan commit. Ada → commit dengan pesan:
- ada penyesuaian: `Penyesuaian otomatis: <ringkas, mis. long run Sab 12 Des dipindah ke Min 13 Des>` (+ `; sinkron +N aktivitas` kalau ada),
- hanya sinkron: `Sinkron realisasi (pagi): +N aktivitas, M dilengkapi`.
Push ke main (`git pull --rebase` dulu kalau ditolak). Kalau push memperingatkan "repository moved": `git remote set-url origin https://github.com/ryanepwijaya/JRF2027.git`. Kalau konektor Vercel ada: cek deployment SHA itu di project `prj_UaQEUSuk833L3NnaRb8bx5i0VaG7` sampai READY.

## 5. Ringkasan akhir & notifikasi
Bahasa Indonesia, 1–3 kalimat, ditulis untuk Ryan. **Ada penyesuaian** → sebutkan apa yang berubah dalam bahasa biasa (mis. "Long run Sabtu kemarin tidak tercatat, jadi hari ini (Minggu) jadi long run 13 km. Coros sudah diperbarui."). **Tidak ada penyesuaian** → cukup "Semua sesuai jadwal, tidak ada penyesuaian." Sebutkan masalah kalau ada (konektor gagal, Coros dilewati).
