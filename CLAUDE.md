# Instruksi untuk Claude

Repo ini adalah web app latihan pribadi Ryan (Training Block). Lihat `README.md` untuk struktur dan alur data.

## Wajib sebelum menyentuh tampilan

1. **Baca `DESIGN.md` sampai habis** sebelum mengubah HTML/CSS/JS yang memengaruhi tampilan (termasuk card share di canvas).
2. Pakai token dan komponen yang sudah ada. **Jangan menulis warna hex baru** dan jangan membuat gaya baru di satu halaman saja.
3. Butuh warna/komponen/pola baru? Tambahkan dulu ke `DESIGN.md` dan katalog `src/design.html`, baru dipakai.
4. Gaya baru ditaruh di lapisan v2 (sebelum `/* V2-END */` di `src/template.html`).

## Alur kerja

- Edit `src/template.html` (tampilan) atau `src/plan.py` (program) → `python3 build.py` (menghasilkan `index.html` dan `design.html`) → commit → push `main` (Vercel deploy otomatis). Ryan sudah mengizinkan push langsung ke `main` untuk app ini.
- Cek di tema gelap & terang, lebar HP (390px) & desktop (≥ 1280px), dan buka `/design.html`.
- Jangan pernah menampilkan URL sesi Claude atau data sensitif di app (lihat `api/sync.js`).
- Teks app bilingual lewat `L("id", "en")`. Tanpa teks petunjuk cara pakai (lihat DESIGN.md · Prinsip).
