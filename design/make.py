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
body += text("Entrepreneur and developer.", 60, 372, 33, "#ffb547", weight=650, track=-.01)
body += text("I build businesses and ship to prod.", 60, 414, 33, "#e6e0d4", weight=450, track=-.01)
body += "</g>"
(OUT / "header.svg").write_text(svg(W, H, body, css, "Aditya Pokuri. Entrepreneur and developer. I build businesses and ship to prod."))

# ---------- Terminal: one session that types, answers and scrolls ----------
W, SIZE, STEP, ROWS, TOPBAR = 1200, 28, 43, 6, 48
H = TOPBAR + ROWS * STEP + 30
SESSION = [  # command, output lines, seconds to read them
    ("whatis weave", ["weave (1)  - message it on WhatsApp, get back a real app", "             built for grassroots India. askweave.xyz"], 3),
    ("whatis trace", ["trace (1)  - notes, past papers and an AI tutor for CBSE", "             class 11 and 12. asktrace.app"], 3),
    ("whatis yap", ["yap (1)    - hold two keys, talk, it types what you meant"], 2.2),
    ("reelqueue demo", ["OK: no clashes, no duplicates"], 2),
    ("clear", [], .3),
]
KEY = .085  # seconds per typed character
cw = width("0", SIZE, MONO); x0 = 40; px = x0 + 4 * cw
total = sum(.7 + len(c) * KEY + .25 + wait for c, _, wait in SESSION)
pc = lambda t: f"{min(100, t / total * 100):.2f}%"
css = f".a{{animation-duration:{total:.2f}s;animation-iteration-count:infinite;animation-timing-function:step-end}}.x{{transform-box:fill-box;transform-origin:left}}"
cursor, scroll, rows_svg, t, row, read = [], ["0%{transform:none}"], "", 0, 0, 0
def shown_from(name, t):
    return f"@keyframes {name}{{0%{{opacity:0}}{pc(t)}{{opacity:1}}}}" if t > 0 else f"@keyframes {name}{{0%{{opacity:1}}}}"
def scroll_to(row, t):
    if row >= ROWS: scroll.append(f"{pc(t)}{{transform:translateY({-(row - ROWS + 1) * STEP}px)}}")
for i, (cmd, out, wait) in enumerate(SESSION):
    y = TOPBAR + 42 + row * STEP; scroll_to(row, t)
    css += shown_from(f"p{i}", t)
    begin = t + .7 + read  # sit at the prompt while the last answer is read
    done = begin + len(cmd) * KEY
    cursor += [f"{pc(t)}{{transform:translate(0,{row * STEP}px)}}", f"{pc(begin)}{{transform:translate(0,{row * STEP}px);animation-timing-function:steps({len(cmd)})}}", f"{pc(done)}{{transform:translate({len(cmd) * cw:.1f}px,{row * STEP}px)}}"]
    css += f"@keyframes x{i}{{0%{{transform:scaleX(0)}}{pc(begin)}{{transform:scaleX(0);animation-timing-function:steps({len(cmd)})}}{pc(done)},to{{transform:scaleX(1)}}}}"
    rows_svg += f'<g class="a" style="animation-name:p{i}">' + text("~ $", x0, y, SIZE, "#ffb547", MONOB)
    rows_svg += f'<clipPath id="t{i}"><rect class="a x" style="animation-name:x{i}" x="{px:.1f}" y="{y - 30}" width="{len(cmd) * cw + 1:.1f}" height="42"/></clipPath><g clip-path="url(#t{i})">' + text(cmd, px, y, SIZE, "#fff", MONO) + "</g></g>"
    row += 1; t = done + .25
    if out:
        css += shown_from(f"o{i}", t); scroll_to(row + len(out) - 1, t)
        rows_svg += f'<g class="a" style="animation-name:o{i}">'
        for n, line in enumerate(out):
            ly = TOPBAR + 42 + (row + n) * STEP
            lead = len(line) - len(line.lstrip())
            at = x0 + lead * cw
            for word in line.strip().split(" "):  # names and links stand out from the rest
                hot = word in ("weave", "trace", "yap", "OK:") and n == 0
                link = word.startswith("ask") and "." in word
                if word: rows_svg += text(word, at, ly, SIZE, "#4fd08f" if hot else "#ffb547" if link else "#e6e0d4", MONOB if hot else MONO)
                at += (len(word) + 1) * cw
        rows_svg += "</g>"; row += len(out)
    read = wait
