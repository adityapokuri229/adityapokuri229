"""Draws the header, project cards and link buttons in ../assets.

Run from a folder that has the NammaBMTCList and stock-market repos inside repos/:
    pip install fonttools uharfbuzz
    python3 path/to/design/make.py
Fonts: Adwaita Sans and Adwaita Mono, at the paths set in kit.py.
"""
import json, math, random
from pathlib import Path
from kit import *
from city import network, long_routes

OUT = Path(__file__).resolve().parent.parent / "assets"

# ---------- 1. City at night: the real bus network ----------
W, H = 1200, 460
args = (77.305, 77.735, 12.972)
tiers, dots, _ = network(W, H, *args)
runs = long_routes(W, H, args, 7)
print("city routes:", [r[1] for r in runs])
css = "@keyframes go{from{stroke-dashoffset:1030}to{stroke-dashoffset:0}}.bus{fill:none;stroke:#fff3d6;stroke-width:3.4;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:22 1008;animation:go linear infinite}"
body = f'<defs><clipPath id="r"><rect width="{W}" height="{H}" rx="18"/></clipPath><linearGradient id="f"><stop offset="0" stop-color="#0b0d12"/><stop offset=".34" stop-color="#0b0d12" stop-opacity=".93"/><stop offset=".62" stop-color="#0b0d12" stop-opacity="0"/></linearGradient></defs><g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="#0b0d12"/><g fill="none" stroke-linecap="round">'
for d, col, sw in zip(tiers, ("#4a3a24", "#a8712a", "#ffb547"), (1, 1.5, 2.2)): body += f'<path d="{d}" stroke="{col}" stroke-width="{sw}"/>'
body += f'<path d="{dots}" stroke="#ffd591" stroke-width="2.4" opacity=".55"/></g>'
for i, r in enumerate(runs): body += f'<path class="bus" pathLength="1000" d="{r[2]}" style="animation-duration:{max(14, r[0] / 45):.0f}s;animation-delay:-{i * 5}s"/>'
body += f'<rect width="{W}" height="{H}" fill="url(#f)"/>'
body += text("Aditya", 56, 206, 104, "#fff", weight=750, track=-.035) + text("Pokuri", 56, 306, 104, "#fff", weight=750, track=-.035)
body += text("Entrepreneur.", 60, 372, 33, "#ffb547", weight=650, track=-.01)
body += text("I build businesses and ship to prod.", 60, 414, 33, "#e6e0d4", weight=450, track=-.01)
body += "</g>"
(OUT / "header.svg").write_text(svg(W, H, body, css, "Aditya Pokuri. Entrepreneur. I build businesses and ship to prod."))

