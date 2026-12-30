# -*- coding: utf-8 -*-
"""Generator data program lari JRF 2027 (Ryan)."""
import json, datetime as dt

D = dt.date

# ---------------- Libur nasional & cuti bersama 2027 (SKB 3 Menteri, 15 Sep 2026) ----------------
HOLIDAYS = {
    D(2026,12,24): "Cuti Bersama Natal",
    D(2026,12,25): "Hari Raya Natal",
    D(2027,1,1): "Tahun Baru Masehi",
    D(2027,1,5): "Isra Mikraj",
    D(2027,2,5): "Cuti Bersama Imlek",
    D(2027,2,6): "Tahun Baru Imlek",
    D(2027,3,8): "Hari Suci Nyepi",
    D(2027,3,9): "Cuti Bersama Idulfitri",
    D(2027,3,10): "Idulfitri 1448 H",
    D(2027,3,11): "Idulfitri 1448 H",
    D(2027,3,12): "Cuti Bersama Idulfitri",
    D(2027,3,15): "Cuti Bersama Idulfitri",
    D(2027,3,25): "Cuti Bersama Wafat Yesus Kristus",
    D(2027,3,26): "Wafat Yesus Kristus",
    D(2027,3,28): "Paskah",
    D(2027,5,1): "Hari Buruh",
    D(2027,5,6): "Kenaikan Yesus Kristus",
    D(2027,5,17): "Iduladha 1448 H",
    D(2027,5,18): "Cuti Bersama Iduladha",
    D(2027,5,19): "Cuti Bersama Waisak",
    D(2027,5,20): "Hari Raya Waisak",
    D(2027,6,1): "Hari Lahir Pancasila",
    D(2027,6,6): "1 Muharam 1449 H",
    D(2027,8,15): "Maulid Nabi",
    D(2027,8,17): "HUT RI ke-82",
}
RAMADAN = (D(2027,2,8), D(2027,3,9))

# ---------------- Helper sesi ----------------
def r1(x): return round(x + 1e-9, 1)

def sess(kind, title, wu, main, cd, target, notes="", tag=None):
    total = r1(wu["km"] + main["km"] + cd["km"])
    return dict(kind=kind, title=title, wu=wu, main=main, cd=cd, target=target,
                notes=notes, km=total, tag=tag)

def W(km, desc): return dict(km=km, desc=desc)
def M(km, desc, steps=None): return dict(km=km, desc=desc, steps=steps or [])

HR_T = lambda rng, note="": dict(mode="HR", range=rng, note=note)
PACE_T = lambda rng, note="": dict(mode="Pace", range=rng, note=note)

EZ_HR = "135–148 bpm"      # sampai 29 Des 2026; mulai 30 Des → EZ_HR baru di bawah (setelah Tahap 0)
EZ_OLD = EZ_HR
REC_HR = "≤ 135 bpm"
LR1_HR = "140–152 bpm"     # sampai 27 Des 2026; mulai 2 Jan → 143–155, seperempat akhir sampai 160
LR2_HR = "145–155 bpm"
LR_TAIL_HR, LR_TAIL_MAX = "143–155 bpm", 160

WU_EASY = W(1.0, "Jog sangat pelan, HR ≤ 135. Biarkan badan panas pelan-pelan.")
CD_EASY = W(1.0, "Turunkan tempo, jog santai HR ≤ 145 (3 menit pertama abaikan HR, biarkan turun sendiri).")

def easy(title, main_km, desc, steps=None, notes="", wu=None, cd=None, hr=None):
    return sess("easy", title, wu or WU_EASY, M(main_km, desc, steps), cd or CD_EASY,
                HR_T(hr or EZ_HR, "Pace ikut HR. Kalau panas dan HR naik, pelankan, jangan dipaksa."), notes)

def recovery(title, main_km, desc, notes="", steps=None):
    return sess("recovery", title, W(0.5, "Jog super pelan, hampir jalan, HR ≤ 125."),
                M(main_km, desc, steps), W(0.5, "Jog super pelan, HR ≤ 135."),
                HR_T(REC_HR, "Tujuannya sirkulasi darah, bukan latihan. Lebih pelan = lebih benar."), notes)

def longrun(title, total_km, desc, hr, notes="", steps=None, wu_km=1.5, cd_km=1.0):
    main_km = r1(total_km - wu_km - cd_km)
    if hr == LR_TAIL_HR and not steps:  # seperempat akhir (dibulatkan 0,5 km) boleh sampai LR_TAIL_MAX
        tail = max(0.5, int(main_km * 0.25 * 2 + 0.5) / 2); f = lambda x: f"{x:g}".replace(".", ",")
        steps = [f"{f(r1(main_km - tail))} km pertama: HR 143–155", f"{f(tail)} km terakhir: HR boleh sampai {LR_TAIL_MAX}"]
    return sess("long", title,
                W(wu_km, "Jog pelan HR ≤ 140, mulai lebih lambat dari pace steady."),
                M(main_km, desc, steps),
                W(cd_km, "Jog santai HR ≤ 145 (3 menit pertama abaikan HR, biarkan turun sendiri), lalu jalan 3–5 menit."),
                HR_T(hr, "Steady = nyaman, masih bisa ngobrol kalimat pendek. Enjoy the view."), notes)

def quality(title, wu, main_km, desc, steps, cd, target, notes=""):
    return sess("quality", title, wu, M(main_km, desc, steps), cd, target, notes)

# pace zones
T1, T2 = "5:50–6:05 /km", "5:35–5:50 /km"
I1, I2 = "5:05–5:20 /km", "4:55–5:10 /km"
R_ = "4:40–4:55 /km"
HMP = "6:00–6:10 /km"

WU_Q = W(2.0, "1.6 km jog easy HR ≤ 140, lalu 4 × 100 m strides (jog 100 m di antaranya).")
WU_Q25 = W(2.5, "2.1 km jog easy HR ≤ 140, lalu 4 × 100 m strides (jog 100 m di antaranya).")
WU_Q15 = W(1.5, "1.1 km jog easy HR ≤ 140, lalu 4 × 100 m strides.")
CD_Q = W(1.5, "Jog santai HR ≤ 145 (3 menit pertama abaikan HR, biarkan turun sendiri). Jangan langsung berhenti.")
CD_Q2 = W(2.0, "Jog santai HR ≤ 145 (3 menit pertama abaikan HR, biarkan turun sendiri), 500 m terakhir paling pelan.")

LONG_FUEL = "Bawa minum. Latihan asupan: gel/karbo tiap ±45 menit (mulai menit ke-45)."
LONG_FUEL_RACE = "Simulasi race: gel tiap 40–45 menit + minum sedikit tiap 2,5–3 km (seperti WS JRF). Catat apa yang cocok di perut."

# ---------------- FASE A · Persiapan Umum: Diet & Base (Sel/Rab/Sab; Tahap 2 tambah easy Minggu) ----------------
# struktur: list minggu; tiap minggu dict hari->sesi (key: 'tue','wed','sat','sun')
P1 = []
def p1(block, tue=None, wed=None, sat=None, sun=None, note=""):
    P1.append(dict(block=block, tue=tue, wed=wed, sat=sat, sun=sun, note=note))

# Easy Minggu Tahap 2: lari ke-4, sehari setelah long run. Pendek, pelan, tujuannya volume aerobik tanpa beban.
SUN_HR = "130–145 bpm"
def sun_easy(km, title="Easy Minggu — Kaki Pasca Long Run", desc="Easy pendek sehari setelah long run. Lebih pelan dari Selasa, napas bisa ngobrol penuh.", notes="", steps=None):
    return sess("easy", title, W(0.5, "Jog super pelan, HR ≤ 130."), M(r1(km - 1.0), desc, steps), W(0.5, "Jog pelan sampai napas tenang."),
                HR_T(SUN_HR, "Kaki berat itu normal. Kalau HR naik di atas 145, jalan sebentar. Kalau kaki benar-benar sakit (bukan pegal), skip."), notes)


# ---------------- TAHAP 0: Base Awal (1–27 Des 2026) ----------------
P0 = []
def p0(block, tue=None, wed=None, sat=None, note=""):
    P0.append(dict(block=block, tue=tue, wed=wed, sat=sat, note=note))

p0("reset",
   tue=easy("Easy Konstan Pulang Kantor", 4.5, "Easy rata dari awal sampai akhir. Cocok dijalankan malam sepulang kerja.",
            notes="Kalau pulang larut, treadmill di gym juga dihitung."),
   wed=quality("Progression Run 5 km", WU_Q, 5.0, "Mulai santai, makin cepat tiap segmen. Selesai dengan perasaan masih bisa lanjut.",
        ["2 km steady HR 140–148", "2 km @ 6:20–6:35 /km", "1 km @ 5:55–6:05 /km"],
        CD_Q, PACE_T("6:35 → 5:55 /km (makin cepat)", "Segmen terakhir kontrol, bukan sprint. HR ≤ 172.")),
   sat=longrun("Long Run Steady — Rute Sudirman–Thamrin", 12, "Steady konstan, jalur lurus dan rata.", LR1_HR),
   note="Minggu pertama program. Volume normal, 3 lari: easy, progression, long run.")
p0("reset",
   tue=easy("Easy + Strides", 5.0, "Easy run lalu strides di akhir supaya kaki tetap lincah.",
            ["4,4 km easy (HR 135–148)", "6 × 100 m strides (± 85% effort, rileks), jalan/jog 100 m di antaranya"]),
   wed=quality("Fartlek Terkontrol 6 × 400 m", WU_Q, 4.8, "Potongan 400 m nyaman-berat, bukan kejar kecepatan. Bagian easy tetap jalan terus.",
        ["6 × (400 m @ 5:45–6:00 /km + 400 m easy jog)"],
        CD_Q, PACE_T("5:45–6:00 /km (bagian cepat)", "Nyaman-berat, napas masih teratur. HR ≤ 170; kalau lewat, pelankan.")),
   sat=longrun("Long Run Steady — Loop Senayan", 13, "Steady konstan, loop Senayan. Bawa minum.", LR1_HR),
   note="Ada fartlek pertama. Long run naik 1 km.")
p0("reset",
   tue=easy("Easy Progresif Ringan", 5.0, "Mulai di HR 135, naik pelan sampai HR 147 di km terakhir.",
            ["Km 1–2: HR 135–140", "Km 3–4: HR 141–145", "Km 5: HR 145–148"]),
   wed=quality("Tempo Terkontrol 2 × 2 km", WU_Q, 4.4, "Tempo sedikit di bawah threshold: kerja, tapi masih bisa ngomong kalimat pendek.",
        ["2 × 2 km @ 6:05–6:20 /km", "Recovery: jog 400 m di antaranya"],
        CD_Q, PACE_T("6:05–6:20 /km", "HR ≤ 168. Kalau lewat di tengah rep, turunkan 10 dtk/km.")),
   sat=longrun("Long Run Steady — Rute Baru", 14, "Steady santai, pilih rute yang belum pernah dilewati supaya tidak bosan.", LR1_HR, LONG_FUEL),
   note="Minggu terberat tahap ini: tempo pertama dan long run 14 km.")