css += "@keyframes cu{" + "".join(cursor) + "}@keyframes sc{" + "".join(scroll) + "}"
body = f'<defs><clipPath id="win"><rect y="{TOPBAR + 13}" width="{W}" height="{H - TOPBAR - 17}"/></clipPath></defs><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" fill="#0b0d12" stroke="#2b2f36" stroke-width="2"/><path d="M1 {TOPBAR}H{W - 1}" stroke="#2b2f36" stroke-width="2"/>'
body += "".join(f'<circle cx="{34 + i * 25}" cy="25" r="7" fill="#2b2f36"/>' for i in range(3)) + text("aditya@bengaluru", W / 2, 32, 19, "#66645f", MONO, anchor="middle")
body += f'<g clip-path="url(#win)"><g class="a" style="animation-name:sc">{rows_svg}<rect class="a" style="animation-name:cu" x="{px + 1:.1f}" y="{TOPBAR + 20}" width="{cw - 2:.1f}" height="28" fill="#ffb547" opacity=".85"/></g></g>'
(OUT / "shell.svg").write_text(svg(W, H, body, css, "Terminal explaining Weave, Trace, yap and reelqueue one command at a time"))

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

# Lead cards: taller, with the address on them
def lead(name, bg, ink, soft, title, lines, site, art, css, border):
    h = 490
    b = f'<defs><clipPath id="r"><rect width="600" height="{h}" rx="22"/></clipPath></defs><g clip-path="url(#r)"><rect width="600" height="{h}" fill="{bg}"/>{art}'
    if name == "weave": b += weave_logo(34, 342, 262, ink)
    else: b += trace_mark(35, 382, 43.6) + text(title, 34 + 1.77 * 43.6, 382, 60, ink, weight=750, track=-.035)
    w = width(site, 21, weight=600)
    b += f'<rect x="{566 - w - 32:.0f}" y="342" width="{w + 32:.0f}" height="42" rx="21" fill="{ink}"/>' + text(site, 550, 370, 21, bg, weight=600, anchor="end")
    for i, l in enumerate(lines): b += text(l, 36, 422 + i * 30, 23, soft, weight=500)
    b += f'</g><rect x="1" y="1" width="598" height="{h - 2}" rx="21" fill="none" stroke="{border}" stroke-width="2"/>'
    (OUT / f"lead-{name}.svg").write_text(svg(600, h, b, css, f"{title}: {' '.join(lines)}", shown=390))


# Weave: a voice note goes in, a website with a working backend comes out. English, then Hindi.
HINDI = "/usr/share/fonts/google-noto-vf/NotoSansDevanagari[wght].ttf"
RUN, LOOP = 10, 20  # seconds per language, and for both
RUNS = [("build a website for my bakery that can take orders", SANS, 19.6, "Live. Tap to open", SANS),
        ("मेरी बेकरी के लिए वेबसाइट बनाओ जो ऑर्डर भी ले सके", HINDI, 21.5, "लाइव है। खोलने के लिए टैप करें", HINDI)]
STEPS = [("Website", 4.8), ("Orders backend", 6.0), ("Database", 7.0)]
at = lambda r, sec: f"{(r * RUN + sec) / LOOP * 100:.2f}%"
css = f".v{{animation-duration:{LOOP}s;animation-iteration-count:infinite;animation-timing-function:step-end}}.g{{transform-box:fill-box;transform-origin:left}}.z{{transform-box:fill-box;transform-origin:center;animation:z .9s linear infinite}}@keyframes z{{to{{transform:rotate(360deg)}}}}"
def shows(name, r, start, end=RUN):
    """Fades in at `start`, gone at `end` (seconds within the run)."""
    global css
    css += f"@keyframes {name}{{0%,{at(r, start)}{{opacity:0;animation-timing-function:ease-out}}{at(r, start + .3)}{{opacity:1}}{at(r, end) if (r, end) != (1, RUN) else '99.99%'}{{opacity:0}}}}"
    return f'class="v" style="animation-name:{name}"'
