"""Struktur step workout Coros per sesi lari (sama dengan yang dikirim ke jam).

Dipakai untuk:
- membuat/mengubah plan Coros (sections), dan
- membandingkan rencana vs realisasi per step di web (lap "workout" Coros = satu lap per step).

steps_for(session) -> list step datar, interval sudah dijabarkan:
  [kind, meter, mode, lo, hi]   kind: wu | run | work | rec | cd ; mode: hr | pace (pace = detik/km)
sections_for(session) -> sections format Coros (createTrainingPlan / updateTrainingPlan).
"""
import re

EZ = ("hr", 140, 153); WUH = ("hr", 110, 140); CDH = ("hr", 100, 145); CDR = ("hr", 100, 135); JOG = ("hr", 110, 153); STR = ("pace", 270, 310)


def _hr(a, b): return ("hr", a, b)
def _pace(a, b): return ("pace", a, b)
def _s(kind, m, t): return dict(kind=kind, m=int(round(m)), t=t)
def _g(n, *sets): return dict(rep=n, sets=list(sets))


def _base(s):
    tg = s["target"]
    if tg["mode"] != "HR": return None
    nums = [int(x) for x in re.findall(r"\d{3}", tg["range"])]
    if "≤" in tg["range"] and nums: return _hr(115, nums[0])
    if len(nums) >= 2: return _hr(nums[0], nums[1])
    return None


def _strides(n, rec_m=None):
    return _g(n, _s("work", 100, STR), _s("rec", rec_m or 0, JOG) | ({} if rec_m else dict(sec=30)))


def _main(s):
    t = s["title"]; mk = s["main"]["km"]; st = s["main"]["steps"] or []
    if s.get("free"):  # lari bebas (mis. lari sosial): satu step, tanpa target
        return [_s("run", mk * 1000, ("feel", None, None))]
    base = _base(s)
    if t.startswith("Progression Run 5 km"):
        return [_s("run", 2000, _hr(140, 148)), _s("run", 2000, _pace(380, 395)), _s("run", 1000, _pace(355, 365))]
    if t == "Fartlek Terkontrol 6 × 400 m":
        return [_g(6, _s("work", 400, _pace(345, 360)), _s("rec", 400, JOG))]
    if t == "Fartlek Ringan 6 × 300 m":
        return [_g(6, _s("work", 300, _pace(350, 365)), _s("rec", 300, JOG))]
    if t == "Tempo Terkontrol 2 × 2 km":
        return [_g(2, _s("work", 2000, _pace(365, 380)), _s("rec", 400, JOG))]
    if t == "Fartlek Terkontrol 4 × 600/400":
        return [_g(4, _s("work", 600, _pace(360, 375)), _s("rec", 400, JOG))]
    if t == "Cruise Interval Terkontrol 3 × 1 km":
        return [_g(3, _s("work", 1000, _pace(360, 370)), _s("rec", 400, JOG))]
    m = re.match(r"Cruise Interval (\d) × 1 km", t)
    if m:
        return [_g(int(m.group(1)), _s("work", 1000, _pace(350, 365)), _s("rec", 400, JOG))]
    if t.startswith("Time Trial 5K"):
        return [_s("work", 5000, _pace(300, 330))]
    if t.startswith("Hill Repeats"):
        n = int(re.search(r"(\d+) × 200", t).group(1)); top = 172 if "Flyover" in t else 180
        return [_g(n, _s("work", 200, _hr(150 if top == 172 else 160, top)), _s("rec", 200, JOG))]
    if t == "Pickup Ringan 6 × 200 m":
        return [_g(6, _s("work", 200, _pace(340, 350)), _s("rec", 200, JOG)), _s("run", 1100, EZ)]
    if t == "Easy Progresif Ringan" and mk == 5.0 and len(st) == 3:
        return [_s("run", 2000, _hr(135, 140)), _s("run", 2000, _hr(141, 145)), _s("run", 1000, _hr(145, 148))]
    if t == "Easy Progresif Ringan" and len(st) == 2:
        return [_s("run", 3000, _hr(140, 147)), _s("run", 2000, _hr(147, 153))]
    if t == "Easy Progresif Ringan (Malam)":
        return [_s("run", 2000, _hr(140, 147)), _s("run", 1000, _hr(147, 151))]
    if any("strides" in x or "pickup" in x for x in st):
        m = re.match(r"([\d,]+) km", st[0]); easy = float(m.group(1).replace(",", ".")) if m else mk - 0.6
        n = int(re.search(r"(\d+) × 100", next(x for x in st if "100 m" in x)).group(1))
        rec_m = 100 if "jog 100 m" in " ".join(st) else None
        return [_s("run", easy * 1000, base or EZ), _strides(n, rec_m)]
    m = re.match(r"([\d,]+) km terakhir: HR boleh sampai (\d+)", st[1]) if s["kind"] == "long" and len(st) == 2 else None
    if m and base:  # long run: seperempat akhir boleh sedikit lebih tinggi
        tail = float(m.group(1).replace(",", "."))
        return [_s("run", (mk - tail) * 1000, base), _s("run", tail * 1000, _hr(base[1], int(m.group(2))))]
    return [_s("run", mk * 1000, base or EZ)]


