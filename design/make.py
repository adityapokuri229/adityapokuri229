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
body += text("Aditya", 56, 212, 104, "#fff", weight=750, track=-.035) + text("Pokuri", 56, 312, 104, "#fff", weight=750, track=-.035)
body += text("I build apps and open-source tools", 60, 368, 25, "#d8d2c6", weight=450) + text("in Bengaluru.", 60, 400, 25, "#d8d2c6", weight=450)
body += "</g>"
(OUT / "header.svg").write_text(svg(W, H, body, css, "Aditya Pokuri. I build apps and open-source tools in Bengaluru."))

# ---------- Project cards ----------
W, H = 600, 330


def card(name, bg, ink, soft, title, lines, art, css="", border=None):
    b = f'<defs><clipPath id="r"><rect width="{W}" height="{H}" rx="22"/></clipPath></defs><g clip-path="url(#r)"><rect width="{W}" height="{H}" fill="{bg}"/>{art}'
    b += text(title, 34, 240, 42, ink, weight=750, track=-.025)
    for i, l in enumerate(lines): b += text(l, 35, 273 + i * 28, 21.5, soft, weight=500)
    b += "</g>"
    if border: b += f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="21" fill="none" stroke="{border}" stroke-width="2"/>'
    (OUT / f"card-{name}.svg").write_text(svg(W, H, b, css, f"{title}: {' '.join(lines)}"))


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

# done-chime: ding
art = "".join(f'<circle class="r" cx="300" cy="98" r="40" fill="none" stroke="#7a4bd6" stroke-width="4" style="animation-delay:{i * 1.1}s"/>' for i in range(3))
art += '<circle cx="300" cy="98" r="40" fill="#7a4bd6"/><path d="M282 99l13 13 24-27" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'
card("chime", "#efe7fb", "#24123f", "#56427a", "donechime", ["Claude Code plugin that plays a", "chime when the work is done."], art,
     "@keyframes r{from{transform:scale(1);opacity:.8}to{transform:scale(2.25);opacity:0}}.r{transform-box:fill-box;transform-origin:center;animation:r 3.3s linear infinite}")


# Link buttons
def button(name, bg, fg, label, icon):
    w = 78 + width(label, 25, weight=650); w = round(w + 26)
    b = f'<rect width="{w}" height="64" rx="16" fill="{bg}"/><g transform="translate(22 14)">{icon}</g>' + text(label, 70, 41, 25, fg, weight=650, track=-.01)
    (OUT / f"link-{name}.svg").write_text(svg(w, 64, b, "", label)); return w
sz = {}
sz["linkedin"] = button("linkedin", "#0a66c2", "#fff", "LinkedIn", '<rect width="36" height="36" rx="7" fill="#fff"/>' + text("in", 18, 28, 27, "#0a66c2", weight=800, track=-.04, anchor="middle"))
sz["trace"] = button("trace", "#ffb547", "#2a1a02", "asktrace.app", '<path d="M8 28L28 8M12 8h16v16" fill="none" stroke="#2a1a02" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>')