def sweeps(name, r, start, end):
    global css
    css += f"@keyframes {name}{{0%,{at(r, start)}{{transform:scaleX(0);animation-timing-function:linear}}{at(r, end)},to{{transform:scaleX(1)}}}}"
    return f'class="v g" style="animation-name:{name}"'
random.seed(11)
bars = [8 + 28 * abs(math.sin(i * .7)) * (.4 + .6 * random.random()) for i in range(44)]
wave = lambda col: "".join(f'<rect x="{128 + i * 8.2:.1f}" y="{60 - h / 2:.1f}" width="4" height="{h:.1f}" rx="2" fill="{col}"/>' for i, h in enumerate(bars))
tick = lambda x, y: f'<circle cx="{x}" cy="{y}" r="10" fill="#1f7a4d"/><path d="M{x - 5} {y}l3.500 3.700 6.500-7" fill="none" stroke="#fff" stroke-width="2.600" stroke-linecap="round" stroke-linejoin="round"/>'
art = ""
for r, (say, font, size, live, live_font) in enumerate(RUNS):
    art += f'<g{"" if r == 0 else """ opacity="0" """} {shows(f"r{r}", r, 0)}>'
    # the voice note, with the words appearing as it plays
    art += '<path d="M548 28h26l-12 18z" fill="#1f7a4d"/><rect x="54" y="28" width="512" height="106" rx="18" fill="#1f7a4d"/><circle cx="92" cy="60" r="21" fill="#fff"/>'
    art += f'<path {shows(f"pl{r}", r, 3.4)} d="M86 50l16 10-16 10z" fill="#1f7a4d"/><g opacity="0" {shows(f"pa{r}", r, .1, 3.5)}><path d="M85 51h5v18h-5zM94 51h5v18h-5z" fill="#1f7a4d"/></g>'
    art += wave("#6fae8e") + f'<clipPath id="wv{r}"><rect {sweeps(f"wv{r}", r, .5, 3.5)} x="126" y="36" width="364" height="48"/></clipPath><g clip-path="url(#wv{r})">{wave("#fff")}</g>' + text("0:03", 546, 66, 18, "#d5eadf", weight=500, anchor="end")
    tw = width(say, size, font, 500)
    art += f'<clipPath id="tx{r}"><rect {sweeps(f"tx{r}", r, .6, 3.5)} x="74" y="90" width="{tw + 8:.0f}" height="42"/></clipPath><g clip-path="url(#tx{r})">{text(say, 76, 117, size, "#fff", font, 500)}</g>'
    # the build
    art += f'<g {shows(f"b{r}", r, 3.9)}><rect x="34" y="150" width="532" height="164" rx="18" fill="#fff"/><rect x="50" y="166" width="190" height="132" rx="10" fill="#e9e4d8"/>'
    art += f'<g {shows(f"st{r}", r, STEPS[0][1])}><rect x="50" y="166" width="190" height="132" rx="10" fill="#f0b24a"/><path d="M50 204V176a10 10 0 0 1 10-10H230a10 10 0 0 1 10 10V204' + "".join("a15.830 14 0 0 1-31.667 0" for _ in range(6)) + 'z" fill="#c8452d"/><rect x="66" y="230" width="62" height="42" rx="5" fill="#fff3d6"/><path d="M156 298v-54a8 8 0 0 1 8-8h44a8 8 0 0 1 8 8v54z" fill="#6b3a1c"/></g>'
    art += f'<g {shows(f"or{r}", r, STEPS[1][1])}><rect x="62" y="264" width="82" height="28" rx="14" fill="#1b1a17"/>{text("Order", 103, 284, 17, "#fff", weight=650, anchor="middle")}</g>'
    for i, (label, sec) in enumerate(STEPS):
        y = 180 + i * 31
        art += f'<g opacity="0" {shows(f"w{r}{i}", r, 3.9 if i == 0 else STEPS[i - 1][1], sec + .1)}><circle cx="270" cy="{y}" r="10" fill="none" stroke="#ddd6c6" stroke-width="3"/><path class="z" d="M270 {y - 10}a10 10 0 0 1 0 20a10 10 0 0 1 0-20" fill="none" stroke="#1f7a4d" stroke-width="3" stroke-dasharray="18 100"/></g>'
        art += text(label, 292, y + 7, 20.5, "#1b1a17", weight=550) + f'<g {shows(f"k{r}{i}", r, sec)}>{tick(270, y)}</g>'
    art += f'<g {shows(f"lv{r}", r, 7.6)}>{text(live, 260, 294, 21, "#1f7a4d", live_font, 650)}</g></g></g>'
