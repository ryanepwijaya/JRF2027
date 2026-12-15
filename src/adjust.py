"""Penyesuaian otomatis kalau ada sesi terlewat (aturan "sesi terlewat bukan utang").

Lapisan di atas program asli: perubahan disimpan di data/adjust.json, program di plan.py tidak diubah.
plan.py memanggil apply() supaya src/plan.json (web, app Me) sudah memuat penyesuaian.

Aturan (urutan nilai: long run > lower body > quality > upper > shoulder & core > easy):
  lr     long run terlewat      → besoknya (Minggu) jadi long run; leg day sesudahnya diberi catatan "beban turunkan sedikit"
  lower  lower body terlewat    → besoknya (easy run Selasa) diganti lower body; quality sesudahnya diberi catatan
  upper  upper body terlewat    → besoknya (shoulder & core) diganti upper body + core 10 menit
  tt     time trial terlewat    → menggantikan sesi kualitas minggu berikutnya (hari yang sama)
  lainnya (easy, quality biasa, shoulder & core, sesi pengganti) → tidak diganti.
Sesi pengganti yang terlewat tidak dikejar lagi (tidak berantai).

Menu diganti (substitute): kalau realisasi beda total dari rencana — jenis lain (lari ↔ gym), workout Coros lain (wname),
quality yang dijalankan sebagai lari bebas, atau gym bagian lain (dikenali dari gerakan) — menu hari itu diganti realisasi,
rencana awal disimpan di d["sub"]. Realisasi kurang (menu sama, jarak/set kurang) tidak diganti.

CLI (dipakai scheduled task, lihat ADJUST.md):
  python3 src/adjust.py [--today YYYY-MM-DD] [--revert-only] [--dry-run]
Mencetak JSON {"added": [...], "reverted": [...], "coros": [...]} — "coros" = hari lari yang harus diubah di plan Coros.
"""
import copy, datetime as dt, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ADJ = os.path.join(ROOT, "data", "adjust.json")
ACT = os.path.join(ROOT, "data", "actuals.json")
CORE_ITEM = dict(name="Core 10 menit (plank, dead bug, dll.)", sets="10 menit")


def load():
    if not os.path.exists(ADJ): return dict(note="", items=[])
    return json.load(open(ADJ, encoding="utf-8"))


def _days(weeks):
    return {d["date"]: (w, d) for w in weeks for d in w["days"]}


# ---------------- menu diganti: realisasi beda total dari rencana ----------------
# Urutan cek penting: "Lying Leg Raise" = core, bukan kaki; "Leg Curl" = kaki, bukan lengan.
GYM_KEYS = [
    ("Shoulder & Core", ("lateral raise", "front raise", "shoulder", "overhead press", "military press", "arnold", "face pull", "rear delt",
                         "reverse fly", "shrug", "plank", "crunch", "sit up", "leg raise", "knee raise", "russian twist", "superman", "dead bug",
                         "hollow", "bird dog", "side bend", "woodchop", "ab wheel", "mountain climber", "v up", "flutter")),
    ("Lower Body", ("squat", "leg ", "lunge", "deadlift", "hip thrust", "glute", "calf", "tibialis", "step up", "hamstring", "adductor",
                    "abductor", "hip abduction", "hip adduction", "good morning", "box jump")),
    ("Upper Body", ("bench", "chest", "pull up", "chin up", "pulldown", "pull down", "lat ", "row", "dip", "curl", "tricep", "push up",
                    "pushup", "fly", "pec", "skull")),
]
SKIP_EX = ("warm up", "stretching", "cool down", "foam roll")


def ex_focus(name):
    n = " " + name.lower() + " "
    if any(k in n for k in SKIP_EX): return None
    for f, keys in GYM_KEYS:
        if any(k in n for k in keys): return f
    return None


def gym_focus(act):
    """Fokus gym dari gerakan yang dicatat (≥ 50% set) atau None kalau campur/tidak dikenal."""
    cnt = {}
    for e in act.get("ex") or []:
        f = ex_focus(e["n"])
        if f: cnt[f] = cnt.get(f, 0) + len(e["sets"])
    tot = sum(cnt.values())
    if not tot: return None
    f, n = max(cnt.items(), key=lambda x: x[1])
    return f if n / tot >= 0.5 else None