# ---------- Terminal: three real commands with their real output, trimmed ----------
W, H, SIZE, STEP = 1200, 262, 26, 38
SCENES = [
    ("yap", "yap", [
        [("you say    ", "dim"), ("meet at 7, sorry 8", "text")],
        [("yap types  ", "dim"), ("Meet at 8 PM", "good")],
        [("any app on Linux, Windows and macOS", "dim")]]),
    ("reelqueue", "reelqueue demo", [
        [("Mon 07 Jan 19:00  instagram  ", "text"), ("live", "good")],
        [("Mon 07 Jan 19:00  youtube    ", "text"), ("live", "good")],
        [("OK: no clashes, no duplicates", "dim")]]),
    ("namma-bmtc", "curl -sL nammabmtcdb-api.onrender.com/routes/500-D | jq", [
        [('"name": ', "dim"), ('"BEL Factory \u21d4 Central Silk Board"', "good"), (",", "dim")],
        [('"category": ', "dim"), ('"orbital"', "good"), (",", "dim")],
        [('"stops_count": ', "dim"), ("40", "text"), (",", "dim")]]),
]
INK = dict(text="#e6e0d4", dim="#8d8a83", good="#ffb547")
LOOP, TURN = 18, 100 / len(SCENES)  # seconds for all scenes, and each scene's share in percent
css = f".s,.x,.o{{animation-duration:{LOOP}s;animation-iteration-count:infinite;animation-timing-function:step-end}}.x{{transform-box:fill-box;transform-origin:left}}@keyframes blink{{50%{{opacity:0}}}}.cur{{animation:blink 1s step-end infinite}}"
body = f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" fill="#0b0d12" stroke="#2b2f36" stroke-width="2"/><path d="M1 56H{W - 1}" stroke="#2b2f36" stroke-width="2"/>'
tab_x = 40
for i, (tab, cmd, lines) in enumerate(SCENES):
    start, end = i * TURN, (i + 1) * TURN
    typed = start + 1.5 + min(9, len(cmd) * .45)
    def window(name, a, b):  # visible only between a and b percent of the loop
        before = "0%{opacity:0}" if a > 0 else ""
        after = f"{b:.2f}%{{opacity:0}}" if b < 100 else ""
        return f"@keyframes {name}{{{before}{a:.2f}%{{opacity:1}}{after}}}"
    css += window(f"s{i}", start, end) + window(f"o{i}", typed + 1.5, end)
    css += f"@keyframes x{i}{{0%{{transform:scaleX(0)}}{start + 1.5:.2f}%{{transform:scaleX(0);animation-timing-function:steps({len(cmd)})}}{typed:.2f}%,to{{transform:scaleX(1)}}}}"
    hide = "" if i == 0 else ' opacity="0"'  # what shows if animation is off
    tw = width(tab, 21, MONO)
    body += text(tab, tab_x, 36, 21, "#66645f", MONO)
    body += f'<g class="s" style="animation-name:s{i}"{hide}>' + text(tab, tab_x, 36, 21, "#e6e0d4", MONO) + f'<rect x="{tab_x}" y="53" width="{tw:.0f}" height="4" rx="2" fill="#ffb547"/>'
    y = 102
    cw, px = width(cmd, SIZE, MONO), 40 + width("$ ", SIZE, MONO)
    body += text("$", 40, y, SIZE, "#ffb547", MONOB)
    body += f'<clipPath id="t{i}"><rect class="x" style="animation-name:x{i}" x="{px:.1f}" y="{y - 30}" width="{cw + 2:.1f}" height="42"/></clipPath><g clip-path="url(#t{i})">' + text(cmd, px, y, SIZE, "#fff", MONO) + "</g>"
    body += f'<g class="o" style="animation-name:o{i}">'
    for n, parts in enumerate(lines):
        x = 40
        for value, ink in parts:
            body += text(value, x, y + 44 + n * STEP, SIZE, INK[ink], MONO); x += len(value) * width("0", SIZE, MONO)
    body += "</g></g>"; tab_x += tw + 44
(OUT / "terminal.svg").write_text(svg(W, H, body, css, "Terminal showing yap, reelqueue and Namma BMTC running"))

# ---------- Project cards ----------
W, H = 600, 296


def card(name, bg, ink, soft, title, lines, art, css="", border=None):
    b = f'<defs><clipPath id="r"><rect width="{W}" height="{H}" rx="22"/></clipPath></defs><g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="{bg}"/><g transform="translate(0 -14)">{art}</g>'
    b += text(title, 34, 214, 40, ink, weight=750, track=-.025)
    for i, l in enumerate(lines): b += text(l, 35, 246 + i * 27, 21, soft, weight=500)
    b += "</g>"
    if border: b += f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="21" fill="none" stroke="{border}" stroke-width="2"/>'
    (OUT / f"card-{name}.svg").write_text(svg(W, H, b, css, f"{title}: {' '.join(lines)}", shown=390))


