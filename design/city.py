import json, math
from collections import Counter
R = json.load(open("repos/NammaBMTCList/routes.json")); S = json.load(open("repos/NammaBMTCList/locations.json"))


def stops(v):
    v = max(v, key=lambda q: len(q.get("stops", []))) if isinstance(v, list) else v
    return [t for t in v.get("stops", []) if t in S]


def km(a, b):
    (p, q), (r, s) = S[a], S[b]
    return math.hypot((p - r) * 111, (q - s) * 108)


def network(w, h, lng0, lng1, lat_mid, max_km=2.5):
    k = w / (lng1 - lng0)
    pt = lambda n: ((S[n][1] - lng0) * k, h / 2 - (S[n][0] - lat_mid) * k / .974)
    inside = lambda p: -30 < p[0] < w + 30 and -30 < p[1] < h + 30
    use = Counter()
    for v in R.values():
        st = stops(v)
        for a, b in zip(st, st[1:]):
            if a != b and km(a, b) < max_km:
                use[tuple(sorted((a, b)))] += 1
    tiers = [[], [], []]
    for (a, b), n in use.items():
        p, q = pt(a), pt(b)
        if inside(p) or inside(q):
            tiers[0 if n < 6 else 1 if n < 40 else 2].append(f"M{p[0]:.0f} {p[1]:.0f}L{q[0]:.0f} {q[1]:.0f}")
    dots = {f"M{x:.0f} {y:.0f}h0" for x, y in map(pt, S) if inside((x, y))}
    def route(key):
        st = stops(R[key]); pts = [pt(st[0])]
        for a, b in zip(st, st[1:]):
            if km(a, b) < 6: pts.append(pt(b))
        return "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in pts), pts
    return ["".join(t) for t in tiers], "".join(sorted(dots)), route


def long_routes(w, h, args, count, need=24):
    """Real routes that stay on screen longest and don't overlap much."""
    _, _, route = network(w, h, *args)
    found = []
    for key in R:
        st = stops(R[key])
        if len(st) < need or any(km(a, b) > 4 for a, b in zip(st, st[1:])): continue
        d, pts = route(key)
        on = [p for p in pts if 0 < p[0] < w and 0 < p[1] < h]
        if len(on) < len(pts) * .8: continue
        found.append((sum(math.dist(a, b) for a, b in zip(pts, pts[1:])), key, d, {(round(x / 25), round(y / 25)) for x, y in on}))
    found.sort(reverse=True); picked = []
    for f in found:
        if all(len(f[3] & g[3]) < .3 * len(f[3]) for g in picked): picked.append(f)
        if len(picked) == count: break
    return picked