def _norm(t): return "".join((t or "").lower().replace("—", "-").split())  # tanpa spasi: nama Coros kadang terpotong/berspasi aneh


GENERIC = re.compile(r"^(\S+\s+){0,2}(run|running|lari|jog|workout)$", re.I)  # "Morning Run", "Jakarta Run", "Lari Pagi"…
QUALITY_WORDS = ("tes ", "test", "ambang", "threshold", "tempo", "interval", "fartlek", "time trial", "progression", "repeat", "cruise")


def wname_of(a):
    wn = (a.get("wname") or "").strip()
    return None if not wn or GENERIC.match(wn) or wn.lower().startswith("lari ") and len(wn.split()) <= 2 else wn


def _fmtkm(x): return f"{x:.1f}".rstrip("0").rstrip(".").replace(".", ",")


def free_session(km, title=None):
    km = round(km, 1); t = (title or "").lower() + " "
    kind = "quality" if any(w in t for w in QUALITY_WORDS) else "long" if km >= 10 else "easy"
    return dict(kind=kind, title=title or "Lari Bebas",
                wu=dict(km=0.0, desc=""), main=dict(km=km, desc="Lari tanpa menu dari program.", steps=[]), cd=dict(km=0.0, desc=""),
                target=dict(mode="Feel", range="Tanpa target", note=""), notes="", km=km, tag=None, free=True)


def gym_session_from(act, mode):
    f = gym_focus(act) or "Gym"
    items = [dict(name=e["n"], sets=len(e["sets"])) for e in act.get("ex") or [] if not any(k in e["n"].lower() for k in SKIP_EX)]
    return dict(kind="gym", focus=f, variant="—", title=f, items=items, note="", sets=sum(i["sets"] for i in items), mode=mode or "build")


def _same_run(s, a, titles):
    """(sama?, sesi pengganti). Nama workout Coros (wname) dipakai kalau ada; tanpa itu hanya quality tanpa step yang dianggap beda."""
    if s.get("free"): return True, None
    wn = wname_of(a)
    if wn:
        if _norm(wn) == _norm(s["title"]): return True, None
        other = titles.get(_norm(wn))
        return False, (copy.deepcopy(other) if other else free_session(a["km"], wn))
    if s.get("kind") == "quality" and not a.get("steps"): return False, free_session(a["km"])
    return True, None


def substitute(weeks, acts):
    """Ganti menu hari yang realisasinya beda total (jenis lain / workout lain / gym bagian lain). Rencana awal disimpan di d['sub']."""
    idx = _days(weeks); by = {}
    for a in acts: by.setdefault(a["date"], []).append(a)
    titles = {}
    for w in weeks:
        for d in w["days"]:
            if d["type"] == "run" and d.get("session"): titles.setdefault(_norm(d["session"]["title"]), d["session"])
    touched = set()
    for date, A in by.items():
        if date not in idx: continue
        w, d = idx[date]; s = d.get("session") or {}
        if d["type"] not in ("run", "gym"): continue  # sesi tambahan di hari libur/off: bukan penggantian
        runs = [a for a in A if a["type"] == "run"]; gyms = [a for a in A if a["type"] == "gym"]
        new = None
        if d["type"] == "run":
            if runs:
                same, new = _same_run(s, runs[0], titles)
            elif gyms:
                new = gym_session_from(gyms[0], None)
        else:
            if gyms:
                f = gym_focus(gyms[0])
                if f and f != s.get("focus"): new = gym_session_from(gyms[0], s.get("mode"))
            elif runs:
                a = runs[0]; wn = wname_of(a); other = titles.get(_norm(wn)) if wn else None
                new = copy.deepcopy(other) if other else free_session(a["km"], wn)
        if not new: continue
        d["sub"] = dict(type=d["type"], title=s.get("title", ""), km=s.get("km") if d["type"] == "run" else None)
        d["type"] = "gym" if new.get("kind") == "gym" else "run"
        d["session"] = new
        touched.add(id(w))
    for w in weeks:
        if id(w) in touched:
            w["total"] = round(sum(d["session"]["km"] for d in w["days"] if d["type"] == "run" and not d.get("moved")), 1)
    return weeks