# yap: hold the keys, speak
random.seed(2)
def key(x, w, s): return f'<g class="k"><rect x="{x}" y="66" width="{w}" height="72" rx="13" fill="#2b0f08"/>{text(s, x + w / 2, 110, 24, "#ffd9cf", weight=600, anchor="middle")}</g>'
art = f'<rect x="34" y="72" width="108" height="74" rx="13" fill="#b93a20"/><rect x="154" y="72" width="108" height="74" rx="13" fill="#b93a20"/>' + key(34, 108, "Ctrl") + key(154, 108, "Shift")
for i in range(24):
    h = 14 + 78 * abs(math.sin(i * .55)) * (.55 + .45 * random.random())
    art += f'<rect class="b" x="{294 + i * 11.6:.1f}" y="{104 - h / 2:.1f}" width="5.6" height="{h:.1f}" rx="2.8" fill="#2b0f08" style="animation-delay:-{random.random():.2f}s;animation-duration:{.5 + random.random() * .5:.2f}s"/>'
card("yap", "#ff6d4d", "#2b0f08", "#5a2013", "yap", ["Hold two keys and talk. It types", "what you meant, in any app."], art,
     "@keyframes v{from{transform:scaleY(.3)}to{transform:scaleY(1)}}.b{transform-box:fill-box;transform-origin:center;animation:v .6s ease-in-out infinite alternate}@keyframes k{0%,12%,88%,to{transform:none}20%,80%{transform:translateY(6px)}}.k{animation:k 5s infinite}")

# Trace: a line finding its way through the chapters
pts = [(50, 140), (128, 74), (206, 122), (284, 58), (362, 128), (440, 76), (550, 44)]
d = f"M{pts[0][0]} {pts[0][1]}" + "".join(f"C{(a[0] + b[0]) / 2} {a[1]} {(a[0] + b[0]) / 2} {b[1]} {b[0]} {b[1]}" for a, b in zip(pts, pts[1:]))
art = f'<path d="{d}" fill="none" stroke="#34343a" stroke-width="5"/><path class="t" pathLength="100" d="{d}" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
for i, (x, y) in enumerate(pts): art += f'<circle cx="{x}" cy="{y}" r="11" fill="#0a0a0b" stroke="#5a5a62" stroke-width="4"/><circle class="n" cx="{x}" cy="{y}" r="11" fill="#fff" style="animation-delay:{.3 + i * .42:.2f}s"/>'
card("trace", "#0a0a0b", "#fff", "#b4b4bc", "Trace", ["Notes, past papers and an AI that", "knows where you are. For CBSE."], art,
     "@keyframes t{from{stroke-dashoffset:100}to{stroke-dashoffset:0}}.t{stroke-dasharray:100;animation:t 3s ease-in-out .3s both}@keyframes n{from{opacity:0}to{opacity:1}}.n{animation:n .2s both}", "#34343a")

# reelqueue: a week of posts sliding into their slots
art = ""
for i, day in enumerate("MTWTFSS"):
    x = 34 + i * 77
    art += text(day, x + 34, 48, 20, "#b9c8ff", weight=600, anchor="middle") + f'<rect x="{x}" y="60" width="68" height="108" rx="11" fill="#2348c4"/>'
for n, (i, col) in enumerate([(0, "#fff"), (2, "#ffce4a"), (3, "#fff"), (5, "#ffce4a")]):
    x = 34 + i * 77
    art += f'<g class="q" style="animation-delay:{.3 + n * .35:.2f}s"><rect x="{x}" y="60" width="68" height="108" rx="11" fill="{col}"/><path d="M{x + 25} 98l24 16-24 16z" fill="#2348c4"/></g>'
card("reelqueue", "#3262ee", "#fff", "#dbe4ff", "reelqueue", ["Schedules Reels and Shorts from", "a git repo, with your laptop off."], art,
     "@keyframes q{from{opacity:0;transform:translateY(-60px)}to{opacity:1;transform:none}}.q{animation:q .6s cubic-bezier(.2,.9,.2,1) both}")