p0("reset",
   tue=easy("Easy + Drills Lari", 5.0, "Drills di km pertama main set, lalu easy biasa.",
            ["2 × 30 m A-skip, B-skip, high knees, butt kicks (jalan balik sebagai recovery)", "Sisanya easy HR 135–148"]),
   wed=quality("Fartlek Ringan 6 × 300 m", WU_Q, 3.6, "Sesi pendek supaya kaki tetap ingat kecepatan sebelum libur Natal.",
        ["6 × (300 m @ 5:50–6:05 /km + 300 m easy jog)"],
        CD_Q, PACE_T("5:50–6:05 /km (bagian cepat)", "Ringan saja, ini minggu santai. HR ≤ 170.")),
   sat=longrun("Long Run Steady — Rute Bebas Libur Natal", 12, "Steady santai, rute bebas.", LR1_HR),
   note="Minggu lebih ringan. Kamis cuti bersama dan Jumat Natal dikosongkan (sesuai aturan libur).")

# W0 (1–3 Jan)
# Zona HR baru mulai 30 Des 2026 (kalibrasi tes ambang 16 Des + tes ngobrol): easy 140–153, long run 143–155 (akhir sampai 160).
EZ_HR, LR1_HR = "140–153 bpm", LR_TAIL_HR
p1("pembuka",
   tue=easy("Easy Penutup Tahun", 4.0, hr=EZ_OLD, desc="Easy rata, santai. Refleksi setahun lari sambil jalan.",
            notes="Kalau lembur akhir tahun, treadmill juga oke."),
   wed=easy("Easy Malam Tahun Baru + Pickup", 4.0, "Easy dengan 4 pickup pendek di km terakhir supaya kaki tetap ringan.",
            ["3,4 km easy (HR 140–153)", "4 × 100 m pickup ringan, jog 100 m di antaranya"]),
   sat=longrun("Long Run Pembuka 2027", 12,
   "Steady santai, rute favorit. Long run pertama di tahun 2027.", LR1_HR),
   note="Minggu pergantian tahun. Jumat 1 Jan libur Tahun Baru.")

# --- Base Maintenance W1–W5
p1("base_maint",
   wed=quality("Strides & Form", W(1.0, "Jog pelan HR ≤ 135."), 5.0,
        "Easy run dengan sisipan strides untuk menjaga kelincahan kaki.",
        ["4 km easy (HR 140–153)", "6 × 100 m strides (± 85% effort, rileks, bukan sprint)", "Recovery: jalan/jog 100 m tiap strides"],
        W(1.0, "Jog santai HR ≤ 145 (3 menit pertama abaikan HR, biarkan turun sendiri)."), HR_T(EZ_HR, "Strides dirasakan, bukan dikejar angka pace."), "Selasa libur (Isra Mikraj), jadi minggu ini 2 sesi saja."),
   sat=longrun("Long Run Steady — Rute Sudirman–Thamrin", 14,
        "Steady konstan. Jalur lurus dan rata, nikmati kotanya pagi-pagi.", LR1_HR))
p1("base_maint",
   tue=easy("Easy Konstan", 5.0, "Lari easy rata dari awal sampai akhir. Fokus napas hidung–mulut tenang."),
   wed=quality("Fartlek Terkontrol 4 × 600/400", WU_Q, 4.0, "Fartlek berbasis jarak, ritme main-main. Nyaman-berat, bukan ngebut.",
        ["4 × (600 m @ 6:00–6:15 /km + 400 m easy)", "Bagian easy tetap jalan terus, jangan berhenti"],
        CD_Q, PACE_T("6:00–6:15 /km (bagian cepat)", "HR ≤ 170 di bagian cepat.")),
   sat=longrun("Long Run Steady — Loop GBK", 15, "Steady konstan, loop luar GBK (± 2,3 km/putaran). Gampang cari minum.", LR1_HR))
p1("base_maint",
   tue=easy("Easy Progresif Ringan", 5.0, "Mulai di HR 140, naik pelan. 1 km terakhir di HR 150–153.",
            ["Km 1–3: HR 140–147", "Km 4–5: HR 147–153"]),
   wed=quality("Cruise Interval Terkontrol 3 × 1 km", WU_Q, 3.8, "Sedikit di bawah threshold dalam potongan pendek. Kontrol, bukan kejar.",
        ["3 × 1 km @ 6:00–6:10 /km", "Recovery: 400 m jog easy di antara repetisi"],
        CD_Q, PACE_T("6:00–6:10 /km", "HR ≤ 172. Rep terakhir sama cepat dengan rep pertama, tanpa memaksa.")),
   sat=longrun("Long Run Steady — Rute Kuningan–Menteng", 16, "Steady, rute rindang Menteng. Variasikan jalan supaya tidak bosan.", LR1_HR, LONG_FUEL))
p1("base_maint",
   tue=easy("Easy + Strides", 4.0, "Easy run lalu tutup dengan strides di 500 m terakhir main set.",
            ["3,5 km easy", "4 × 100 m strides di 500 m terakhir"]),
   wed=quality("Time Trial 5K (Benchmark #1)", WU_Q, 5.0, "Tes 5K all-out tapi terkontrol. Hasilnya jadi patokan pace fase ini.",
        ["Km 1: sedikit di bawah target, jangan meledak", "Km 2–4: tahan ritme", "Km 5: habiskan"],
        CD_Q, PACE_T("All-out terkontrol", "Catat waktu & HR rata-rata. Patokan pace T dari hasil 5K: ≤ 25:00 → 5:35–5:50; 25:01–26:00 → 5:45–6:00; 26:01–27:00 → tetap 5:50–6:05; 27:01–28:00 → 5:55–6:10; > 28:00 → 6:00–6:15."),
        "Minggu cutback: volume turun, satu tes kualitas."),
   sat=longrun("Long Run Steady Pendek — Recovery Week", 12, "Steady santai, pemulihan setelah time trial.", LR1_HR))
p1("base_maint",
   tue=easy("Easy + Drills Lari", 5.0, "Drills di km pertama main set, lalu easy biasa.",
            ["2 × 30 m A-skip, B-skip, high knees, butt kicks (jalan balik sebagai recovery)", "Sisanya easy HR 140–153"]),
   wed=quality("Hill Repeats Flyover 5 × 200 m", WU_Q25, 2.0, "Tanjakan pendek untuk kekuatan kaki (ramp flyover/parkir).",
        ["5 × 200 m tanjakan, effort kuat tapi terkontrol, form tegak", "Turun 200 m jog pelan sebagai recovery"],
        CD_Q2, PACE_T("Effort kuat terkontrol (pace abaikan di tanjakan)", "Fokus dorongan pinggul & lengan. HR ≤ 172 di puncak.")),
   sat=longrun("Long Run Steady — Penutup Pra-Ramadhan", 16, "Steady konstan. Long run 'normal' terakhir sebelum Ramadhan.", LR1_HR, LONG_FUEL + " Sabtu ini libur Imlek, jadwal tetap jalan."))

# --- Ramadan deload W6–W9
RN = "Ramadhan: lari setelah tarawih (treadmill/outdoor malam) atau 'ngabuburun' pendek sebelum berbuka. Jangan lari kualitas saat puasa."
p1("ramadan",
   tue=easy("Easy Pasca-Tarawih (Treadmill)", 3.0, "Treadmill 0–1% incline, easy rata. Minum cukup setelah berbuka.", notes=RN),
   wed=quality("Easy + 4 Strides", W(1.0, "Jog pelan HR ≤ 135."), 3.0, "Easy pendek, strides untuk jaga 'rasa cepat'.",
        ["2,6 km easy", "4 × 100 m strides rileks"], W(1.0, "Jog santai."), HR_T(EZ_HR, "Lakukan setelah tarawih."), RN),
   sat=longrun("Steady Malam Pasca-Tarawih", 10, "Steady ringan, treadmill atau outdoor malam. Ini menjaga base, bukan membangun.", EZ_HR, RN))
p1("ramadan",
   tue=easy("Ngabuburun Pre-Buka", 2.0, "Super santai, selesai pas azan Magrib. Bawa air untuk berbuka.",
            wu=W(1.0, "Jog super pelan HR ≤ 130."), cd=W(1.0, "Jog/jalan pelan."), hr="≤ 140 bpm", notes=RN),
   wed=easy("Easy Progresif Ringan (Malam)", 3.0, "Pasca-tarawih. Mulai HR 140, 1 km terakhir HR 150.", notes=RN),
   sat=longrun("Steady Malam — Treadmill Incline 1%", 11, "Steady konstan di treadmill 1%, nonton kajian/podcast biar nggak bosan.", EZ_HR, RN))
p1("ramadan",
   tue=easy("Easy Treadmill Incline 1%", 3.0, "Easy rata di incline 1%, cadence ringan.", notes=RN),
   wed=quality("Pickup Ringan 6 × 200 m", W(1.0, "Jog pelan HR ≤ 135."), 3.5, "Sentuhan kecepatan ringan, bukan sesi berat.",
        ["6 × 200 m pickup @ ± 5:45 /km", "Recovery: 200 m jog easy", "Sisa jarak easy"],
        W(1.0, "Jog santai."), PACE_T("± 5:45 /km (pickup)", "Hanya setelah tarawih, perut sudah terisi."), RN),
   sat=longrun("Steady Malam — Rute Taman", 12, "Steady santai, rute taman/komplek yang aman malam hari.", EZ_HR, RN + " Bawa minum."))
p1("ramadan",
   tue=easy("Ngabuburun Pre-Buka", 2.0, "Super santai menjelang Magrib.", wu=W(1.0, "Jog super pelan HR ≤ 130."),
            cd=W(1.0, "Jog/jalan pelan."), hr="≤ 140 bpm", notes=RN),
   wed=quality("Easy + 4 Strides (Malam)", W(1.0, "Jog pelan HR ≤ 135."), 3.0, "Easy pendek + strides.",
        ["2,6 km easy", "4 × 100 m strides rileks"], W(1.0, "Jog santai."), HR_T(EZ_HR, "Setelah tarawih."), RN),
   sat=longrun("Steady Malam Penutup Ramadhan", 10, "Steady santai. Persiapan mudik/Lebaran.", EZ_HR, RN))