def apply(weeks, adj=None, acts=None):
    """Terapkan data/adjust.json + penggantian menu dari realisasi ke struktur weeks (dipanggil plan.py, sebelum cs dihitung)."""
    adj = adj if adj is not None else load()
    idx = _days(weeks)
    touched = set()
    for it in adj.get("items", []):
        if it["date"] not in idx or it["from"] not in idx: continue
        w, d = idx[it["date"]]; _, src = idx[it["from"]]
        if it.get("mode") == "note":
            d.setdefault("adjn", []).append(dict(r=it["r"], frm=it["from"]))
            continue
        d["base"] = dict(type=d["type"], session=d.get("session"))
        d["type"] = src["type"]; d["session"] = copy.deepcopy(src["session"])
        if it["r"] == "upper": d["session"]["items"] = d["session"]["items"] + [dict(CORE_ITEM)]
        d["adj"] = dict(r=it["r"], frm=it["from"])
        src["moved"] = dict(r=it["r"], to=it["date"])
        touched.add(id(w)); touched.add(id(idx[it["from"]][0]))
    for w in weeks:  # km rencana: sesi yang dipindah dihitung sekali (di hari pengganti)
        if id(w) in touched:
            w["total"] = round(sum(d["session"]["km"] for d in w["days"] if d["type"] == "run" and not d.get("moved")), 1)
    if acts is None and os.path.exists(ACT): acts = json.load(open(ACT, encoding="utf-8"))["activities"]
    return substitute(weeks, acts or [])


# ---------------- penentuan aturan ----------------
def _rule(d):
    s = d.get("session") or {}
    if d["type"] == "run" and s.get("kind") == "long": return "lr"
    if d["type"] == "run" and "Time Trial" in s.get("title", ""): return "tt"
    if d["type"] == "gym" and s.get("focus", "").startswith("Lower"): return "lower"
    if d["type"] == "gym" and s.get("focus", "").startswith("Upper"): return "upper"
    return None


def _free(d): return d["type"] in ("off", "none", "holiday")


def _target(rule, D, idx):
    """Tanggal pengganti (atau None) + catatan untuk hari sesudahnya."""
    nxt = lambda n: idx.get((dt.date.fromisoformat(D) + dt.timedelta(days=n)).isoformat())
    if rule == "lr":
        t = nxt(1)
        if t and (_free(t[1]) or (t[1]["type"] == "run" and t[1]["session"]["kind"] in ("easy", "recovery"))):
            n2 = nxt(2); note = n2[1]["date"] if n2 and n2[1]["type"] == "gym" and _rule(n2[1]) == "lower" else None
            return t[1]["date"], note
    if rule == "lower":
        t = nxt(1)
        if t and (_free(t[1]) or (t[1]["type"] == "run" and t[1]["session"]["kind"] in ("easy", "recovery"))):
            n2 = nxt(2); note = n2[1]["date"] if n2 and n2[1]["type"] == "run" and n2[1]["session"]["kind"] == "quality" else None
            return t[1]["date"], note
    if rule == "upper":
        t = nxt(1)
        if t and (_free(t[1]) or (t[1]["type"] == "gym" and _rule(t[1]) is None)):
            return t[1]["date"], None
    if rule == "tt":
        t = nxt(7)
        if t and t[1]["type"] == "run" and t[1]["session"]["kind"] == "quality" and _rule(t[1]) != "tt":
            return t[1]["date"], None
    return None, None


NOTE_RULE = dict(lr="legs_light", lower="legs_wed")


