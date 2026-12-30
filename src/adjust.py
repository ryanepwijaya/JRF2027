"""Penyesuaian otomatis kalau ada sesi terlewat (aturan "sesi terlewat bukan utang").

Lapisan di atas program asli: perubahan disimpan di data/adjust.json, program di plan.py tidak diubah.
plan.py memanggil apply() supaya src/plan.json (web, app Me) sudah memuat penyesuaian.

Aturan (urutan nilai: long run > lower body > quality > upper > shoulder & core > easy):
  lr     long run terlewat      → besoknya (Minggu) jadi long run. Jadwal baru (Minggu leg day): leg day ikut geser ke Senin
         menggantikan core (r="lower_mon"). Jadwal lama: leg day Senin diberi catatan "beban turunkan sedikit"
  lower  lower body Senin terlewat (jadwal lama) → easy run Selasa diganti lower body; quality sesudahnya diberi catatan
  upper  upper body Kamis terlewat (jadwal lama) → shoulder & core Jumat diganti upper body + core 10 menit
  Jadwal baru (21 Des – 14 Mar: Sen core · Kam shoulder · Jum upper · Min lower): gym terlewat tidak dikejar.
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
    ("Shoulder", ("lateral raise", "front raise", "shoulder", "overhead press", "military press", "arnold", "face pull", "rear delt",
                  "reverse fly", "shrug", "upright row")),
    ("Core", ("plank", "crunch", "sit up", "leg raise", "knee raise", "russian twist", "superman", "dead bug", "hollow", "bird dog",
              "side bend", "woodchop", "ab wheel", "mountain climber", "v up", "flutter", "pallof", "back extension", "hyperextension",
              "toes to bar")),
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
    if n / tot >= 0.5: return f
    sc = cnt.get("Shoulder", 0) + cnt.get("Core", 0)
    return "Shoulder & Core" if sc / tot >= 0.5 else None


# bagian yang dianggap sama dengan rencana (bukan "berubah total")
COMPAT = {"Shoulder & Core": {"Shoulder", "Core", "Shoulder & Core"}, "Shoulder": {"Shoulder", "Shoulder & Core"},
          "Core": {"Core", "Shoulder & Core"}}


def focus_ok(plan_focus, act_focus):
    return act_focus is None or act_focus == plan_focus or act_focus in COMPAT.get(plan_focus, ())


def _norm(t): return "".join((t or "").lower().replace("—", "-").split())  # tanpa spasi: nama Coros kadang terpotong/berspasi aneh


GENERIC = re.compile(r"^((\S+\s+){0,2}|.*\bregion\b.*\s)(run|running|lari|jog|workout)$", re.I)  # "Morning Run", "Jakarta Run", "Jakarta Special Capital Region Run"…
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
                if not focus_ok(s.get("focus"), gym_focus(gyms[0])): new = gym_session_from(gyms[0], s.get("mode"))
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
            w["total"] = round(sum(d["session"]["km"] for d in w["days"] if d["type"] == "run" and not (d.get("moved") and not d.get("adj"))), 1)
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
        orig = src.get("base") or dict(type=src["type"], session=src.get("session"))  # sumber yang sudah diganti → pakai sesi aslinya
        d["base"] = dict(type=d["type"], session=d.get("session"))
        d["type"] = orig["type"]; d["session"] = copy.deepcopy(orig["session"])
        if it["r"] == "upper": d["session"]["items"] = d["session"]["items"] + [dict(CORE_ITEM)]
        d["adj"] = dict(r=it["r"], frm=it["from"])
        src["moved"] = dict(r=it["r"], to=it["date"], title=(orig["session"] or {}).get("title", ""))
        touched.add(id(w)); touched.add(id(idx[it["from"]][0]))
    for w in weeks:  # km rencana: sesi yang dipindah dihitung sekali (di hari pengganti)
        if id(w) in touched:
            w["total"] = round(sum(d["session"]["km"] for d in w["days"] if d["type"] == "run" and not (d.get("moved") and not d.get("adj"))), 1)
    if acts is None and os.path.exists(ACT): acts = json.load(open(ACT, encoding="utf-8"))["activities"]
    return substitute(weeks, acts or [])


# ---------------- penentuan aturan ----------------
def _rule(d):
    s = d.get("session") or {}
    if d["type"] == "run" and s.get("kind") == "long": return "lr"
    if d["type"] == "run" and "Time Trial" in s.get("title", ""): return "tt"
    # pengganti gym hanya di jadwal lama (Senin lower → Selasa, Kamis upper → Jumat); di jadwal baru (Minggu lower) tidak dikejar
    if d["type"] == "gym" and s.get("focus", "").startswith("Lower") and d.get("dow") == 0: return "lower"
    if d["type"] == "gym" and s.get("focus", "").startswith("Upper") and d.get("dow") == 3: return "upper"
    return None


def _is_lower(d): return d["type"] == "gym" and (d.get("session") or {}).get("focus", "").startswith("Lower")


def _free(d): return d["type"] in ("off", "none", "holiday")


def _target(rule, D, idx):
    """(tanggal pengganti atau None, item tambahan). Item tambahan: catatan ("mode": "note") atau sesi yang ikut tergeser."""
    nxt = lambda n: idx.get((dt.date.fromisoformat(D) + dt.timedelta(days=n)).isoformat())
    if rule == "lr":
        t = nxt(1)
        if t and (_free(t[1]) or (t[1]["type"] == "run" and t[1]["session"]["kind"] in ("easy", "recovery"))):
            n2 = nxt(2)
            ex = [dict(date=n2[1]["date"], r="legs_light", mode="note")] if n2 and n2[1]["type"] == "gym" and _rule(n2[1]) == "lower" else []
            return t[1]["date"], ex
        if t and _is_lower(t[1]):  # jadwal baru: Minggu leg day → Minggu jadi long run, leg day geser ke Senin (ganti core)
            n2 = nxt(2)
            ex = [dict(date=n2[1]["date"], r="lower_mon", src=t[1]["date"])] if n2 and (_free(n2[1]) or (n2[1]["type"] == "gym" and not _is_lower(n2[1]))) else []
            return t[1]["date"], ex
    if rule == "lower":
        t = nxt(1)
        if t and (_free(t[1]) or (t[1]["type"] == "run" and t[1]["session"]["kind"] in ("easy", "recovery"))):
            n2 = nxt(2)
            ex = [dict(date=n2[1]["date"], r="legs_wed", mode="note")] if n2 and n2[1]["type"] == "run" and n2[1]["session"]["kind"] == "quality" else []
            return t[1]["date"], ex
    if rule == "upper":
        t = nxt(1)
        if t and (_free(t[1]) or (t[1]["type"] == "gym" and _rule(t[1]) is None)):
            return t[1]["date"], []
    if rule == "tt":
        t = nxt(7)
        if t and t[1]["type"] == "run" and t[1]["session"]["kind"] == "quality" and _rule(t[1]) != "tt":
            return t[1]["date"], []
    return None, []


def _done(acts, date, typ, focus=None):
    """Sesi dianggap dijalankan kalau ada aktivitas jenis sama; gym lower/upper juga harus bagian yang sama (kalau bisa dikenali)."""
    for a in acts:
        if a["date"] != date or a["type"] != typ: continue
        if typ == "gym" and focus in ("Lower Body", "Upper Body") and not focus_ok(focus, gym_focus(a)): continue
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
        grp += [it for it in items if it not in grp and it["from"] in {g["date"] for g in grp if g.get("mode") != "note"}]  # ikut tergeser
        main = [it for it in grp if it.get("mode") != "note"]
        if any(it["date"] < T or _done(acts, it["date"], src["type"], _foc(src)) for it in main): continue
        for it in grp:
            items.remove(it); reverted.append(it)
            if it.get("mode") != "note":
                base = idx[it["date"]][1]
                if base["type"] == "run" or idx[it["from"]][1]["type"] == "run": coros_day(it["date"], base)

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
            tgt, extra = _target(r, D, idx)
            if not tgt or tgt < T or tgt in taken: continue
            it = dict(date=tgt, r=r, **{"from": D}); items.append(it); added.append(it); taken.add(tgt)
            for e in extra:
                if e["date"] in taken and e.get("mode") != "note": continue
                n = dict(date=e["date"], r=e["r"], **{"from": e.pop("src", D)}, **({"mode": "note"} if e.get("mode") == "note" else {}))
                items.append(n); added.append(n)
                if n.get("mode") != "note": taken.add(n["date"])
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