# --- Lebaran W10
p1("lebaran",
   sat=longrun("Lari Lebaran — Steady Santai", 10, "Steady santai di mana pun kamu mudik. Nikmati jalan kampung.", LR1_HR,
               "Selasa & Rabu libur Lebaran, dikosongkan."),
   note="Minggu Lebaran: Nyepi, cuti bersama, Idulfitri. Hanya Sabtu yang terprogram.")

# --- Rebuild Base W11–W14
p1("rebuild",
   tue=easy("Easy Kembali ke Ritme", 4.0, "Easy rata. Badan mungkin berat pasca-Lebaran, itu wajar."),
   wed=quality("Easy + 6 Strides", W(1.0, "Jog pelan HR ≤ 135."), 5.0, "Re-entry: easy dengan strides.",
        ["4,4 km easy", "6 × 100 m strides"], W(1.0, "Jog santai."), HR_T(EZ_HR, "Strides rileks, form tegak.")),
   sat=longrun("Long Run Steady — Re-Entry", 12, "Steady santai, cek kondisi.", LR1_HR),
   sun=sun_easy(4.0, "Easy Minggu — Pertama", "Lari ke-4 mulai minggu ini. Pendek dulu, cuma biasakan kaki lari dua hari berturut-turut."))
p1("rebuild",
   tue=easy("Easy Cadence Focus", 5.0, "Easy, tiap awal km jaga cadence 180+ selama 200 m, lalu natural.",
            ["5 × (200 m cadence 180+ / 800 m natural)"]),
   wed=quality("Progression Run 5 km (Re-Entry)", WU_Q, 5.0, "Bangun lagi rasa cepat setelah Lebaran. Selesai dengan perasaan masih bisa lanjut.",
        ["2 km steady HR 140–148", "2 km @ 6:20–6:35 /km", "1 km @ 5:55–6:05 /km"],
        CD_Q, PACE_T("6:35 → 5:55 /km (makin cepat)", "Segmen terakhir kontrol, bukan sprint. HR ≤ 172.")),
   sat=longrun("Long Run Steady — Rute Kanal Banjir Timur/Barat", 14, "Steady di rute baru yang panjang dan lurus.", LR1_HR),
   sun=sun_easy(5.0, "Easy Minggu Paskah", "Easy pendek pasca long run. Hari Paskah, jadwal tetap jalan."),
   note="Kamis cuti bersama (Wafat Yesus Kristus), lari tetap Rabu.")
p1("rebuild",
   tue=easy("Easy Konstan", 5.0, "Easy rata, fokus relaks bahu."),
   wed=quality("Tempo Progresif 4 km", WU_Q, 4.0, "Mulai di steady, akhiri di threshold.",
        ["Km 1: 6:30 /km", "Km 2: 6:15 /km", "Km 3: 6:00 /km", "Km 4: 5:50 /km"], CD_Q2,
        PACE_T("6:30 → 5:50 /km (turun tiap km)", "HR guard ≤ 176.")),
   sat=longrun("Long Run Steady — Loop GBK", 16, "Steady konstan, loop GBK.", LR1_HR, LONG_FUEL),
   sun=sun_easy(5.0))
p1("rebuild",
   tue=easy("Easy + Strides", 4.6, "Easy, tutup dengan strides.", ["4 km easy", "6 × 100 m strides"]),
   wed=quality("Ladder 400-800-1200-800-400", WU_Q, 5.2, "Tangga naik-turun, ritme interval.",
        ["400 m @ 5:10", "800 m @ 5:20", "1200 m @ 5:40", "800 m @ 5:20", "400 m @ 5:10", "Recovery: 400 m jog tiap rep"],
        CD_Q, PACE_T("5:10–5:40 /km sesuai rep", "HR guard ≤ 183 di rep pendek.")),
   sat=longrun("Long Run Steady — Rute Pesisir PIK/Ancol", 17, "Steady, rute baru dekat laut. Berangkat subuh, angin pagi enak.", LR1_HR, LONG_FUEL),
   sun=sun_easy(6.0))

# --- Aerobic Build W15–W19
p1("aerobic",
   tue=easy("Easy Rute Baru (Eksplorasi)", 6.0, "Easy di rute yang belum pernah kamu lewati. Biar nggak bosan."),
   wed=quality("Cruise Interval 3 × 1,5 km", WU_Q, 5.3, "Threshold lebih panjang per rep.",
        ["3 × 1,5 km @ T (" + T1 + ")", "Recovery: 400 m jog"], CD_Q, PACE_T(T1, "HR guard ≤ 178.")),
   sat=longrun("Long Run Steady — Sudirman CFD Vibes", 18, "Steady konstan, rute protokol. Long run 18K pertama fase ini.", LR1_HR, LONG_FUEL),
   sun=sun_easy(6.0, "Easy Minggu — CFD", "Easy pendek pasca long run. Kalau sempat, lari di Car Free Day Sudirman."))
p1("aerobic",
   tue=easy("Easy Negative Split", 6.0, "3 km pertama HR 140–145, 3 km kedua HR 147–153."),
   wed=quality("Time Trial 10K (Benchmark)", WU_Q, 10.0, "Tes 10K terkontrol di tengah Aerobic Rebuild. Hasilnya dipakai untuk menyetel pace HM menjelang JAKIM.",
        ["Km 1–2: 5–10 dtk lebih lambat dari target, jangan meledak", "Km 3–8: tahan ritme rata", "Km 9–10: habiskan"],
        CD_Q, PACE_T("All-out terkontrol", "Catat waktu & HR rata-rata. Pace HM ≈ pace 10K + 15–20 dtk/km; MP ≈ pace 10K + 45–50 dtk/km (sudah koreksi panas Jakarta)."),
        "Pilih rute datar dan minim lampu merah (atau treadmill 1%)."),
   sat=longrun("Long Run Steady — Loop Senayan–Kebayoran", 16, "Steady santai, 3 hari setelah time trial. Jangan dikejar.", LR1_HR, LONG_FUEL),
   sun=sun_easy(5.0))
p1("aerobic",
   tue=easy("Easy + Strides (Cutback)", 4.0, "Easy pendek + strides.", ["3,4 km easy", "6 × 100 m strides"]),
   wed=quality("Drills & Strides Session", W(1.0, "Jog pelan HR ≤ 135."), 5.0, "Teknik lari: drills + strides, kaki tetap segar.",
        ["1 km easy", "2 × 30 m: A-skip, B-skip, high knees, butt kicks, carioca", "8 × 100 m strides", "Sisanya easy"],
        W(1.0, "Jog santai."), HR_T(EZ_HR, "Fokus kualitas gerak, bukan capek.")),
   sat=longrun("Long Run Steady Pendek — Cutback", 14, "Steady santai. Sabtu ini Hari Buruh, jadwal tetap jalan.", LR1_HR),
   sun=sun_easy(4.0, "Easy Minggu (Cutback)", "Easy pendek. Minggu cutback, jangan ditambah."),
   note="Minggu cutback: volume turun untuk menyerap latihan.")
p1("aerobic",
   tue=easy("Easy Konstan Panjang", 6.0, "Easy rata, sedikit lebih panjang dari biasanya."),
   wed=quality("Cruise Interval 5 × 1 km", WU_Q, 6.6, "Threshold dalam potongan 1 km, volume naik sedikit dari Januari.",
        ["5 × 1 km @ T (" + T1 + ")", "Recovery: 400 m jog easy di antara repetisi"],
        CD_Q, PACE_T(T1, "HR guard ≤ 178. Sabtu long run 20K pertama, jadi rep terakhir tetap terkontrol.")),
   sat=longrun("Long Run Steady — 20K Pertama", 20, "Steady konstan. Milestone 20K fase diet.", LR1_HR, LONG_FUEL),
   sun=sun_easy(6.0),
   note="Kamis libur Kenaikan Yesus Kristus. Lari kualitas tetap Rabu.")
p1("aerobic",
   tue=easy("Easy Progresif", 6.0, "Mulai HR 140, akhiri HR 153.", ["Km 1–3: HR 140–145", "Km 4–6: HR 147–153"]),
   wed=quality("Progression Run 8 km", W(1.0, "Jog pelan HR ≤ 135."), 8.0, "Naik bertahap dari easy ke threshold.",
        ["3 km easy (HR 140–153)", "3 km steady @ 6:25–6:35 /km", "2 km @ T " + T1],
        W(1.0, "Jog santai HR ≤ 145 (3 menit pertama abaikan HR, biarkan turun sendiri)."), PACE_T("6:35 → 5:55 /km", "HR guard ≤ 176.")),
   sat=longrun("Long Run Steady — Rute Pesisir", 21, "Steady konstan. Long run terpanjang fase diet.", LR1_HR, LONG_FUEL),
   sun=sun_easy(5.0, "Easy Minggu — Pasca 21K", "Sehari setelah long run terpanjang. Super santai, boleh lebih pendek kalau kaki berat."))

# --- Pre-JAKIM Sharpening W20–W22
p1("prejakim",
   sat=longrun("Long Run Steady — Minggu Iduladha", 18, "Steady konstan.", LR1_HR, LONG_FUEL),
   sun=sun_easy(6.0, "Easy Minggu — Tambal Volume", "Selasa & Rabu kosong karena libur, jadi easy Minggu ini sedikit lebih panjang."),
   note="Iduladha, cuti bersama, dan Waisak: Selasa & Rabu dikosongkan.")
p1("prejakim",
   tue=easy("Easy + Strides", 6.0, "Easy + strides.", ["5,4 km easy", "6 × 100 m strides"]),
   wed=quality("HM Pace 3 × 2 km", WU_Q, 6.8, "Latihan pace target JAKIM.",
        ["3 × 2 km @ HM pace (6:00–6:10 /km)", "Recovery: 400 m jog"], CD_Q,
        PACE_T(HMP, "HM pace ini estimasi. Sesuaikan dengan hasil TT 5K: HM pace ≈ pace 5K + 45–50 dtk.")),
   sat=longrun("Long Run Steady — Terakhir Sebelum JAKIM", 18, "Steady konstan, rute favorit.", LR1_HR, LONG_FUEL),
   sun=sun_easy(5.0))
p1("prejakim",
   wed=quality("Tempo 4 km @ HM Pace", WU_Q, 4.0, "Sesi tajam terakhir sebelum JAKIM.",
        ["4 km kontinu @ HM pace 6:00–6:10 /km"], CD_Q, PACE_T(HMP, "Harus terasa terkontrol. Kalau berat, JAKIM jangan dipaksa cepat.")),
   sat=longrun("Steady Pendek — Taper Mini", 12, "Steady santai, kaki disegarkan.", LR1_HR),
   sun=sun_easy(4.0, "Easy Minggu — Seminggu Sebelum JAKIM", "Easy pendek + 4 strides di akhir. 1 Muharam, jadwal tetap jalan. Kaki harus segar untuk JAKIM Minggu depan.", steps=["2,6 km easy", "4 × 100 m strides rileks"]),
   note="Selasa libur Hari Lahir Pancasila. Minggu 1 Muharam tetap easy pendek.")

