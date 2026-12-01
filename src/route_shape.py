"""Ubah encoded polyline (Strava reduced_polyline) jadi BENTUK rute saja, tanpa koordinat GPS.

Pakai: echo '<polyline>' | python3 src/route_shape.py
Keluaran: JSON list datar [x0, y0, x1, y1, ...] integer 0–1000 (utara di atas, rasio dijaga).
Yang disimpan cuma bentuk relatif: tidak ada lat/lng, skala, atau posisi di peta.
"""
import json, math, sys


def decode(s):
    pts, i, lat, lng = [], 0, 0, 0
    while i < len(s):
        for which in (0, 1):
            shift = res = 0
            while True:
                b = ord(s[i]) - 63; i += 1
                res |= (b & 0x1f) << shift; shift += 5
                if b < 0x20: break
            d = ~(res >> 1) if res & 1 else res >> 1
            if which == 0: lat += d
            else: lng += d
        pts.append((lat / 1e5, lng / 1e5))
    return pts


def shape(poly):
    pts = decode(poly.strip())
    if len(pts) < 2: return []
    k = math.cos(math.radians(sum(p[0] for p in pts) / len(pts)))
    xy = [(p[1] * k, -p[0]) for p in pts]
    x0, x1 = min(p[0] for p in xy), max(p[0] for p in xy)
    y0, y1 = min(p[1] for p in xy), max(p[1] for p in xy)
    span = max(x1 - x0, y1 - y0) or 1
    ox, oy = (span - (x1 - x0)) / 2, (span - (y1 - y0)) / 2
    out, last = [], None
    for x, y in xy:
        q = (round((x - x0 + ox) / span * 1000), round((y - y0 + oy) / span * 1000))
        if q != last: out += list(q); last = q
    return out


if __name__ == "__main__":
    print(json.dumps(shape(sys.stdin.read()), separators=(",", ":")))