def _tree(s):
    wu = s["wu"]; cd = s["cd"]
    wuh = _hr(105, 130) if "≤ 130" in wu["desc"] else (_hr(100, 125) if "≤ 125" in wu["desc"] else WUH)
    out = ([_s("wu", wu["km"] * 1000, wuh)] if wu["km"] > 0 else []) + _main(s)
    if cd["km"] > 0: out.append(_s("cd", cd["km"] * 1000, CDR if s["kind"] == "recovery" else CDH))
    return out


def steps_for(s):
    flat = []
    for x in _tree(s):
        for y in ([x] if "rep" not in x else [z for _ in range(x["rep"]) for z in x["sets"]]):
            flat.append([y["kind"], y["m"] or None, y["t"][0], y["t"][1], y["t"][2]] + ([y["sec"]] if y.get("sec") else []))
    return flat


def sections_for(s):
    TYPE = dict(wu=1, run=2, work=2, rec=3, cd=4)
    def sec(y):
        d = dict(sectionType=TYPE[y["kind"]])
        if y.get("sec"): d.update(targetType=2, targetValue=y["sec"])
        else: d.update(targetType=1, targetValue=y["m"])
        d.update(intensityType=1 if y["t"][0] == "hr" else 2, intensityValueStart=y["t"][1], intensityValueEnd=y["t"][2])
        return d
    out = []
    for x in _tree(s):
        out.append(sec(x) if "rep" not in x else dict(intervalGroup=True, repeats=x["rep"], sets=[sec(y) for y in x["sets"]]))
    return out


def _f(x): return str(x).rstrip("0").rstrip(".") if isinstance(x, float) else str(x)


def course_for(s):
    """Satu course lengkap untuk plan Coros (nama + deskripsi + sections), format sama dengan plan yang sudah ada."""
    t = s["target"]; m = s["main"]
    tgt = f"Target {t['mode']}: {t['range']}." if t["mode"] in ("HR", "Pace") else f"Target: {t['range']}."
    desc = (f"Total {_f(s['km'])} km · WU {_f(s['wu']['km'])} km + inti {_f(m['km'])} km + CD {_f(s['cd']['km'])} km. {m['desc']} "
            + (f"Menu: {' · '.join(m['steps'])}. " if m.get("steps") else "")
            + f"{tgt} {t.get('note', '')} Pemanasan: {s['wu']['desc']} Pendinginan: jog pelan, 3 menit pertama abaikan HR, lalu HR ≤ 145.")
    return dict(courseName=s["title"][:100], courseDescription=" ".join(desc.split()), sportType=1, sections=sections_for(s))