# ---------------- FASE B · Persiapan Spesifik 20 minggu (Sel/Rab/Sab/Min) ----------------
P2 = []
def p2(block, tue=None, wed=None, sat=None, sun=None, note=""):
    P2.append(dict(block=block, tue=tue, wed=wed, sat=sat, sun=sun, note=note))

def mp_t(rng): return PACE_T(rng, "Pace utama, HR guard 155–163. Kalau HR > 165 sebelum separuh sesi, turunkan 5–10 dtk/km.")

# B1 — JAKIM
p2("jakim",
   tue=easy("Easy + Strides", 6.4, "Easy, kaki dijaga segar.", ["5,8 km easy", "6 × 100 m strides"]),
   wed=quality("Sharpener 3 × 1 km HM Pace", WU_Q, 3.8, "Pengingat ritme race, bukan sesi berat.",
        ["3 × 1 km @ HM pace (6:00–6:10 /km)", "Recovery: 400 m jog"], CD_Q, PACE_T(HMP, "Harus terasa mudah.")),
   sat=sess("easy", "Shakeout Pra-JAKIM", W(0.5, "Jog super pelan."),
        M(3.0, "Shakeout + 3 strides, lalu istirahat, siapkan race kit.", ["2,6 km jog santai", "3 × 100 m strides"]),
        W(0.5, "Jog super pelan."), HR_T("≤ 140 bpm", "Pendek saja.")),
   sun=sess("race", "RACE: Jakarta International Marathon — Half Marathon (tune-up)", W(1.5, "1 km jog pelan + 3 strides, 15–20 menit sebelum start."),
        M(21.1, "HM all-out terkontrol. Hasilnya dipakai menghitung MP tahap ini.",
          ["Km 0–5: 5–10 dtk lebih lambat dari target (HR ≤ 165)", "Km 5–16: target pace", "Km 16–21: habiskan kalau masih ada"]),
        W(1.0, "Jalan/jog pelan setelah finish."),
        PACE_T("Target ± 6:00–6:10 /km", "Rumus kalibrasi: MP tahap ini = pace HM JAKIM + 25–30 dtk/km."),
        "Target 6:00–6:10 realistis kalau BB sudah ± 66 kg dan TT 10K ≤ 56:00. Kalau belum, pakai 6:10–6:20 /km. Catat: waktu, HR rata-rata, rasa di km 15–21."),
   note="Minggu 1 tahap: JAKIM HM sebagai tes awal. Minggu (race) menggantikan recovery run.")
# B2 — recovery
p2("jakim",
   tue=recovery("Recovery Pasca-JAKIM", 4.0, "Recovery murni, kaki dikendurkan."),
   wed=easy("Easy + 4 Strides", 5.4, "Easy, cek kaki sudah pulih.", ["5 km easy", "4 × 100 m strides kalau kaki enak"]),
   sat=longrun("Long Run Steady Santai", 14, "Steady santai, belum dipaksa.", LR2_HR),
   sun=recovery("Recovery Flat", 4.0, "Rute rata, super santai."),
   note="Minggu pemulihan setelah JAKIM. Belum ada sesi kualitas.")

# Base Building B3–B7
p2("base",
   tue=easy("Easy Konstan", 6.0, "Easy rata, mulai bangun volume."),
   wed=quality("Fartlek Km 800/400", WU_Q, 7.2, "Fartlek berbasis jarak, ritme threshold.",
        ["6 × (800 m @ 5:40–5:55 /km + 400 m easy)"], CD_Q, PACE_T("5:40–5:55 /km (bagian cepat)", "HR guard ≤ 178.")),
   sat=longrun("Long Run Steady — Loop GBK", 20, "Steady konstan.", LR2_HR, LONG_FUEL),
   sun=recovery("Recovery Treadmill 0%", 4.0, "Treadmill 0%, sambil nonton. Santai total."))
p2("base",
   tue=easy("Easy Progresif", 7.0, "Mulai HR 140, akhiri HR 153.", ["Km 1–4: HR 140–147", "Km 5–7: HR 147–153"]),
   wed=quality("Hill Repeats 8 × 200 m + Easy", WU_Q25, 4.2, "Kekuatan tanjakan untuk betis & glute.",
        ["8 × 200 m tanjakan, effort kuat, form tegak", "Turun 200 m jog pelan", "Setelah set: 1 km easy datar"],
        CD_Q2, PACE_T("Effort ± 5K di tanjakan", "Pace abaikan di tanjakan. HR boleh sampai 182.")),
   sat=longrun("Long Run Steady — Rute Kanal Banjir", 22, "Steady konstan, rute panjang & lurus.", LR2_HR, LONG_FUEL),
   sun=recovery("Recovery Taman Kota", 5.0, "Rute taman, permukaan lembut kalau ada."))
p2("base",
   tue=easy("Easy + Drills", 7.0, "Drills di awal, lalu easy.",
            ["2 × 30 m A-skip, B-skip, high knees, butt kicks", "Sisanya easy HR 140–153"]),
   wed=quality("Threshold Kontinu 5 km", WU_Q, 5.0, "Tempo kontinu, belajar 'nyaman-tidak-nyaman'.",
        ["5 km kontinu @ T (5:35–5:50 /km)"], CD_Q, PACE_T(T2, "HR guard ≤ 178. Pace rata, bukan makin cepat.")),
   sat=longrun("Long Run Steady — Eksplorasi Rute Baru", 24, "Steady, coba rute yang belum pernah. Pecah bosan.", LR2_HR, LONG_FUEL),
   sun=recovery("Recovery Flat", 5.0, "Rute rata, super santai."))
p2("base",
   tue=easy("Easy Konstan (Cutback)", 5.0, "Easy rata, volume turun."),
   wed=quality("Repetisi 10 × 400 m", WU_Q, 5.8, "Kecepatan & ekonomi lari.",
        ["10 × 400 m @ R (4:40–4:55 /km)", "Recovery: 200 m jog"], CD_Q, PACE_T(R_, "Rileks di kecepatan. Jangan tegang di bahu.")),
   sat=longrun("Long Run Steady Pendek — Cutback", 16, "Steady santai.", LR2_HR),
   sun=recovery("Recovery + 4 Strides", 4.0, "Recovery, akhiri 4 strides ringan kalau kaki enak.", steps=["3,6 km recovery", "4 × 100 m strides opsional"]),
   note="Minggu cutback.")
p2("base",
   tue=easy("Easy Rute Baru", 8.0, "Easy di rute baru."),
   wed=quality("MP Intro 3 × 3 km", WU_Q, 10.0, "Kenalan dengan marathon pace.",
        ["3 × 3 km @ MP (6:45–6:55 /km)", "Recovery: 500 m jog easy"], CD_Q, mp_t("6:45–6:55 /km (MP awal)"),
        "MP awal ini asumsi. Setelah JAKIM: MP = pace HM JAKIM + 25–30 dtk/km."),
   sat=longrun("Long Run Steady — 25K", 25, "Steady konstan, rute favorit.", LR2_HR, LONG_FUEL_RACE),
   sun=recovery("Recovery Treadmill 0%", 5.0, "Treadmill, santai total."))

# Build W8–W13
p2("build",
   tue=easy("Easy + Strides", 8.0, "Easy + strides.", ["7,4 km easy", "6 × 100 m strides"]),
   wed=quality("Cruise Interval 4 × 2 km", WU_Q, 9.2, "Threshold panjang, fondasi stamina.",
        ["4 × 2 km @ T (5:35–5:50 /km)", "Recovery: 400 m jog"], CD_Q, PACE_T(T2, "HR guard ≤ 178.")),
   sat=longrun("Long Run Steady — Rute Sudirman–Kota Tua", 26, "Steady, rute lurus ke arah Kota Tua.", LR2_HR, LONG_FUEL_RACE),
   sun=recovery("Recovery Flat", 5.0, "Super santai."))
p2("build",
   tue=easy("Medium Easy", 9.0, "Easy rata, sedikit lebih panjang."),
   wed=quality("MP Kontinu 8 km", WU_Q, 8.0, "MP kontinu pertama.",
        ["8 km kontinu @ MP (6:40–6:50 /km)"], CD_Q2, mp_t("6:40–6:50 /km")),
   sat=longrun("Long Run Steady — 28K", 28, "Steady konstan, rute pesisir/rindang.", LR2_HR, LONG_FUEL_RACE),
   sun=recovery("Recovery Taman", 5.0, "Santai, permukaan lembut kalau ada."))
p2("build",
   tue=easy("Easy Konstan (Cutback)", 6.0, "Easy rata."),
   wed=quality("Yasso 6 × 800 m", WU_Q, 6.8, "Sesi klasik marathoner.",
        ["6 × 800 m @ 5:00–5:10 /km", "Recovery: 400 m jog"], CD_Q, PACE_T("5:00–5:10 /km", "HR boleh 175–185.")),
   sat=longrun("Long Run Steady Pendek — Cutback", 20, "Steady santai.", LR2_HR, LONG_FUEL),
   sun=recovery("Recovery Flat (Maulid)", 4.0, "Super santai. Hari libur Maulid, tapi akhir pekan tetap jalan."),
   note="Minggu cutback.")
p2("build",
   wed=quality("MP Sandwich 4–1–4", WU_Q, 9.0, "Dua blok MP dipisah 1 km easy.",
        ["4 km @ MP (6:35–6:45 /km)", "1 km easy", "4 km @ MP (6:35–6:45 /km)"], CD_Q, mp_t("6:35–6:45 /km")),
   sat=longrun("Long Run Steady — 29K", 29, "Steady konstan.", LR2_HR, LONG_FUEL_RACE),
   sun=recovery("Recovery Treadmill 0%", 6.0, "Santai total."),
   note="Selasa libur HUT RI, dikosongkan.")
p2("build",
   tue=easy("Medium Easy Panjang", 10.0, "Easy rata, medium-long midweek."),
   wed=quality("Over-Under 6 × (600/400)", WU_Q, 6.0, "Ganti-ganti sedikit di atas & di bawah threshold, kontinu.",
        ["6 × (600 m @ 5:30–5:40 /km + 400 m @ 6:30–6:40 /km), tanpa berhenti"], CD_Q,
        PACE_T("5:30–5:40 / 6:30–6:40 /km", "Belajar membuang laktat sambil tetap lari. HR guard ≤ 180.")),
   sat=longrun("Long Run Steady — 30K", 30, "Steady konstan. Long run 30K pertama tahap ini.", LR2_HR, LONG_FUEL_RACE),
   sun=recovery("Recovery Flat", 6.0, "Super santai."))
