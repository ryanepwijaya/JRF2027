"""Olah data race (stream Strava detik-per-detik) jadi file ringkas untuk menu Races.

Pakai:  python3 src/race_process.py <slug> <stream.json>
- <slug> harus ada di data/races_meta.json (nama, tanggal, sepatu, catatan, dst. ditulis manual).
- <stream.json> = hasil Strava get_activity_streams (time, distance, heart_rate, velocity_smooth,
  altitude, cadence, watts, location, grade_smooth, moving), resolusi penuh.
Hasil:
- races/<slug>.json      : detail (split per km, seri grafik per 100 m, rute) — dimuat saat halaman race dibuka
- data/races_stats.json  : ringkasan angka per race (digabung ke DATA.races oleh build.py)
"""
import json, math, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZONES = [(0, 124), (125, 155), (156, 170), (171, 185), (186, 999)]  # zona HR Strava (HR max 191)
WALK_CAD = 70  # cadence Strava per kaki; < 70 (= < 140 spm) saat bergerak dihitung jalan kaki


def r(x, n=1):
    return None if x is None else round(x, n)


def mean(a):
    a = [x for x in a if x is not None]
    return sum(a) / len(a) if a else None


def process(slug, path):
    s = json.load(open(path))
    t, d, hr, v = s["time"], s["distance"], s["heart_rate"], s["velocity_smooth"]
    alt, cad, w, loc, mv = s["altitude"], s["cadence"], s.get("watts") or [None] * len(t), s["location"], s["moving"]
    n = len(t)
    total_d, total_t = d[-1], t[-1]

    def idx_at(dist):
        lo, hi = 0, n - 1
        while lo < hi:
            m = (lo + hi) // 2
            if d[m] < dist: lo = m + 1
            else: hi = m
        return lo

    def seg(i0, i1):
        hrs, cds, ws = hr[i0:i1 + 1], cad[i0:i1 + 1], w[i0:i1 + 1]
        up = dn = 0.0
        for k in range(i0 + 1, i1 + 1):
            dz = alt[k] - alt[k - 1]
            if dz > 0: up += dz
            else: dn -= dz
        walk = sum(1 for k in range(i0, i1 + 1) if mv[k] and cad[k] < WALK_CAD)
        dist = d[i1] - d[i0]; dur = t[i1] - t[i0]
        return dict(km=r(dist / 1000, 3), sec=dur, pace=r(dur / (dist / 1000), 0) if dist > 0 else None,
                    hr=r(mean(hrs), 0), hrmax=max(hrs) if hrs else None, cad=r(mean(cds) * 2, 0) if cds else None,
                    w=r(mean(ws), 0), up=r(up, 0), dn=r(dn, 0), walk=walk)

    # split per km
    splits, i0, k = [], 0, 1
    while k * 1000 <= total_d:
        i1 = idx_at(k * 1000); splits.append(seg(i0, i1)); i0 = i1; k += 1
    if total_d - (k - 1) * 1000 > 50: splits.append(seg(i0, n - 1))
    # split per 5 km
    s5, i0, k = [], 0, 1
    while k * 5000 <= total_d:
        i1 = idx_at(k * 5000); x = seg(i0, i1); x["at"] = k * 5; x["cum"] = t[i1]; s5.append(x); i0 = i1; k += 1
    x = seg(i0, n - 1); x["at"] = r(total_d / 1000, 2); x["cum"] = total_t; s5.append(x)
    # paruh pertama vs kedua
    mid = idx_at(total_d / 2)
    h1, h2 = seg(0, mid), seg(mid, n - 1)
    ef = lambda h: (1000 / h["pace"]) / h["hr"] if h["pace"] and h["hr"] else None  # m/s per bpm
    decouple = r((ef(h1) - ef(h2)) / ef(h1) * 100, 1)
    # best effort di dalam race (jarak tetap, waktu tercepat)
    def best(dist):
        if total_d < dist: return None
        bt, j = None, 0
        for i in range(n):
            while j < n and d[j] - d[i] < dist: j += 1
            if j >= n: break
            dt = t[j] - t[i]
            if bt is None or dt < bt: bt = dt
        return bt
    bests = {k: best(m) for k, m in [("1k", 1000), ("5k", 5000), ("10k", 10000), ("hm", 21097.5)] if total_d >= m}
    # zona HR
    z = [0] * 5
    for h in hr:
        for zi, (a, b) in enumerate(ZONES):
            if a <= h <= b: z[zi] += 1; break
    zt = sum(z) or 1
    # waktu berhenti & jalan
    stopped = sum(1 for m in mv if not m)
    walking = sum(1 for k2 in range(n) if mv[k2] and cad[k2] < WALK_CAD)
    # kapan mulai melambat: km pertama di mana rata-rata 3 km bergulir > 8% lebih lambat dari median sepertiga awal
    full = [x for x in splits if x["km"] >= 0.99 and x["pace"]]
    first = sorted(x["pace"] for x in full[:max(3, len(full) // 3)])
    base = first[len(first) // 2] if first else None
    fade = None
    for i in range(2, len(full) - 2):
        roll = sum(x["pace"] for x in full[i:i + 3]) / 3
        if base and roll > base * 1.08 and sum(x["pace"] for x in full[i:]) / len(full[i:]) > base * 1.08:
            fade = i + 1; break
    # seri grafik per 100 m
    series, step = [], 100
    k = 0
    while k * step <= total_d:
        a, b = idx_at(max(0, k * step - 300)), idx_at(min(total_d, k * step + 300))
        dd, tt = d[b] - d[a], t[b] - t[a]
        i = idx_at(k * step)
        series.append([r(d[i] / 1000, 2), t[i], hr[i], r(tt / (dd / 1000), 0) if dd > 0 else None, r(alt[i], 1), cad[i] * 2])
        k += 1
    # rute (± tiap 40 m)
    route, last = [], -1e9
    for i in range(n):
        if d[i] - last >= 40 or i == n - 1:
            route.append([round(loc[i][0], 5), round(loc[i][1], 5)]); last = d[i]

    up_total = sum(x["up"] or 0 for x in splits); dn_total = sum(x["dn"] or 0 for x in splits)
    stats = dict(dist=r(total_d / 1000, 2), elapsed=total_t, moving=total_t - stopped, pace=r(total_t / (total_d / 1000), 0),
                 hr=r(mean(hr), 0), hrmax=max(hr), cad=r(mean(cad) * 2, 0), w=r(mean([x for x in w if x]), 0),
                 up=r(up_total, 0), dn=r(dn_total, 0), altmin=r(min(alt), 0), altmax=r(max(alt), 0),
                 h1=dict(sec=h1["sec"], pace=h1["pace"], hr=h1["hr"]), h2=dict(sec=h2["sec"], pace=h2["pace"], hr=h2["hr"]),
                 split_diff=h2["sec"] - h1["sec"], decouple=decouple, zones=[r(x / zt * 100, 1) for x in z],
                 stopped=stopped, walking=walking, fade_km=fade, best=bests,
                 fastest_km=min((x for x in splits if x["km"] >= 0.99), key=lambda x: x["pace"])["pace"],
                 slowest_km=max((x for x in splits if x["km"] >= 0.99), key=lambda x: x["pace"])["pace"])
    detail = dict(slug=slug, splits=splits, s5=s5, series=series, route=route)
    os.makedirs(os.path.join(ROOT, "races"), exist_ok=True)
    json.dump(detail, open(os.path.join(ROOT, "races", slug + ".json"), "w"), separators=(",", ":"))
    sp = os.path.join(ROOT, "data", "races_stats.json")
    allst = json.load(open(sp)) if os.path.exists(sp) else {}
    allst[slug] = stats
    json.dump(allst, open(sp, "w"), indent=1)
    return stats, detail


if __name__ == "__main__":
    st, de = process(sys.argv[1], sys.argv[2])
    print(json.dumps(st, indent=1))
    print("splits", len(de["splits"]), "series", len(de["series"]), "route", len(de["route"]),
          "bytes", len(json.dumps(de, separators=(",", ":"))))