def _done(acts, date, typ, focus=None):
    """Sesi dianggap dijalankan kalau ada aktivitas jenis sama; gym lower/upper juga harus bagian yang sama (kalau bisa dikenali)."""
    for a in acts:
        if a["date"] != date or a["type"] != typ: continue
        if typ == "gym" and focus in ("Lower Body", "Upper Body"):
            f = gym_focus(a)
            if f and f != focus: continue
        return True
    return False


def _foc(d): return (d.get("session") or {}).get("focus")


def plan_base():
    os.environ["NO_ADJ"] = "1"
    sys.path.insert(0, HERE)
    try:
        import plan  # noqa: membangun program asli (tanpa penyesuaian)
    finally:
        os.environ.pop("NO_ADJ", None)
    return plan.weeks


def run(today, revert_only=False):
    from coros_steps import course_for, steps_for
    weeks = plan_base(); idx = _days(weeks)
    acts = json.load(open(ACT, encoding="utf-8"))["activities"]
    adj = load(); items = adj.setdefault("items", [])
    T = today.isoformat()
    added, reverted, coros = [], [], []

    def coros_day(date, d):
        if d["type"] == "run": coros.append(dict(date=date, course=course_for(d["session"])))
        else: coros.append(dict(date=date, rest=True, courseName="Tanpa lari", courseDescription="Tidak ada lari hari ini (jadwal disesuaikan karena ada sesi terlewat). Lihat web Training Block."))

    # 1) batalkan penyesuaian kalau sesi aslinya ternyata tercatat (sinkron telat)
    for D in sorted({it["from"] for it in items}):
        if D not in idx: continue
        src = idx[D][1]
        if not _done(acts, D, src["type"], _foc(src)): continue
        grp = [it for it in items if it["from"] == D]
        main = [it for it in grp if it.get("mode") != "note"]
        if any(it["date"] < T or _done(acts, it["date"], src["type"], _foc(src)) for it in main): continue
        for it in grp:
            items.remove(it); reverted.append(it)
            if it.get("mode") != "note":
                base = idx[it["date"]][1]
                if base["type"] == "run" or src["type"] == "run": coros_day(it["date"], base)

    # 2) cari sesi terlewat 2 hari terakhir
    if not revert_only:
        made = {it["from"] for it in items}; taken = {it["date"] for it in items if it.get("mode") != "note"}
        replaced = {it["date"] for it in items if it.get("mode") != "note"}
        for back in (2, 1):
            D = (today - dt.timedelta(days=back)).isoformat()
            if D not in idx or D in made or D in replaced: continue  # sesi pengganti tidak dikejar lagi
            w, d = idx[D]
            if d["type"] not in ("run", "gym") or _done(acts, D, d["type"], _foc(d)): continue
            r = _rule(d)
            if not r: continue
            tgt, note = _target(r, D, idx)
            if not tgt or tgt < T or tgt in taken: continue
            it = dict(date=tgt, r=r, **{"from": D}); items.append(it); added.append(it); taken.add(tgt)
            if note: n = dict(date=note, r=NOTE_RULE[r], mode="note", **{"from": D}); items.append(n); added.append(n)
            base = idx[tgt][1]
            if d["type"] == "run": coros.append(dict(date=tgt, course=course_for(d["session"])))
            elif base["type"] == "run": coros_day(tgt, dict(type="gym"))

    items.sort(key=lambda x: (x["date"], x.get("mode", "")))
    adj["note"] = "Penyesuaian otomatis sesi terlewat (src/adjust.py, dijalankan tiap pagi). date = hari yang diubah, from = sesi asli yang terlewat."
    return adj, dict(added=added, reverted=reverted, coros=coros)


if __name__ == "__main__":
    a = sys.argv[1:]
    from zoneinfo import ZoneInfo
    today = dt.date.fromisoformat(a[a.index("--today") + 1]) if "--today" in a else dt.datetime.now(ZoneInfo("Asia/Jakarta")).date()
    adj, out = run(today, "--revert-only" in a)
    if "--dry-run" not in a and (out["added"] or out["reverted"]):
        json.dump(adj, open(ADJ, "w", encoding="utf-8"), ensure_ascii=False, indent=1); open(ADJ, "a").write("\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