p2("build",
   tue=easy("Easy + Strides", 7.4, "Easy + strides.", ["6,8 km easy", "6 × 100 m strides"]),
   wed=quality("Sharpener 4 × 1 km HM Pace", WU_Q, 5.2, "Ingatkan ritme race sebelum time trial.",
        ["4 × 1 km @ HM pace (5:50–6:00 /km)", "Recovery: 400 m jog"], CD_Q, PACE_T("5:50–6:00 /km", "Harus terasa mudah.")),
   sat=sess("race", "HM Time Trial (Benchmark #2)", W(2.0, "1,6 km jog easy + 4 strides."),
        M(21.1, "Time trial HM solo atau race HM resmi kalau ada. Ini cek realistis target 4:30.",
          ["Km 0–5: sedikit di bawah target", "Km 5–16: tahan pace rata", "Km 16–21: habiskan"]),
        W(1.0, "Jalan/jog pelan."),
        PACE_T("Target ± 5:50–6:00 /km", "Kalau HM ≤ 2:07, target 4:30 realistis. Kalau > 2:12, turunkan target ke 4:40–4:45."),
        LONG_FUEL_RACE),
   sun=recovery("Recovery Pasca-TT", 5.0, "Recovery murni."),
   note="Minggu time trial: Sabtu HM TT menggantikan long run.")

# Peak W14–W17
p2("peak",
   tue=easy("Easy Pemulihan Pasca-TT", 7.0, "Easy pelan, di bawah HR 145.", hr="135–145 bpm"),
   wed=quality("Progression Run 10 km", W(1.0, "Jog pelan HR ≤ 135."), 10.0, "Easy → MP → threshold.",
        ["4 km easy (HR 140–153)", "3 km @ MP (6:25–6:35 /km)", "3 km @ T (5:35–5:50 /km)"],
        W(1.0, "Jog santai."), PACE_T("Easy → 6:30 → 5:40 /km", "HR guard ≤ 178.")),
   sat=longrun("Long Run Steady — 30K", 30, "Steady konstan.", LR2_HR, LONG_FUEL_RACE),
   sun=recovery("Recovery Taman", 6.0, "Santai."))
p2("peak",
   tue=easy("Medium Easy Panjang", 10.0, "Easy rata, medium-long."),
   wed=quality("MP Kontinu 10 km", WU_Q, 10.0, "MP kontinu, makin dekat ke target race.",
        ["10 km kontinu @ MP (6:25–6:35 /km)"], CD_Q, mp_t("6:25–6:35 /km")),
   sat=longrun("Long Run Steady — 32K", 32, "Steady konstan. Berangkat sepagi mungkin (sebelum Subuh), sholat di jalan seperti race nanti.", LR2_HR, LONG_FUEL_RACE),
   sun=recovery("Recovery Treadmill 0%", 6.0, "Santai total."))
p2("peak",
   tue=easy("Easy Konstan (Cutback)", 7.0, "Easy rata."),
   wed=quality("Interval 5 × 1 km", WU_Q, 6.6, "VO2 terakhir sebelum puncak.",
        ["5 × 1 km @ I (4:55–5:10 /km)", "Recovery: 400 m jog"], CD_Q, PACE_T(I2, "HR boleh 175–185.")),
   sat=longrun("Long Run Steady — Cutback 22K", 22, "Steady santai.", LR2_HR, LONG_FUEL),
   sun=recovery("Recovery Flat", 5.0, "Santai."),
   note="Minggu cutback sebelum long run terpanjang.")
p2("peak",
   tue=easy("Medium Easy Panjang", 10.0, "Easy rata."),
   wed=quality("MP 2 × 5 km", WU_Q, 10.5, "MP dalam dua blok, dekat target race.",
        ["2 × 5 km @ MP (6:20–6:30 /km)", "Recovery: 500 m jog"], CD_Q, mp_t("6:20–6:30 /km")),
   sat=longrun("Long Run Steady — 33K Dress Rehearsal", 33,
        "Steady konstan dengan full race kit: sepatu, baju, gel, jam start sama seperti JRF. Opsional: 3 km terakhir di MP kalau badan masih enak.",
        LR2_HR, LONG_FUEL_RACE + " Ini long run terpanjang. Latih juga jeda sholat Subuh.",
        steps=["Km 1–27: steady HR 145–155", "Km 28–30,5 (opsional): MP 6:25–6:30 /km, hanya kalau HR masih ≤ 158"]),
   sun=recovery("Recovery Flat", 6.0, "Super santai."),
   note="Minggu puncak. Setelah ini taper.")

# Taper W18–W20
p2("taper",
   tue=easy("Easy Konstan", 8.0, "Easy rata, volume mulai turun."),
   wed=quality("MP Kontinu 8 km", WU_Q, 8.0, "Ritme race, volume lebih kecil.",
        ["8 km kontinu @ MP (6:20–6:28 /km)"], CD_Q, mp_t("6:20–6:28 /km")),
   sat=longrun("Long Run Steady — Taper 24K", 24, "Steady santai.", LR2_HR, LONG_FUEL_RACE),
   sun=recovery("Recovery Treadmill 0%", 5.0, "Santai."))
p2("taper",
   tue=easy("Easy + Strides", 6.0, "Easy + strides.", ["5,4 km easy", "6 × 100 m strides"]),
   wed=quality("MP 3 × 2 km", W(1.5, "1,1 km jog easy + 4 strides."), 6.8, "Pengingat ritme race.",
        ["3 × 2 km @ MP (6:20–6:28 /km)", "Recovery: 400 m jog"], CD_Q, mp_t("6:20–6:28 /km")),
   sat=longrun("Long Run Steady — Taper 16K", 16, "Steady santai, kaki disegarkan.", LR2_HR, LONG_FUEL),
   sun=recovery("Recovery Flat", 4.0, "Super santai."))
p2("taper",
   tue=easy("Easy + 2 × 1 km MP", 5.0, "Easy dengan sentuhan MP.", ["1,5 km easy", "2 × 1 km @ MP 6:24 /km (jog 500 m)", "Sisanya easy"]),
   wed=easy("Shakeout + 3 × 400 m MP", 3.0, "Pendek. Rasakan pace race, lalu selesai.", ["1 km easy", "3 × 400 m @ MP 6:24 /km (jog 200 m)", "Sisanya easy"]),
   sat=sess("easy", "Shakeout Pra-Race", W(0.5, "Jog super pelan."),
        M(2.0, "Shakeout + 3 strides. Ambil race pack, siapkan race kit, tidur awal.", ["1,7 km jog santai", "3 × 100 m strides"]),
        W(0.5, "Jog super pelan."), HR_T("≤ 140 bpm", "Pendek saja.")),
   sun=sess("race", "🏁 RACE DAY: Jakarta Running Festival 2027 — Full Marathon", W(0.5, "Jog sangat pelan 5 menit + 2 strides sebelum masuk start."),
        M(42.2, "Target finish ≤ 4:30 (COT 5 jam, cadangan 30 menit untuk sholat, WS, darurat).",
          ["Km 0–5: 6:35–6:40 /km (sengaja lebih lambat, HR ≤ 155)",
           "Km 5–21: 6:22–6:26 /km, HR ≤ 162. Lewat 162? Pelankan 10 dtk/km. Di Bormar HR sudah 160+ sejak km 4 dan mulai jalan di km 27",
           "Km 21–30: tahan 6:24, HR ≤ 166",
           "Sholat Subuh: berhenti di titik aman, ± 5–7 menit, sudah dihitung di cadangan",
           "Km 30–42: tahan 6:24. Kalau masih kuat di km 35, baru naikkan tempo",
           "Gel tiap 40–45 menit, minum sedikit di tiap WS"]),
        W(0.0, "Jalan pelan setelah finish, minum, makan."),
        PACE_T("6:24 /km rata-rata (4:30)", "Pace final ditentukan dari HM TT W13. Jangan ikut-ikutan pace orang di 10 km pertama.")),
   note="Race week. Total minggu ini sudah termasuk 42,2 km race.")

# ---------------- Rakit kalender ----------------
STAGE = {
  "reset":"Base Awal",
  "pembuka":"Pembuka", "base_maint":"Base Maintenance", "ramadan":"Ramadhan Deload", "lebaran":"Lebaran",
  "rebuild":"Rebuild", "aerobic":"Aerobic Build", "prejakim":"Pre-JAKIM", "jakim":"JAKIM & Recovery",
  "base":"Base Building", "build":"Build", "peak":"Peak", "taper":"Taper & Race",
}
REMAP = {"pasca":"b0","reset":"b0","pembuka":"b1","base_maint":"b1","ramadan":"b1","lebaran":"b1",
         "rebuild":"b2","aerobic":"b2","prejakim":"b2",
         "jakim":"b3","base":"b3","build":"b4","peak":"b5","taper":"b6"}
BLOCKS = {
  "b0": dict(fuel="Defisit · diet dimulai", no=0, code="", name="Base Awal", phase=1, color="#14b8a6",
             desc="1 – 27 Des. Langsung ke ritme normal: 3 lari/minggu (easy, quality, long run). Quality bergantian progression, fartlek, tempo. Long run 12 → 14 km, minggu ke-4 lebih ringan karena libur Natal. Diet mulai jalan."),
  "b1": dict(fuel="Defisit · minggu Ramadhan: puasa saja, tanpa defisit tambahan", no=1, code="", name="Base & Diet", phase=1, color="#0ea5e9",
             desc="1 Jan – 14 Mar. Jaga base pasca-Bormar sambil fokus diet & gym: 3 lari/minggu, long run steady 12–16 km. Di dalamnya ada Ramadhan deload (± 20 km/minggu, lari setelah tarawih) dan minggu Lebaran."),
  "b2": dict(fuel="Defisit · minggu menjelang JAKIM: jaga", no=2, code="", name="Aerobic Rebuild", phase=1, color="#22c55e",
             desc="15 Mar – 6 Jun. Bangun lagi base aerobik pasca-Lebaran, sekarang 4 lari/minggu (tambah easy pendek hari Minggu): long run naik 12 → 21 km, kualitas threshold/interval ringan, ditutup pertajaman HM pace menuju JAKIM."),
  "b3": dict(fuel="Defisit ringan · minggu JAKIM: jaga", no=3, code="1", name="Base Building", phase=2, color="#ec4899",
             desc="7 Jun – 25 Jul. Dibuka JAKIM HM sebagai tes awal (hasilnya menentukan MP), 1 minggu pemulihan, lalu volume naik 40 → 55 km dan long run 20 → 25 km. Kenalan dengan MP."),
  "b4": dict(fuel="Isi bahan bakar · stop defisit", no=4, code="2", name="Build", phase=2, color="#6366f1",
             desc="26 Jul – 5 Sep. Marathon specific: MP kontinu, cruise interval, Yasso, long run 26 → 30 km. Ditutup HM Time Trial sebagai cek realistis target 4:30."),
  "b5": dict(fuel="Isi bahan bakar", no=5, code="3", name="Peak", phase=2, color="#e11d48",
             desc="6 Sep – 3 Okt. Minggu terberat: long run 30–33 km, MP 10 km. Dress rehearsal full race kit di W17."),
  "b6": dict(fuel="Isi bahan bakar · carb-load menjelang race", no=6, code="4", name="Taper & Race", phase=2, color="#ca8a04",
             desc="4 – 24 Okt. Volume turun bertahap, intensitas MP dijaga. Puncaknya JRF Full Marathon, Minggu 24 Okt 2027."),
}