lead("weave", "#f1ecdf", "#1b1a17", "#5c564a", "Weave", ["Send a WhatsApp, get back a real app", "or website. Built for grassroots India."], "askweave.xyz", art, css, "#f1ecdf")

# Trace: a line finding its way through the chapters
pts = [(50, 256), (133, 126), (216, 216), (299, 88), (382, 206), (465, 112), (552, 58)]
d = f"M{pts[0][0]} {pts[0][1]}" + "".join(f"C{(a[0] + b[0]) / 2} {a[1]} {(a[0] + b[0]) / 2} {b[1]} {b[0]} {b[1]}" for a, b in zip(pts, pts[1:]))
art = f'<path d="{d}" fill="none" stroke="#34343a" stroke-width="6"/><path class="t" pathLength="100" d="{d}" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
for i, (x, y) in enumerate(pts): art += f'<circle cx="{x}" cy="{y}" r="14" fill="#0a0a0b" stroke="#5a5a62" stroke-width="5"/><circle class="n" cx="{x}" cy="{y}" r="14" fill="#fff" style="animation-delay:{.3 + i * .42:.2f}s"/>'
lead("trace", "#0a0a0b", "#fff", "#b4b4bc", "Trace", ["Notes, past papers and an AI tutor that", "knows where you are. CBSE 11 and 12."], "asktrace.app", art,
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

# Slim tiles, the same width as a card
def link(name, label, icon, shown=390, size=None):
    """`shown` is the width on the page. `size` also writes that width into the file, for images the README leaves unsized."""
    w, h = round(600 * shown / 390, 2), 84
    b = f'<rect x="1" y="1" width="{w - 2:.2f}" height="{h - 2}" rx="21" fill="#0b0d12" stroke="#2b2f36" stroke-width="2"/><g transform="translate(30 22)">{icon}</g>'
    b += text(label, 88, 51, 25, "#fff", weight=600, track=-.01)
    b += f'<path d="M{w - 56:.1f} 51l18-18M{w - 51:.1f} 33h13v13" fill="none" stroke="#8d8a83" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>'
    out = svg(w, h, b, "", label, shown=shown)
    if size: out = out.replace("<svg ", f'<svg width="{size}" height="{size * (h + 30.77) / (w + 30.77):.2f}" ', 1)
    (OUT / f"link-{name}.svg").write_text(out)


mail = lambda bg, ink: f'<rect width="40" height="40" rx="9" fill="{bg}"/><path d="M9 12.500h22v15.500H9zM9.500 13l10.500 8.500L30.500 13" fill="none" stroke="{ink}" stroke-width="2.800" stroke-linecap="round" stroke-linejoin="round"/>'
link("linkedin", "LinkedIn", '<rect width="40" height="40" rx="9" fill="#0a66c2"/>' + text("in", 20, 31, 29, "#fff", weight=800, track=-.04, anchor="middle"))
for name, label, bg, ink in (("personal", "Personal", "#ffb547", "#14100a"), ("trace", "Trace", "#fff", "#111")):
    link(f"mail-{name}", label, mail(bg, ink), shown=185, size=205)
    link(f"mail-{name}-phone", f"{label} email", mail(bg, ink), size=410)  # full width, where two halves would not fit
