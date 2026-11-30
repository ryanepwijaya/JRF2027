"""Impor arsip training block (plan vs realisasi) jadi archive/<id>.json untuk web.

Pakai: python3 src/archive_import.py <id> <history.json> <recap.md> <tahun>
- history.json : {"block", "sessions":[{week, phase, day, plan_date, actual_date, type, plan{...}, realisasi{...}}]}
- recap.md     : rekap dengan bagian "## Hasil utama", "## Pola yang terlihat di data",
                 "## Ringkasan per minggu" (tabel), "## Long run: plan vs realisasi" (tabel),
                 "## Catatan sumber data & keterbatasan", dan "## Minggu N — Fase (tgl – tgl)".
"""
import json, os, re, sys, datetime as dt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MON = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "Mei": 5, "Jun": 6, "Jul": 7, "Agu": 8, "Sep": 9, "Okt": 10, "Nov": 11, "Des": 12}


def iso(s, year):
    if not s or s == "-": return None
    d, m = s.split()[:2]
    return dt.date(year, MON[m[:3]], int(d)).isoformat()


def section(md, title):
    m = re.search(r"^## " + re.escape(title) + r".*?$\n(.*?)(?=^## |\Z)", md, re.M | re.S)
    return m.group(1) if m else ""


def bullets(txt):
    out = []
    for line in txt.splitlines():
        if re.match(r"^(- |\d+\. )", line):
            out.append(re.sub(r"^(- |\d+\. )", "", line).strip())
        elif line.startswith("  - ") and out:
            out[-1] += " " + line.strip()[2:]
    return out


def table(txt):
    rows = [l for l in txt.splitlines() if l.startswith("|")]
    if len(rows) < 3: return []
    head = [c.strip() for c in rows[0].strip("|").split("|")]
    return [dict(zip(head, [c.strip() for c in r.strip("|").split("|")])) for r in rows[2:]]


def num(x):
    m = re.search(r"[\d.]+", x or "")
    return float(m.group()) if m else None


def frac(weeks, key, i):
    v = [w.get(key) for w in weeks]
    if not all(v): return None
    return sum(int(x.split("/")[i]) for x in v)


def main(bid, hist_path, md_path, year):
    H = json.load(open(hist_path, encoding="utf-8"))
    md = open(md_path, encoding="utf-8").read()
    head = md.split("## Hasil utama")[0]
    intro = next((l for l in head.splitlines() if l.startswith("Atlet:")), "")
    weeks_tbl = {int(r["Wk"]): r for r in table(section(md, "Ringkasan per minggu"))}
    wk_meta = {}
    for m in re.finditer(r"^## Minggu (\d+) — ([^\n]+) \(([^()]+)\)\s*$\n(.*?)(?=^#### |^## |\Z)", md, re.M | re.S):
        n = int(m.group(1)); notes = [b for b in bullets(m.group(4)) if b.startswith("Fase:")]
        wk_meta[n] = dict(phase=m.group(2).strip(), range=m.group(3).strip(), note=notes[0][5:].strip() if notes else "")
    weeks = {}
    for s in H["sessions"]:
        w = weeks.setdefault(s["week"], dict(n=s["week"], days=[]))
        r = s.get("realisasi") or {}
        w["days"].append(dict(
            day=s["day"], date=iso(s["plan_date"], year),
            moved=iso(s["actual_date"], year) if s.get("actual_date") and s["actual_date"] != s["plan_date"] else None,
            type=s["type"], plan={k: v for k, v in (s.get("plan") or {}).items() if v not in ("", "–", None)},
            real=dict(km=num(r.get("distance_km")) if r.get("distance_km") not in ("-", "", None) else None,
                      km_txt=r.get("distance_km") if r.get("distance_km") not in ("-", "") else None,
                      pace=r.get("pace") if r.get("pace") not in ("-", "") else None,
                      hr=r.get("hr_avg") if r.get("hr_avg") not in ("-", "") else None,
                      rpe=r.get("rpe") or None, status=r.get("status") or "no_data",
                      shoes=r.get("shoes") or None, weather=r.get("weather") if r.get("weather") not in ("", "-") else None,
                      notes=r.get("notes") if r.get("notes") not in ("", "Tidak ada data tercatat.", "Tidak ada kondisi/kejadian khusus") else None)))
    out_weeks = []
    for n in sorted(weeks):
        t = weeks_tbl.get(n, {}); mm = wk_meta.get(n, {})
        days = weeks[n]["days"]
        out_weeks.append(dict(n=n, phase=mm.get("phase") or t.get("Fase"), range=mm.get("range"), note=mm.get("note"),
                              start=min(d["date"] for d in days), plan_km=num(t.get("Plan km")), real_km=num(t.get("Realisasi km")),
                              plan_txt=t.get("Plan km"), runs=t.get("Lari"), gym=t.get("Gym"), days=days))
    lr = table(section(md, "Long run: plan vs realisasi"))
    run_types = {"Easy", "Long Run", "Speed", "Threshold", "Recovery", "FM RACE"}
    runs = [d for w in out_weeks for d in w["days"] if d["type"] in run_types and d["type"] != "Recovery" or (d["type"] == "Recovery" and d["plan"].get("dist", "0 km") not in ("0 km",))]
    done = lambda ds: sum(1 for d in ds if d["real"]["status"] in ("completed", "modified"))
    gyms = [d for w in out_weeks for d in w["days"] if d["type"] == "Gym"]
    total = sum(w["real_km"] or 0 for w in out_weeks)
    out = dict(id=bid, title=H.get("block"), intro=intro.replace("Atlet: Ryan · ", ""),
               highlights=bullets(section(md, "Hasil utama")), patterns=bullets(section(md, "Pola yang terlihat di data")),
               sources=bullets(section(md, "Catatan sumber data & keterbatasan")),
               summary=dict(total_km=round(total, 1), plan_km=round(sum(w["plan_km"] or 0 for w in out_weeks), 0),
                            runs_done=frac(out_weeks, "runs", 0) or done(runs), runs_planned=frac(out_weeks, "runs", 1) or len(runs),
                            gym_done=frac(out_weeks, "gym", 0) or done(gyms), gym_planned=frac(out_weeks, "gym", 1) or len(gyms),
                            lr_max=max((num(r.get("Realisasi")) or 0) for r in lr if r.get("Wk") != "20"),
                            lr25=sum(1 for r in lr if (num(r.get("Realisasi")) or 0) >= 25 and r.get("Wk") != "20")),
               longruns=lr, weeks=out_weeks)
    os.makedirs(os.path.join(ROOT, "archive"), exist_ok=True)
    json.dump(out, open(os.path.join(ROOT, "archive", bid + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return out


if __name__ == "__main__":
    o = main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]))
    print(json.dumps(o["summary"]), len(o["weeks"]), "weeks", len(o["highlights"]), "highlights", len(o["patterns"]), "patterns")
    print(o["intro"]); print(o["weeks"][14]["note"], o["weeks"][14]["range"], o["weeks"][14]["phase"])