DAYNAMES = ["Senin","Selasa","Rabu","Kamis","Jumat","Sabtu","Minggu"]
KEYS = {1:"tue",2:"wed",5:"sat",6:"sun"}


# ---------------- GYM ----------------
# Sampai 20 Des 2026 & mulai 22 Mar 2027: Senin lower, Kamis upper, Jumat shoulder & core.
# 21 Des 2026 – 21 Mar 2027 (Minggu tanpa lari): Senin core, Kamis shoulder, Jumat upper, Minggu lower — Senin & Kamis puasa, gym pagi setelah Subuh.
# Gerakan diambil dari log Hevy/Strava Ryan (alat yang tersedia di gym-nya).
# 10 menu (A–J) per hari, bergiliran tiap minggu. Tiap menu disusun dari slot yang sama supaya seimbang:
#  Lower: squat/press · hinge · unilateral/isolasi · glute · betis · tibialis (+ aksesori pinggul)
#  Upper: press dada · tarik vertikal · row · aksesori dada · biceps · triceps
#  Shoulder & core: bahu ×2 · core ×3 · kaki bawah ringan (besok long run)
TIB = ("Weighted Tibialis",3)
L_ = lambda *x: list(x)
GYM_MENU = {
  "lower": dict(focus="Lower Body", menus={
      "A": L_(("Squat (Machine)",4),("Romanian Deadlift (Barbell)",4),("Bulgarian Split Squat (Dumbbell)",3),("Hip Thrust (Smith Machine)",3),("Standing Calf Raise (Machine)",4),TIB),
      "B": L_(("Leg Press (Machine)",4),("Romanian Deadlift (Dumbbell)",4),("Lying Leg Curl (Machine)",3),("Hip Thrust (Dumbbell)",3),("Calf Press (Machine)",4),TIB,("Hip Abduction (Machine)",2)),
      "C": L_(("Squat (Smith Machine)",4),("Deadlift (Smith Machine)",4),("Lying Leg Curl (Machine)",3),("Hip Abduction (Machine)",3),("Standing Calf Raise (Smith)",4),TIB,("Hip Adduction (Machine)",2)),
      "D": L_(("Bulgarian Split Squat (Dumbbell)",4),("Romanian Deadlift (Barbell)",4),("Leg Extension (Machine)",3),("Hip Thrust (Smith Machine)",3),("Standing Calf Raise (Machine)",4),TIB),
      "E": L_(("Squat (Machine)",4),("Deadlift (Dumbbell)",4),("Lying Leg Curl (Machine)",3),("Hip Thrust (Dumbbell)",3),("Calf Press (Machine)",4),TIB,("Hip Adduction (Machine)",2)),
      "F": L_(("Leg Press (Machine)",4),("Romanian Deadlift (Barbell)",4),("Bulgarian Split Squat (Dumbbell)",3),("Hip Abduction (Machine)",3),("Standing Calf Raise (Machine)",4),TIB),
      "G": L_(("Squat (Smith Machine)",4),("Romanian Deadlift (Dumbbell)",4),("Leg Extension (Machine)",3),("Hip Thrust (Smith Machine)",3),("Calf Press (Machine)",4),TIB),
      "H": L_(("Squat (Machine)",4),("Deadlift (Smith Machine)",4),("Bulgarian Split Squat (Dumbbell)",3),("Hip Thrust (Dumbbell)",3),("Standing Calf Raise (Smith)",4),TIB),
      "I": L_(("Leg Press (Machine)",4),("Deadlift (Dumbbell)",4),("Leg Extension (Machine)",3),("Hip Thrust (Smith Machine)",3),("Standing Calf Raise (Machine)",4),TIB,("Hip Abduction (Machine)",2)),
      "J": L_(("Bulgarian Split Squat (Dumbbell)",4),("Romanian Deadlift (Barbell)",4),("Lying Leg Curl (Machine)",3),("Hip Abduction (Machine)",3),("Calf Press (Machine)",4),TIB,("Hip Adduction (Machine)",2))}),
  "upper": dict(focus="Upper Body", menus={
      "A": L_(("Incline Chest Press (Machine)",4),("Lat Pulldown (Cable)",4),("Seated Cable Row - V Grip (Cable)",4),("Chest Fly (Machine)",3),("Bicep Curl (Dumbbell)",3),("Triceps Rope Pushdown",3)),
      "B": L_(("Incline Bench Press (Dumbbell)",4),("Pull Up (Assisted)",4),("Bent Over Row (Barbell)",4),("Chest Dip (Assisted)",3),("Bicep Curl (Cable)",3),("Triceps Extension (Dumbbell)",3)),
      "C": L_(("Chest Press (Machine)",4),("Single Arm Lat Pulldown",4),("Dumbbell Row",4),("Cable Fly Crossovers",3),("Bicep Curl (Barbell)",3),("Skullcrusher (Dumbbell)",3)),
      "D": L_(("Bench Press (Dumbbell)",4),("Lat Pulldown (Cable)",4),("Bent Over Row (Dumbbell)",4),("Chest Fly (Machine)",3),("Bicep Curl (Dumbbell)",3),("Triceps Rope Pushdown",3)),
      "E": L_(("Incline Chest Press (Machine)",4),("Pull Up (Assisted)",4),("Seated Cable Row - V Grip (Cable)",4),("Pullover (Dumbbell)",3),("Bicep Curl (Cable)",3),("Triceps Extension (Dumbbell)",3)),
      "F": L_(("Incline Bench Press (Dumbbell)",4),("Single Arm Lat Pulldown",4),("Bent Over Row (Barbell)",4),("Cable Fly Crossovers",3),("Bicep Curl (Dumbbell)",3),("Skullcrusher (Dumbbell)",3)),
      "G": L_(("Chest Press (Machine)",4),("Lat Pulldown (Cable)",4),("Dumbbell Row",4),("Chest Dip (Assisted)",3),("Bicep Curl (Barbell)",3),("Triceps Rope Pushdown",3)),
      "H": L_(("Bench Press (Dumbbell)",4),("Pull Up (Assisted)",4),("Seated Cable Row - V Grip (Cable)",4),("Chest Fly (Machine)",3),("Bicep Curl (Cable)",3),("Skullcrusher (Dumbbell)",3)),
      "I": L_(("Incline Chest Press (Machine)",4),("Single Arm Lat Pulldown",4),("Bent Over Row (Dumbbell)",4),("Chest Dip (Assisted)",3),("Bicep Curl (Dumbbell)",3),("Triceps Extension (Dumbbell)",3)),
      "J": L_(("Incline Bench Press (Dumbbell)",4),("Lat Pulldown (Cable)",4),("Bent Over Row (Barbell)",4),("Pullover (Dumbbell)",3),("Bicep Curl (Cable)",3),("Triceps Rope Pushdown",3))}),
  "sc": dict(focus="Shoulder & Core", menus={
      "A": L_(("Lateral Raise (Dumbbell)",4),("Face Pull",3),("Plank",3),("Dead Bug",3),("Side Plank",3),("Standing Calf Raise (Machine) — ringan",3)),
      "B": L_(("Lateral Raise (Dumbbell)",4),("Face Pull",3),("Lying Leg Raise",3),("Russian Twist (Bodyweight)",3),("Superman",3),("Weighted Tibialis — ringan",2)),
      "C": L_(("Shoulder Press (Dumbbell)",3),("Lateral Raise (Dumbbell)",3),("Plank",3),("Flutter Kicks",3),("Superman",3),("Weighted Tibialis — ringan",2)),
      "D": L_(("Seated Shoulder Press (Machine)",3),("Face Pull",3),("Dead Bug",3),("Side Plank",3),("Russian Twist (Bodyweight)",3),("Standing Calf Raise (Machine) — ringan",3)),
      "E": L_(("Lateral Raise (Dumbbell)",4),("Front Raise (Dumbbell)",3),("Lying Leg Raise",3),("Plank",3),("Superman",3),("Weighted Tibialis — ringan",2)),
      "F": L_(("Overhead Press (Dumbbell)",3),("Face Pull",3),("Sit Up",3),("Side Plank",3),("Dead Bug",3),("Standing Calf Raise (Machine) — ringan",3)),
      "G": L_(("Lateral Raise (Dumbbell)",4),("Shrug (Dumbbell)",3),("Plank",3),("Russian Twist (Bodyweight)",3),("Flutter Kicks",3),("Weighted Tibialis — ringan",2)),
      "H": L_(("Shoulder Press (Dumbbell)",3),("Face Pull",3),("Lying Leg Raise",3),("Dead Bug",3),("Superman",3),("Standing Calf Raise (Machine) — ringan",3)),
      "I": L_(("Seated Shoulder Press (Machine)",3),("Lateral Raise (Dumbbell)",3),("Side Plank",3),("Sit Up",3),("Plank",3),("Weighted Tibialis — ringan",2)),
      "J": L_(("Lateral Raise (Dumbbell)",4),("Face Pull",3),("Flutter Kicks",3),("Russian Twist (Bodyweight)",3),("Dead Bug",3),("Standing Calf Raise (Machine) — ringan",3))}),
}
# Mulai 21 Des 2026 (minggu pra-blok tanpa lari Minggu): Senin core · Kamis shoulder · Jumat upper · Minggu lower.
# Senin & Kamis hari puasa dan gym pagi setelah Subuh → sesi berat (lower, upper) di hari tidak puasa.
GYM_MENU["core"] = dict(focus="Core", menus={
  "A": L_(("Plank",3),("Dead Bug",3),("Cable Crunch",3),("Hanging Knee Raise",3),("Russian Twist (Bodyweight)",3),("Side Plank",3),("Back Extension (Hyperextension)",3)),
  "B": L_(("Ab Wheel",3),("Bird Dog",3),("Crunch (Machine)",3),("Lying Leg Raise",3),("Pallof Press (Cable)",3),("Side Plank",3),("Superman",3)),
  "C": L_(("Plank",3),("Hollow Hold",3),("Cable Woodchop",3),("Hanging Knee Raise",3),("Bicycle Crunch",3),("Dead Bug",3),("Back Extension (Hyperextension)",3)),
  "D": L_(("Ab Wheel",3),("Side Plank",3),("Cable Crunch",3),("Flutter Kicks",3),("Russian Twist (Bodyweight)",3),("Bird Dog",3),("Superman",3)),
  "E": L_(("Plank",3),("Pallof Press (Cable)",3),("Crunch (Machine)",3),("Lying Leg Raise",3),("Mountain Climber",3),("Dead Bug",3),("Back Extension (Hyperextension)",3)),
  "F": L_(("Hollow Hold",3),("Side Plank",3),("Cable Woodchop",3),("Hanging Knee Raise",3),("Sit Up",3),("Bird Dog",3),("Superman",3)),
  "G": L_(("Ab Wheel",3),("Dead Bug",3),("Cable Crunch",3),("V Up",3),("Russian Twist (Bodyweight)",3),("Side Plank",3),("Back Extension (Hyperextension)",3)),
  "H": L_(("Plank",3),("Pallof Press (Cable)",3),("Bicycle Crunch",3),("Lying Leg Raise",3),("Flutter Kicks",3),("Bird Dog",3),("Superman",3)),
  "I": L_(("Hollow Hold",3),("Side Plank",3),("Crunch (Machine)",3),("Hanging Knee Raise",3),("Cable Woodchop",3),("Dead Bug",3),("Back Extension (Hyperextension)",3)),
  "J": L_(("Ab Wheel",3),("Bird Dog",3),("Cable Crunch",3),("Mountain Climber",3),("Russian Twist (Bodyweight)",3),("Side Plank",3),("Superman",3))})