# Namma BMTC: real routes around Majestic
area = (77.47, 77.70, 12.945)
tiers, _, _ = network(W, 330, *area)
buses = "".join(f'<path class="m" pathLength="1000" d="{r[2]}" style="animation-duration:{max(9, r[0] / 45):.0f}s;animation-delay:-{i * 3}s"/>' for i, r in enumerate(long_routes(W, 330, area, 5, 14)))
art = '<g fill="none" stroke-linecap="round" stroke="#3a2404">' + "".join(f'<path d="{t}" stroke-width="{s}" opacity="{o}"/>' for t, s, o in zip(tiers, (1.1, 1.7, 2.9), (.3, .55, .9))) + buses + '</g><defs><linearGradient id="g" x2="0" y2="1"><stop offset=".42" stop-color="#ffb547" stop-opacity="0"/><stop offset=".6" stop-color="#ffb547"/></linearGradient></defs><rect width="600" height="330" fill="url(#g)"/>'
card("bmtc", "#ffb547", "#2a1a02", "#5c3d0c", "Namma BMTC", ["2,957 Bengaluru bus routes to search", "and map, with an open API."], art,
     "@keyframes m{from{stroke-dashoffset:1040}to{stroke-dashoffset:0}}.m{stroke:#fff;stroke-width:6;stroke-linejoin:round;stroke-dasharray:32 1008;animation:m linear infinite}")

# Stock market: real candles from the game's own price data
rows = [r["prices"]["TSMC"] for r in json.load(open("repos/stock-market/game_data_public.json"))["rows"] if r["session"] == 0]
step = 50; cs = [rows[i:i + step + 1] for i in range(0, 1200, step)]
lo, hi = min(map(min, cs)), max(map(max, cs)); Y = lambda p: 176 - (p - lo) / (hi - lo) * 142
art = ""
for i, c in enumerate(cs):
    x = 42 + i * 22.4; up = c[-1] >= c[0]; col = "#b8f5cf" if up else "#ff8f7a"; a, b = sorted((Y(c[0]), Y(c[-1])))
    art += f'<g class="c" style="animation-delay:{i * .07:.2f}s"><path d="M{x + 6.5:.1f} {Y(max(c)):.1f}V{Y(min(c)):.1f}" stroke="{col}" stroke-width="2.4"/><rect x="{x:.1f}" y="{a:.1f}" width="13" height="{max(3, b - a):.1f}" rx="2" fill="{col}"/></g>'
card("stock", "#0d5a40", "#fff", "#c5e8d6", "Stock Market Simulator", ["Real-time trading simulation, built", "for a live school competition."], art,
     "@keyframes c{from{opacity:0}to{opacity:1}}.c{animation:c .25s both}")

# donechime: ding
art = "".join(f'<circle class="r" cx="300" cy="98" r="40" fill="none" stroke="#7a4bd6" stroke-width="4" style="animation-delay:{i * 1.1}s"/>' for i in range(3))
art += '<circle cx="300" cy="98" r="40" fill="#7a4bd6"/><path d="M282 99l13 13 24-27" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
card("chime", "#efe7fb", "#24123f", "#56427a", "donechime", ["Claude Code plugin that plays a", "chime when the work is done."], art,
     "@keyframes r{from{transform:scale(1);opacity:.8}to{transform:scale(1.95);opacity:0}}.r{transform-box:fill-box;transform-origin:center;animation:r 3.3s linear infinite}")


# Links, the same width as a card
def link(name, label, icon):
    w, h = 600, 84
    b = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="21" fill="#0b0d12" stroke="#2b2f36" stroke-width="2"/><g transform="translate(30 22)">{icon}</g>'
    b += text(label, 88, 51, 25, "#fff", weight=600, track=-.01)
    b += '<path d="M544 51l18-18M549 33h13v13" fill="none" stroke="#8d8a83" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>'
    (OUT / f"link-{name}.svg").write_text(svg(w, h, b, "", label, shown=390))


link("linkedin", "LinkedIn", '<rect width="40" height="40" rx="9" fill="#0a66c2"/>' + text("in", 20, 31, 29, "#fff", weight=800, track=-.04, anchor="middle"))
link("trace", "asktrace.app", '<path d="M4 30C12 30 10 10 20 10S28 26 36 8" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round"/><g fill="#fff"><circle cx="4" cy="30" r="5"/><circle cx="20" cy="10" r="5"/><circle cx="36" cy="8" r="5"/></g>')
