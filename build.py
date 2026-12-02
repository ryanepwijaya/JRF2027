"""Build index.html + sw.js dari src/.

- src/plan.py          : data program (sesi, WU/Main/CD, zona, libur, blok, gym)
- src/template.html    : tampilan
- src/design.html      : katalog design system → /design.html (lihat DESIGN.md)
- src/sw.template.js   : service worker (PWA, offline)
- src/icon.py          : generator ikon (jalankan terpisah kalau ikon diubah)
- data/actuals.json    : realisasi latihan (Coros/Strava), diperbarui mingguan
- data/body.json       : berat & komposisi tubuh
- data/races_meta.json : daftar race (manual) · data/races_stats.json + races/*.json dari src/race_process.py
- data/seasons.json    : daftar training block (satu per tahun)

Cara pakai:  python3 build.py
"""
import hashlib, json, os, subprocess, sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "src")

subprocess.run([sys.executable, os.path.join(SRC, "plan.py")], check=True, stdout=subprocess.DEVNULL)
data = open(os.path.join(SRC, "plan.json"), encoding="utf-8").read()
plan = json.loads(data)  # validasi
for key, fn in [("actuals", "actuals.json"), ("body", "body.json")]:
    fp = os.path.join(ROOT, "data", fn)
    plan[key] = json.load(open(fp, encoding="utf-8")) if os.path.exists(fp) else None
# riwayat race (meta manual + angka hasil src/race_process.py) & daftar training block
rm = json.load(open(os.path.join(ROOT, "data", "races_meta.json"), encoding="utf-8"))["races"]
rs = json.load(open(os.path.join(ROOT, "data", "races_stats.json"), encoding="utf-8"))
plan["rhist"] = []
for r in rm:
    if r["slug"] not in rs: continue
    det = json.load(open(os.path.join(ROOT, "races", r["slug"] + ".json")))
    st = dict(rs[r["slug"]])
    if r.get("watch_sec"): st["elapsed"] = r["watch_sec"]  # waktu resmi jam (Coros) kalau beda 1–2 dtk dari Strava
    plan["rhist"].append(dict(r, st=st, spark=[x["pace"] for x in det["splits"] if x["km"] >= 0.99]))
plan["seasons"] = json.load(open(os.path.join(ROOT, "data", "seasons.json"), encoding="utf-8"))["seasons"]
trp = os.path.join(SRC, "i18n_data_en.json")
plan["tr"] = json.load(open(trp, encoding="utf-8")) if os.path.exists(trp) else {}
data = json.dumps(plan, ensure_ascii=False)
tpl = open(os.path.join(SRC, "template.html"), encoding="utf-8").read()
assert "__DATA__" in tpl
uip = os.path.join(SRC, "i18n_ui_en.json")
ui = open(uip, encoding="utf-8").read() if os.path.exists(uip) else "{}"
json.loads(ui)
out = tpl.replace("__DATA__", data.replace("</", "<\\/")).replace("__UI_EN__", ui.replace("</", "<\\/"))
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(out)

# katalog design system (/design.html): CSS + markup menu bawah + motif peta diambil langsung dari template
import re
css = tpl[tpl.index("<style>") + 7: tpl.index("</style>")]
nav = re.search(r'<nav class="bnav".*?</nav>', tpl, re.S).group(0).replace('class="nav-main on"', 'class="nav-main"').replace('data-nav="home"', 'data-nav="home" class="on"', 1)
bcmap = re.search(r"const BC_MAP = `(.*?)`;", tpl, re.S).group(1)
dz = open(os.path.join(SRC, "design.html"), encoding="utf-8").read()
assert "/*__CSS__*/" in dz
dz = dz.replace("/*__CSS__*/", css).replace("__NAV__", nav).replace("__BCMAP__", bcmap)
open(os.path.join(ROOT, "design.html"), "w", encoding="utf-8").write(dz)

h = hashlib.sha1()
for f in [out.encode(), open(os.path.join(ROOT, "manifest.webmanifest"), "rb").read()]:
    h.update(f)
for name in sorted(os.listdir(os.path.join(ROOT, "icons"))):
    h.update(open(os.path.join(ROOT, "icons", name), "rb").read())
ver = h.hexdigest()[:10]
sw = open(os.path.join(SRC, "sw.template.js"), encoding="utf-8").read().replace("__VERSION__", ver)
open(os.path.join(ROOT, "sw.js"), "w", encoding="utf-8").write(sw)
print(f"design.html dibuat · index.html dibuat ({len(out)/1024:.0f} KB) · sw.js versi {ver}")