GYM_MENU["shoulder"] = dict(focus="Shoulder", menus={
  "A": L_(("Shoulder Press (Dumbbell)",4),("Lateral Raise (Dumbbell)",4),("Face Pull",3),("Front Raise (Dumbbell)",3),("Rear Delt Reverse Fly (Machine)",3),("Shrug (Dumbbell)",3)),
  "B": L_(("Seated Shoulder Press (Machine)",4),("Lateral Raise (Cable)",4),("Reverse Fly (Dumbbell)",3),("Arnold Press (Dumbbell)",3),("Face Pull",3),("Shrug (Dumbbell)",3)),
  "C": L_(("Overhead Press (Barbell)",4),("Lateral Raise (Dumbbell)",4),("Rear Delt Reverse Fly (Machine)",3),("Front Raise (Cable)",3),("Upright Row (Cable)",3),("Shrug (Dumbbell)",3)),
  "D": L_(("Arnold Press (Dumbbell)",4),("Lateral Raise (Machine)",4),("Face Pull",3),("Front Raise (Dumbbell)",3),("Reverse Fly (Dumbbell)",3),("Shrug (Barbell)",3)),
  "E": L_(("Shoulder Press (Dumbbell)",4),("Lateral Raise (Cable)",4),("Rear Delt Reverse Fly (Machine)",3),("Front Raise (Dumbbell)",3),("Face Pull",3),("Shrug (Dumbbell)",3)),
  "F": L_(("Seated Shoulder Press (Machine)",4),("Lateral Raise (Dumbbell)",4),("Reverse Fly (Dumbbell)",3),("Upright Row (Cable)",3),("Face Pull",3),("Shrug (Barbell)",3)),
  "G": L_(("Overhead Press (Barbell)",4),("Lateral Raise (Machine)",4),("Face Pull",3),("Arnold Press (Dumbbell)",3),("Rear Delt Reverse Fly (Machine)",3),("Shrug (Dumbbell)",3)),
  "H": L_(("Arnold Press (Dumbbell)",4),("Lateral Raise (Dumbbell)",4),("Rear Delt Reverse Fly (Machine)",3),("Front Raise (Cable)",3),("Face Pull",3),("Shrug (Dumbbell)",3)),
  "I": L_(("Shoulder Press (Dumbbell)",4),("Lateral Raise (Cable)",4),("Reverse Fly (Dumbbell)",3),("Front Raise (Dumbbell)",3),("Upright Row (Cable)",3),("Shrug (Barbell)",3)),
  "J": L_(("Seated Shoulder Press (Machine)",4),("Lateral Raise (Machine)",4),("Face Pull",3),("Arnold Press (Dumbbell)",3),("Rear Delt Reverse Fly (Machine)",3),("Shrug (Dumbbell)",3))})
OLD_SPLIT = {0: "lower", 3: "upper", 4: "sc"}
NEW_SPLIT = {0: "core", 3: "shoulder", 4: "upper", 6: "lower"}

VARIANTS = "ABCDEFGHIJ"
GYM_NOTES = {
  "f1":      {"lower":"Fase bangun kekuatan: 8–12 rep, beban naik bertahap, sisakan 1–2 rep.",
              "upper":"8–12 rep, beban naik bertahap. Fokus dada & punggung (bahu dilatih Jumat).",
              "sc":"Bahu 12–15 rep. Core terkontrol. Aksesori kaki ringan saja, besok long run.",
              "core":"Hari puasa, gym pagi setelah Subuh. Gerak terkontrol, napas teratur, jangan sampai gagal rep.",
              "shoulder":"Hari puasa, gym pagi setelah Subuh. Bahu 10–15 rep, sisakan 2 rep. Besok upper body, bahu depan jangan dihabiskan.",
              "upper_n":"8–12 rep, beban naik bertahap, sisakan 1–2 rep. Fokus dada & punggung (bahu sudah dilatih Kamis).",
              "lower_n":"Fase bangun kekuatan: 8–12 rep, beban naik bertahap, sisakan 1–2 rep. Kemarin long run: kalau kaki masih berat, turunkan beban sedikit."},
  "ramadan": {"lower":"Ramadhan: beban turun ± 20%, jangan sampai gagal. Gym setelah berbuka/tarawih.",
              "upper":"Ramadhan: beban turun ± 20%, jangan sampai gagal.",
              "sc":"Ramadhan: ringan & terkontrol.",
              "core":"Ramadhan: ringan & terkontrol.",
              "shoulder":"Ramadhan: beban turun ± 20%, jangan sampai gagal.",
              "upper_n":"Ramadhan: beban turun ± 20%, jangan sampai gagal.",
              "lower_n":"Ramadhan: beban turun ± 20%, jangan sampai gagal. Gym setelah berbuka/tarawih."},
  "f2":      {"lower":"Maintenance kekuatan: 5–8 rep berat, sisakan 2–3 rep. Jangan sampai gagal.",
              "upper":"Pertahankan, jangan kejar PR. Sisakan 2 rep.",
              "sc":"Ringan & terkontrol. Besok long run, kaki jangan capek."},
  "peak":    {"lower":"Tahap Peak: volume dipangkas, beban tetap. Kaki harus segar untuk Rabu & long run.",
              "upper":"Volume dipangkas, beban tetap.",
              "sc":"Ringan. Besok long run terpanjang."},
  "pasca":   {"lower":"Pasca-marathon: beban ± 50–60%, jangan sampai gagal. Otot kaki masih pulih.",
              "upper":"Mulai lagi pelan: beban ± 70%, sisakan 3 rep.",
              "sc":"Ringan, fokus core & mobilitas."},
  "light":   {"lower":"Ringan: beban ± 60%, fokus gerak. Ada race/benchmark dekat.",
              "upper":"Ringan: beban ± 60%.",
              "sc":"Ringan: fokus core & mobilitas.",
              "core":"Ringan: fokus gerak.",
              "shoulder":"Ringan: beban ± 60%.",
              "upper_n":"Ringan: beban ± 60%.",
              "lower_n":"Ringan: beban ± 60%, fokus gerak. Ada race/benchmark dekat."},
}
MOBILITY = [("Foam roll kaki (betis, paha, glute)","10 mnt"),("Mobility pinggul & ankle","10 mnt"),("Stretching ringan","5 mnt")]

def gym_sets(base, mode, slot):
    if mode == "f1": return base
    if mode == "ramadan": return max(2, min(base, 4) - 1)
    if mode == "f2": return 3 if slot == "lower" else (base if slot == "sc" else max(3, base - 1))
    if mode == "peak": return 2 if slot == "lower" else max(2, base - 1)
    if mode == "light": return 2
    if mode == "pasca": return 2 if slot == "lower" else max(2, base - 1)
    return base

# override per minggu-blok (label, slot) -> mode
GYM_OVERRIDE = {
  ("pre-2027-01-18","lower"):"light",                     # Minggu 24 Jan, 3 hari sebelum TT 5K (Rabu 27 Jan)
  ("pre-2027-04-19","lower"):"light",                     # Senin sebelum TT 10K (Rabu)
  ("W1","lower"):"light", ("W1","upper"):"f2", ("W1","sc"):"light",      # minggu JAKIM
  ("W2","lower"):"skip",                                         # sehari setelah JAKIM HM
  ("W13","lower"):"light", ("W13","sc"):"light",                 # minggu HM Time Trial
  ("W14","lower"):"light",                                       # pasca HM TT
  ("W19","lower"):"light", ("W19","upper"):"light", ("W19","sc"):"light",
  ("W20","lower"):"skip",  ("W20","upper"):"light", ("W20","sc"):"skip",   # race week
}

def gym_session(label, phase, stage, slot, variant, ramadan, new_split=False):
    mode = GYM_OVERRIDE.get((label, slot))
    if mode is None:
        if phase == 1: mode = "ramadan" if (ramadan or stage == "ramadan") else "f1"
        elif stage in ("peak",) or label in ("W15","W16","W17","W18"): mode = "peak"
        else: mode = "f2"
    g = GYM_MENU[slot]
    nk = slot + "_n" if new_split and slot in ("upper", "lower") else slot   # catatan versi jadwal baru
    if mode == "skip":
        return dict(kind="gym", focus=g["focus"], variant="—", title="Mobility & Pemulihan",
                    items=[dict(name=n, sets=v) for n, v in MOBILITY],
                    note="Tanpa beban. " + ("Pemulihan setelah race." if label == "W2" else "Race week: kaki disimpan untuk JRF."),
                    sets=0, mode=mode)
    items = [dict(name=n, sets=gym_sets(b, mode, slot)) for n, b in g["menus"][variant]]
    return dict(kind="gym", focus=g["focus"], variant=variant, title=f"{g['focus']} · Menu {variant}",
                items=items, note=GYM_NOTES[mode][nk], sets=sum(i["sets"] for i in items), mode=mode)

