# Design System · Training Block ("Sudirman Night")

Sumber kebenaran tampilan app ini. **Baca seluruh file ini sebelum mengubah UI apa pun**, lalu ikuti aturannya. Katalog visual semua komponen: **`/design.html`** (dibangun dari CSS yang sama dengan app, jadi selalu sinkron).
Ringkasan visual juga ada di artifact Design System "Training Block" di claude.ai (https://claude.ai/artifact/2SQKRXrPXaSNf2ErKuvADT). Kalau beda, **file ini dan `/design.html` yang menang**; perbarui artifact-nya setelah perubahan besar.

Kalau sebuah perubahan butuh sesuatu yang belum ada di sini (warna, komponen, pola baru), **tambahkan dulu ke file ini dan ke katalog**, baru dipakai. Jangan bikin gaya baru langsung di satu halaman.

---

## 1. Prinsip

1. **Minimalis, data dulu.** Satu kartu = satu ide. Angka besar untuk yang paling penting, sisanya kecil. Tidak ada kotak di dalam kotak kalau bisa dihindari; pakai garis tipis atau jarak.
2. **Intuitif, tanpa teks petunjuk.** Jangan menulis "tap / geser / ketuk / klik untuk…", keterangan ukuran file, atau legenda grafik yang bisa dipahami dari warnanya. Penjelasan **program dan realisasi** (catatan sesi, target, kesimpulan rencana vs realisasi, nutrisi, kalibrasi zona) tetap boleh.
3. **Latar kartu: gradasi polos.** Glow warna di satu pojok yang memudar. **Tidak ada pola titik di dalam kartu.** Pola titik + peta tipis hanya untuk latar halaman (body).
4. **Satu warna = satu makna.** Warna jenis sesi, status, dan race punya arti tetap (bagian 3). Jangan dipakai untuk dekorasi lain.
5. **Bilingual.** Semua teks lewat `L("indonesia", "english")`. Kapitalisasi rapi: JRF, HR, WU · Main · CD, Strava & Coros.
6. **Tanpa target eksplisit di materi publik** (card share, video): tidak ada "sub-4:30", target berat, dsb.

## 2. Teknis dasar

- Satu file: `src/template.html` (HTML + CSS + JS) → `python3 build.py` → `index.html` (+ `design.html`). Push ke `main` = deploy Vercel.
- CSS berlapis: gaya lama di atas, lalu **lapisan v2 di antara `/* V2-START */` dan `/* V2-END */`** yang menimpanya. **Semua gaya baru ditaruh di lapisan v2, sebelum `/* V2-END */`.** Jangan menimpa aturan yang sama berkali-kali; ubah aturan yang sudah ada.
- Tema: `:root` = terang, `[data-theme="dark"]` = gelap (default "auto" ikut sistem). Kartu yang selalu gelap memakai atribut `data-theme="dark"` atau token `--dk-*`.
- Breakpoint: **≤ 900px = HP** (menu bawah, sheet), > 900px = desktop (top nav, grid).
- App selalu dibuka di **Dashboard** (`DEFAULT_VIEW`).

## 3. Token

### 3.1 Warna dasar (berubah per tema)

| Token | Terang | Gelap | Pakai untuk |
|---|---|---|---|
| `--bg` | #f3f0ea | #0a1020 | latar halaman |
| `--paper` | #ffffff | #121b30 | kartu |
| `--soft` / `--s3` | #f6f3ee / #ece7de | #18233b / #22304d | isian di dalam kartu, hover |
| `--ink` / `--ink2` / `--ink3` | #0f1729 / #475266 / #5e6678 | #eef2f8 / #aeb9cc / #8592aa | teks utama / sekunder / label kecil |
| `--line` / `--line2` | #e2dcd1 / #ece7de | #2a3754 / #1f2a44 | garis, border |
| `--accent` | #ff5a1f | #ff5a1f | aksi utama, menu aktif, hari ini |
| `--brand-text` | #c2410c | #ff8a5c | teks oranye di atas kartu biasa |
| `--on-brand` | #1a0800 | #1a0800 | teks di atas oranye |
| `--gold` / `--on-gold` | #f5b82e / #1a1200 | sama | status "Kurang", posisi kamu |
| `--hero` | #1a2746 | #1a2746 | card sesi (hero2) |
| `--motif` | | | warna pola titik/peta latar halaman |

### 3.2 Warna bermakna

| Makna | Token | Catatan |
|---|---|---|
| Easy | `--easy` | hijau |
| Recovery | `--rec` | abu-biru |
| Long run | `--long` | biru |
| Quality / Kualitas | `--qual` | oranye |
| Race / tune-up | `--race` | merah (bendera tune-up di Perjalanan Program) |
| Gym | `--gym` | ungu |
| Selesai | `--ok` / warna jenis sesi (`--kc`) | blok terang = sesi dijalani |
| Kartu race: benchmark | `--c-bench` | #38bdf8 |
| Kartu race: tune-up & simulasi | `--c-tune` | #a78bfa |
| Kartu race: race utama | `--c-race-a` | = `--brand` |

Di dalam komponen sesi, pakai kelas `k-easy · k-recovery · k-long · k-quality · k-race · k-gym` → otomatis mengisi `--kc` (warna), `--kbg` (latar tipis), `--kb` (border).

### 3.3 Permukaan gelap tetap (`--dk-*`)

Untuk card sesi hero2, kartu race di Home, dan apa pun yang harus gelap di dua tema:
`--dk-deep #05080f · --dk-bg #0e1628 · --dk-bg2 #101a30 · --dk-paper #121b30 · --dk-hi #fff · --dk-ink #eef2f8 · --dk-ink2 #aeb9cc · --dk-ink3 #8592aa · --dk-mute #6b7690 · --dk-line`.

### 3.4 Token pendukung (komponen)

| Kelompok | Token | Pakai untuk |
|---|---|---|
| Teks di atas isian | `--on-fill` (putih), `--on-ink`, `--on-ink-2` | teks di atas isian berwarna · di atas isian `--ink` (pill/segmen aktif, tooltip) |
| Border chip jenis sesi | `--easy-b --rec-b --long-b --qual-b --race-b`, `--gym-bg --gym-b --gym-fill` | dipakai otomatis oleh kelas `k-*` |
| Chip status realisasi | `--st-ok --st-part(-bg) --st-miss(-bg) --st-extra(-bg) --st-hot(-bg)`, `--real-bg` | `.st.*`, blok realisasi |
| JAKIM / tune-up lama | `--jk`, `--jk-b` | minggu race tune-up di grafik & daftar minggu |
| Catatan sesi | `--note-bg --note-ink` | `.dnotes` |
| Grafik volume desktop | `--chart-grid --chart-label --chart-split --chart-mark --chart-sel` | SVG grafik (pakai `style="stroke:var(…)"`, atribut SVG tidak bisa `var()`) |
| Aksen di permukaan gelap | `--dk-ok --dk-bad --dk-warn --dk-hot --dk-track --dk-note` | baris rencana vs realisasi & catatan di card sesi |
| Lain-lain | `--hard` (garis tegas timeline) | |

### 3.5 Canvas (card share)

Canvas tidak bisa membaca variabel CSS, jadi nilainya ada di objek **`TOK`** di JS (nilai = token tema gelap) — termasuk `TOK.feel` (skala rasa 1–8), `TOK.confetti`, dan `TOK.onLight` (nilai token tema terang, untuk stiker transparan teks gelap). Kalau warna token tema gelap diubah, **ubah `TOK` juga**. `SC`, `SK`, `SH_GYM`, `SH_FEELC` diturunkan dari `TOK`; jangan tulis hex baru di JS. Warna di HTML/SVG yang dibuat JS memakai `var(--token)` lewat atribut `style`.

### 3.6 Aturan warna

- **Dilarang menulis hex langsung di komponen baru.** Pakai token; kalau butuh warna baru, tambahkan token di blok "TOKEN TAMBAHAN" (awal lapisan v2) + tabel di atas + katalog.
- Variasi transparan dibuat dengan `color-mix(in srgb, var(--token) X%, transparent)`, bukan rgba hex baru.
- Status Desember 2026: **tidak ada hex di komponen** (lapisan lama maupun v2). Hex hanya boleh ada di definisi token (`:root`, `[data-theme="dark"]`), objek `TOK`, dan `#000` di `mask` (alpha, bukan warna). Pertahankan begitu.
- Cara cek cepat: semua `#rrggbb` di CSS harus berada di baris yang diawali `--`.

## 4. Tipografi

| Peran | Font | Ukuran tipikal |
|---|---|---|
| Teks & judul | Plus Jakarta Sans (`--font`) 600–800 | body 15px, judul kartu 17–27px |
| Angka besar | Barlow Condensed (`--disp`) 800, **tegak** (tidak miring) | 56–128px hero, 24–40px stat |
| Label kecil, kode, angka tabel | JetBrains Mono (`--mono`) 600–700 | 10.5–13px |
| Label seksi | Plus Jakarta 800, 11–12px, `letter-spacing .1–.14em`, UPPERCASE, didahului kotak oranye 8px | `.d-lbl` |

Angka diikuti satuan kecil: `56<small>hari lagi</small>`, `6,5<small> km</small>` (satuan pakai `--font`, warna `--ink3`).

## 5. Bentuk & jarak

- Radius: `--rad` 18px (kartu), `--rad-xl` 26–28px (hero, kartu race, sheet), pill 999px, chip kecil 6–12px.
- Padding kartu 18–20px (HP 16–18px). Jarak antar kartu 12–16px. Grid jarak di dalam kartu 6 / 8 / 10 / 12 / 14 / 16px.
- Bayangan: `--shadow` (kartu), `--shadow-pop` (hero/sheet), glow warna lewat `color-mix` pada `box-shadow`, tidak pakai bayangan hitam pekat.

## 6. Komponen

| Komponen | Kelas | Aturan |
|---|---|---|
| Kartu biasa | `.d-card`, `.vcard`, `.pg-card` | `--paper`, border `--line`, `--rad` |
| Label seksi | `.d-lbl` | kotak oranye + teks uppercase, `.go ›` di kanan |
| Card sesi (detail) | `.det.hero2.k-*` | selalu gelap; glow warna sesi di pojok kanan atas; garis rute putus-putus |
| Status sesi selesai | `.st-done` / `.st-part` | gradasi warna sesi (part = gold), **tanpa titik**; badge `✓ Selesai` |
| Status terlewat | `.st-miss` | gelap + arsir miring tipis, teks pudar, badge `Terlewat` |
| Hari ini | `.st-today` | bingkai `--accent` 2px |
| Badge status | `.sbadge.s-done/s-part/s-miss/s-today` | pill kecil uppercase |
| Catatan penyesuaian | `.dnotes` + awalan ↻ (`adjHTML`) | di bawah judul card sesi; sesi pengganti / catatan / "Diganti sesuai realisasi. Rencana awal: …" / "Dipindah ke …" dari penyesuaian otomatis sesi terlewat (`src/adjust.py`). Pakai komponen catatan yang sama, tanpa gaya baru |
| Realisasi di card detail | `.ahero` | muncul di atas saat sesi selesai; rencana awal dilipat di `.hplan` |
| Bar progres minggu | `.wprog` | satu kotak per sesi, warna status |
| Strip minggu | `.wstrip > .wd` | kotak per hari; `.wck` centang |
| Kartu race (Home) | `.bcard.bc2` + `.bmap` | gradasi `--c`, potongan peta (2 lapis: blur + tajam, memudar ke kiri), judul ≤ 2 baris (`.long` untuk nama > 26 karakter), angka hari, baris bawah jarak · tanggal · posisi program, penanda `1 / 6`; tumpukan `data-d` 1/2 bertingkat |
| Ringkasan (Home) | `.ks-*`, `.km-i` | satu baris per hari: lari = bar (lebar ∝ km), gym = titik yang menyala saat selesai; tanpa label Run/Gym; 3 angka kecil dipisah garis |
| Perjalanan program | `.jbar`, `.jseg`, `.jev` | segmen per tahap; benchmark = garis tipis; race = bendera bertiang (`--race`), race utama = bendera `--accent` di ujung |
| Progres · kepala | `.pr-head` + `.sync-chip` | judul + "Sejak 1 Des 2026"; sinkron = chip kecil (ikon + tanggal data terakhir, berputar saat menunggu), **bukan** kartu besar |
| Progres · kartu utama | `.pr-hero`, `.pr-big`, `.pr-mini`, `.pr-side`, `.pr-delta.good/.bad` | satu angka besar (`--disp` 56px) + maks. 3 angka kecil dipisah garis; angka sisi kanan rata kanan |
| Progres · kalender sesi | `.pr-cal > .pr-row`, `.pc.k-* .s-done/.s-part/.s-miss/.s-today`, `.pc.rest` | satu baris per minggu sejak awal program (8 terakhir, sisanya di `<details>`), kotak per hari memakai warna status yang sama dengan strip minggu; km aktual/rencana di kanan; tap kotak = buka sesi |
| Progres · grafik | `svg.pr-chart` (`.pa` area rencana, `.pl` garis rencana putus-putus, `.al/.ad` aktual, `.now` minggu ini, `.tg` garis target, `.wl/.wd` berat) | ukuran viewBox beda HP/desktop (`DESK()`), tanpa legenda; penanda race di sumbu x memakai `--c-bench/--c-tune/--c-race-a` |
| Chip | `.chip`, `.hchip` | pill dengan `--kbg`/`--kc` |
| Tombol utama | `.sync-btn`, `.shr-btn` | `--accent` + `--on-brand` |
| Tombol sekunder | `.vbtn` | `--s3` + `--ink` |
| Menu bawah (HP) | `.bnav` | item aktif: pill oranye transparan + glow di belakang ikon, label oranye tebal; tombol tengah (Hari ini) oranye penuh **hanya saat aktif**, selain itu bulatan gelap bertepi oranye; tinggi diukur JS → `--bnav-h` (sheet, toast, padding halaman mengikuti) |
| Sheet | `.sheet-back > .sheet` | berhenti di atas menu bawah; tap menu menutup sheet |
| Card share (Transparan) | canvas `TP_TPL`, `tpRender`, `tpPal`; sheet `.shr-mode` (tab Story / Transparan), `.shr-tp .tpf` (pratinjau kotak-kotak), `.shr-ink` | stiker PNG tanpa latar, dipotong rapat ke isi; 6 tingkat data (lari: Jarak → Tiga angka → Sesi → Split → Rute → Lengkap; gym: Durasi → Tiga angka → Sesi → Set → Daftar gerakan → Lengkap), tingkat tanpa data disembunyikan; teks **Putih** (bayangan halus) atau **Gelap** (aksen memakai `TOK.onLight` = token tema terang); aksi **Salin** (clipboard PNG) & **Simpan** (share sheet / unduh) |
| Card share (Story) | canvas `SH_TPL` | 1080×1920, zona aman atas 300 / bawah 1580, latar `shBg` (glow warna sesi + grid titik + peta), satu card = satu ide; gym ungu. Split lari (`shSplits`, `shTable`, stiker `tpR4`): bagian WU / MAIN / CD ditandai garis tipis di batasnya + label "WU · 1,5 km" (`shSegs`, `shSegLines`; jarak dari step workout, label inti pakai warna sesi, lainnya `ink3`) |

### 6.1 Halaman Progres

Progres menjawab **empat pertanyaan**, satu tab masing-masing, dengan deret **Rekor program** (`.pr-recs`: lari terjauh, km tercepat, minggu terbanyak, load tertinggi, set terberat; `.is-new` + label "Baru" kalau rekor pecah minggu ini) di atas tab: **Konsisten** (sesi dijalankan, streak, minggu lengkap, jam latihan, kalender, eksekusi sesi) · **Daya tahan** (beban 7 hari vs rata-rata 4 minggu + penanda naik terlalu cepat >×1,3, disiplin easy/long di bawah batas HR `.pr-pill`, pace inti sesi kualitas vs target, long run rencana vs aktual, efisiensi aerobik, benchmark & race) · **Kekuatan** (paling naik sejak awal, beban terberat per gerakan `.pr-lift` + sparkline — untuk gerakan *assisted* bantuan makin ringan = naik, volume per minggu Lower/Upper/SC) · **Tubuh** (berat menuju target 63 kg dengan tenggat = awal Training Block `BLK0.start` atau `body.json target_date`; grafik memuat jalur rencana putus-putus `.gp` dari berat awal ke target + garis hari ini; status "Sesuai jalur"/"x kg di atas jalur"; perlu turun kg/minggu, laju sekarang & perkiraan tanggal target setelah ≥ 3 timbangan dengan keterangan "sebelum tenggat"/"telat ±n mgg"; komposisi tubuh).
- Periode semua angka = **sejak awal program**. Angka mingguan tempatnya di Dashboard, jangan diulang di sini.
- Persentase baru muncul kalau sudah ≥ 3 sesi; sebelum itu cukup `x / y`.
- **Data belum cukup → kartu tetap tampil**: angka diganti `–` (`.pr-na`) + penghitung kecil (`.pr-cnt`, mis. `1/3 timbangan`, `hari 6/7`, `0/5 minggu`); grafik tetap digambar kerangkanya (sumbu, garis rencana, slot minggu samar `.bf`, `–` di tengah `.pr-ce`). Penghitung = informasi, bukan petunjuk. Yang disembunyikan hanya yang tidak relevan (mis. gerakan yang tidak pernah dilakukan).
- Komposisi tubuh: 4 metrik utama (lemak %, massa lemak, otot rangka, visceral), sisanya di `Metrik lain`; selisih vs scan pertama berwarna `good/bad`.
- Benchmark & race: hasil yang sudah ada + **satu** berikutnya (jadwal lengkap ada di Overview).

## 7. Larangan (ringkas)

- ❌ Hex baru di komponen · ❌ pola titik di dalam kartu · ❌ teks petunjuk cara pakai · ❌ legenda grafik yang bisa dibaca dari warna · ❌ angka miring (italic) untuk hero baru · ❌ menimpa aturan CSS yang sama di banyak tempat · ❌ variabel CSS yang belum didefinisikan (cek blok token) · ❌ target eksplisit di materi publik · ❌ logo/ikon baru tanpa dicatat di sini.

## 8. Checklist sebelum push perubahan UI

1. Pakai token & komponen yang ada (bagian 3 & 6).
2. Cek tema gelap **dan** terang, HP 390px **dan** desktop ≥ 1280px.
3. Buka `/design.html`: komponen yang diubah tetap rapi.
4. Kalau menambah token/komponen: perbarui file ini + katalog di `src/design.html`.