# ---------------- Perubahan jadwal manual per tanggal (permintaan Ryan) ----------------
# Beda dengan data/adjust.json (otomatis untuk sesi terlewat): ini perubahan yang diminta langsung.
# Nilai: ("gym", slot) = gym dengan menu slot itu ("lower", "upper", "sc", "core", "shoulder") · ("run", sesi).
def free_run(title, km, desc, notes=""):
    """Lari tanpa menu (tanpa WU/CD & tanpa workout Coros), mis. lari sosial."""
    s = sess("long", title, W(0.0, ""), M(km, desc), W(0.0, ""),
             dict(mode="Feel", range="Santai, ikut grup", note="Tanpa menu dan tanpa target pace/HR. Nikmati larinya."), notes)
    s["free"] = True
    return s

MANUAL = {
  D(2026,12,12): ("gym", "sc", "Jadwal diubah: Sabtu tidak bisa lari, jadi hari ini gym. Long run diganti lari sosial Minggu."),
  D(2026,12,13): ("run", free_run("Lari Sosial 12 km", 12.0, "Lari bareng, santai, tanpa menu.",
                     notes="Pengganti long run Sabtu 12 Des (Sabtu diganti gym)."), None),
}

def build_week(start, wk, phase, label, num):
    days = []
    total = 0.0
    new_split = phase == 1 and start >= D(2026,12,21) and wk.get("sun") is None   # minggu tanpa lari Minggu
    split = NEW_SPLIT if new_split else OLD_SPLIT
    for i in range(7):
        d = start + dt.timedelta(days=i)
        hol = HOLIDAYS.get(d)
        ram = RAMADAN[0] <= d <= RAMADAN[1]
        entry = dict(date=d.isoformat(), dow=i, holiday=hol, ramadan=ram)
        man = MANUAL.get(d)
        if man and man[0] == "gym":
            entry["type"] = "gym"
            variant = VARIANTS[(len(weeks) + 1) % len(VARIANTS)]
            entry["session"] = gym_session(label, phase, wk["block"], man[1], variant, ram)
            entry["session"]["note"] = man[2] + " " + entry["session"]["note"]
            entry["manual"] = True
        elif man and man[0] == "run":
            entry["type"] = "run"
            entry["session"] = man[1]
            entry["manual"] = True
            total += man[1]["km"]
        elif phase == 1 and d < PROGRAM_START:
            entry["type"] = "none"
        elif i in split:
            if hol and i != 6:
                entry["type"] = "holiday"
            else:
                entry["type"] = "gym"
                variant = VARIANTS[(len(weeks) + 1) % len(VARIANTS)]   # minggu ini (W pertama) = B, lalu C, D, … J, A
                entry["session"] = gym_session(label, phase, wk["block"], split[i], variant, ram, new_split)
        else:
            key = KEYS[i]
            s = wk.get(key)
            weekend = i in (5,6)
            if hol and not weekend:
                assert s is None, f"Sesi di hari libur {d} {hol}"
                entry["type"] = "holiday"
            elif phase == 1 and i == 6 and s is None:
                entry["type"] = "off"
            elif s is None:
                raise SystemExit(f"Hari lari kosong tanpa alasan: {d}")
            else:
                entry["type"] = "run"
                entry["session"] = s
                total += s["km"]
        days.append(entry)
    return dict(phase=phase, label=label, code=label if phase == 2 else "", num=num, block=REMAP[wk["block"]], stage=STAGE[wk["block"]], start=start.isoformat(),
                end=(start + dt.timedelta(days=6)).isoformat(), total=r1(total), note=wk.get("note",""), days=days)

PROGRAM_START = D(2026,12,1)
weeks = []
# Pra-blok: mulai Senin 30 Nov 2026 (aktif dari Selasa 1 Des)
start = D(2026,11,30)
for n, wk in enumerate(P0, 1):
    weeks.append(build_week(start, wk, 1, f"pre-{start.isoformat()}", n))
    start += dt.timedelta(days=7)
assert start == D(2026,12,28), start
for n, wk in enumerate(P1):
    weeks.append(build_week(start, wk, 1, f"pre-{start.isoformat()}", n))
    start += dt.timedelta(days=7)
assert start == D(2027,6,7), start
for n, wk in enumerate(P2, 1):
    weeks.append(build_week(start, wk, 2, f"W{n}", n))
    start += dt.timedelta(days=7)
assert start == D(2027,10,25), start
assert len(P1) == 23 and len(P2) == 20


# Fase nutrisi (penanda saja, bukan menu)
FUEL = {
  "defisit": dict(name="Defisit", color="#f59e0b", desc="Defisit kalori sedang, target turun ± 0,5 kg/minggu. Protein tinggi; karbo secukupnya, utamakan di hari lari."),
  "puasa":   dict(name="Puasa", color="#8b5cf6", desc="Ramadhan: puasanya sudah cukup, jangan tambah defisit. Protein cukup saat sahur & berbuka."),
  "jaga":    dict(name="Jaga", color="#94a3b8", desc="Makan sesuai kebutuhan, tanpa defisit (Lebaran / minggu race tune-up)."),
  "ringan":  dict(name="Defisit ringan", color="#eab308", desc="Defisit kecil saja atau makan sesuai kebutuhan. Volume mulai naik, latihan jadi prioritas."),
  "fuel":    dict(name="Isi bahan bakar", color="#22c55e", desc="Stop defisit. Karbo cukup, terutama sebelum & sesudah long run dan sesi quality."),
  "carb":    dict(name="Carb-load", color="#16a34a", desc="Tanpa defisit. 2–3 hari sebelum race perbanyak karbo; kurangi serat dan jangan coba makanan baru."),
}
def fuel_of(w):
    if w["label"] in ("pre-2027-05-31", "W1"): return "jaga"           # minggu menjelang & minggu JAKIM
    if w["stage"] == "Ramadhan Deload": return "puasa"
    if w["stage"] == "Lebaran": return "jaga"
    if w["label"] == "W20": return "carb"
    return {"b0": "defisit", "b1": "defisit", "b2": "defisit", "b3": "ringan"}.get(w["block"], "fuel")
for w in weeks: w["fuel"] = fuel_of(w)


# Race dalam program. priority A = race utama (dipakai "Road to …"), B = tune-up.
RACES = [
  dict(short="JAKIM", name="Jakarta International Marathon", date="2027-06-13", dist="Half Marathon", abbr="HM", priority="B", ic="🏃", goal=""),
  dict(short="JRF", name="Jakarta Running Festival", date="2027-10-24", dist="Full Marathon", abbr="FM", priority="A", ic="🏁",
       goal="≤ 4:30", why="COT 5 jam, cadangan 30 menit untuk sholat, WS & darurat"),
]

ZONES = [
  dict(name="Recovery", mode="HR", f1="≤ 135 bpm", f2="≤ 135 bpm", use="Recovery run Minggu (training block) & WU. CD: HR ≤ 145, 3 menit pertama abaikan HR", color="#94a3b8"),
  dict(name="Easy (Z2)", mode="HR", f1="140–153 bpm", f2="140–153 bpm", use="Easy run Selasa. Pace saat ini ± 6:50–7:30 /km (data Des 2026: HR 147–153 ≈ 7:00/km), akan makin cepat seiring BB turun", color="#22c55e"),
  dict(name="Steady / Long Run", mode="HR", f1="143–155 bpm", f2="145–155 bpm", use="Long run Sabtu. Konstan, enjoy the view. Pra-blok: seperempat akhir boleh sampai HR 160", color="#0ea5e9"),
  dict(name="Marathon Pace (MP)", mode="Pace", f1="—", f2="6:55 → 6:24 /km (naik bertahap)", use="Sesi MP Rabu. HR guard 155–163. Saat ini HR 155–158 ≈ 7:00–7:10/km. Dikalibrasi ulang setelah JAKIM & HM TT", color="#6366f1"),
  dict(name="HM Pace", mode="Pace", f1="6:00–6:10 /km", f2="5:50–6:00 /km", use="Persiapan JAKIM & HM time trial", color="#a855f7"),
  dict(name="Threshold (T)", mode="Pace", f1="5:50–6:05 /km", f2="5:35–5:50 /km", use="Cruise interval, tempo. HR guard ≤ 178. Disetel ulang dari TT 5K", color="#f97316"),
  dict(name="Interval (I)", mode="Pace", f1="5:05–5:20 /km", f2="4:55–5:10 /km", use="Rep 800 m–1 km. HR boleh 175–185", color="#ef4444"),
  dict(name="Repetisi (R)", mode="Pace", f1="4:50–5:05 /km", f2="4:40–4:55 /km", use="Rep 200–400 m, fokus form. Rep 400 m Sep 2026: ± 5:00–5:08/km", color="#be123c"),
  dict(name="Strides", mode="Feel", f1="± 85–90% effort", f2="± 85–90% effort", use="100 m akselerasi rileks, bukan sprint", color="#eab308"),
]

data = dict(start=PROGRAM_START.isoformat(), races=RACES, weeks=weeks, blocks=BLOCKS, zones=ZONES, fuel=FUEL,
            holidays=[dict(date=k.isoformat(), name=v) for k, v in sorted(HOLIDAYS.items())],
            ramadan=[RAMADAN[0].isoformat(), RAMADAN[1].isoformat()])

for w in weeks:
    for d in w["days"]:
        s = d.get("session")
        if s and s["kind"] == "quality" and s["target"]["mode"] == "HR":
            s["kind"] = "easy"

# penyesuaian otomatis sesi terlewat (data/adjust.json, lihat src/adjust.py & ADJUST.md)
import os as _os
if not _os.environ.get("NO_ADJ"):
    import adjust as _adjust
    _adjust.apply(weeks)

# step workout Coros per sesi lari (untuk rencana vs realisasi per step)
from coros_steps import steps_for
for w in weeks:
    for d in w["days"]:
        if d["type"] == "run": d["session"]["cs"] = steps_for(d["session"])

if __name__ == "__main__":
    import os; json.dump(data, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "plan.json"),"w"), ensure_ascii=False)
    tot1 = sum(w["total"] for w in weeks if w["phase"]==1)
    tot2 = sum(w["total"] for w in weeks if w["phase"]==2)
    for w in weeks:
        runs = [d["session"]["km"] for d in w["days"] if d["type"]=="run"]
        print(w["label"], w["start"], w["block"], w["total"], runs)
    print("F1", r1(tot1), "F2", r1(tot2))
