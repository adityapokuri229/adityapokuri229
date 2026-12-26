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

# ---------- Terminal: opens Weave, then Trace, in one scrolling session ----------
W, TOPBAR, PIXEL, PITCH = 1200, 48, 22, 250  # PITCH is the height of one command and its output
H = TOPBAR + PITCH + 78
SIZE = 30; cw = width("0", SIZE, MONO); x0, px = 42, 42 + 4 * cw
FONT = {"W": "10001 10001 10001 10101 10101 10101 01010", "E": "11111 10000 10000 11110 10000 10000 11111", "A": "01110 10001 10001 11111 10001 10001 10001",
        "V": "10001 10001 10001 10001 10001 01010 00100", "T": "11111 00100 00100 00100 00100 00100 00100", "R": "11110 10001 10001 11110 10100 10010 10001", "C": "01111 10000 10000 10000 10000 10000 01111"}
SCREENS = [("open askweave.xyz", "WEAVE", [("say", "it on WhatsApp"), ("get", "a real app or site"), ("for", "grassroots India")], "#4fd08f"),
           ("open asktrace.app", "TRACE", [("read", "notes"), ("solve", "past papers"), ("ask", "an AI tutor"), ("for", "CBSE 11 and 12")], "#ffb547")]
# Each phase: the word is drawn, its facts print, a new prompt waits, the next command is typed, the screen scrolls.
FACTS, PROMPT, TYPE, KEY, PHASE = 1.3, 2.6, 5.2, .075, 7.2
LOOP = PHASE * len(SCREENS)
pc = lambda t: f"{t / LOOP * 100:.2f}%"
css = f".a{{animation-duration:{LOOP}s;animation-iteration-count:infinite;animation-timing-function:step-end}}.l,.e{{transform-box:fill-box;transform-origin:left}}.e{{transform-origin:right}}.k{{animation:k 1.06s step-end infinite}}@keyframes k{{50%{{opacity:0}}}}"
def frames(name, *steps):
    """steps: (seconds, css). Returns the attributes that attach the animation."""
    global css
    css += f"@keyframes {name}{{" + "".join(f"{pc(t)}{{{v}}}" for t, v in steps) + "}"
    return f'class="a" style="animation-name:{name}"'
def prompt(i, cmd, start, y):
    """A prompt that appears at `start` (None: already typed when the loop begins)."""
    typed = text(cmd, px, y, SIZE, "#fff", MONO)
    head = text("~", x0, y, SIZE, "#4fd08f", MONOB) + text("$", x0 + 2 * cw, y, SIZE, "#ffb547", MONOB)
    if start is None: return head + typed
    n, w, t0, t1 = len(cmd), len(cmd) * cw, start + TYPE - PROMPT, start + TYPE - PROMPT + len(cmd) * KEY
    clip = frames(f"y{i}", (0, "transform:scaleX(0)"), (t0, f"transform:scaleX(0);animation-timing-function:steps({n})"), (t1, "transform:scaleX(1)"), (LOOP, "transform:scaleX(1)")).replace('"a"', '"a l"')
    cur = frames(f"c{i}", (0, "transform:none"), (t0, f"transform:none;animation-timing-function:steps({n})"), (t1, f"transform:translateX({w:.1f}px)"), (LOOP, f"transform:translateX({w:.1f}px)"))
    return (f'<g {frames(f"p{i}", (0, "opacity:0"), (start, "opacity:1"))}>{head}<clipPath id="y{i}"><rect {clip} x="{px:.1f}" y="{y - 32}" width="{w + 1:.1f}" height="44"/></clipPath>'
            f'<g clip-path="url(#y{i})">{typed}</g><g {frames(f"h{i}", (0, "opacity:1"), (start + PHASE - PROMPT - .4, "opacity:0"))}><g {cur}><rect class="k" x="{px + 1:.1f}" y="{y - 25}" width="{cw - 2:.1f}" height="32" fill="#fff"/></g></g></g>')
def word(i, name, y, t, accent):
    cells = [(r, n * 6 + c) for n, ch in enumerate(name) for r, row in enumerate(FONT[ch].split()) for c, on in enumerate(row) if on == "1"]
    wide, p, out = (len(name) * 6 - 1) * PIXEL, PIXEL, ""
    if name == "WEAVE":  # threads cross over and under, and shoot in from alternate sides
        for r in range(7):
            s = t + .1 + r * .08
            a = frames(f"w{i}{r}", (0, "transform:scaleX(0)"), (s, "transform:scaleX(0);animation-timing-function:cubic-bezier(.3,0,.2,1)"), (s + .6, "transform:scaleX(1)"), (LOOP, "transform:scaleX(1)")).replace('"a"', '"a l"' if r % 2 == 0 else '"a e"')
            out += f'<clipPath id="w{i}{r}"><rect {a} x="{x0}" y="{y + r * p}" width="{wide}" height="{p}"/></clipPath><g clip-path="url(#w{i}{r})">'
            for rr, c in cells:
                if rr != r: continue
                x, yy = x0 + c * p, y + r * p
                over = (r + c) % 2 == 0
                out += f'<rect x="{x}" y="{yy + 2}" width="{p}" height="{p - 4}" fill="{accent}"/>' if over else f'<rect x="{x + 2}" y="{yy}" width="{p - 4}" height="{p}" fill="#f1ecdf"/>'
            out += "</g>"
        return out
    s, n = t + .1, len(name) * 6 - 1  # one bright line sweeps across and leaves the word behind it
    a = frames(f"w{i}", (0, "transform:scaleX(0)"), (s, f"transform:scaleX(0);animation-timing-function:steps({n})"), (s + 1.1, "transform:scaleX(1)"), (LOOP, "transform:scaleX(1)")).replace('"a"', '"a l"')
    b = frames(f"b{i}", (0, "opacity:0;transform:none"), (s, f"opacity:1;transform:none;animation-timing-function:steps({n})"), (s + 1.1, f"opacity:0;transform:translateX({wide}px)"), (LOOP, "opacity:0"))
    out = f'<clipPath id="w{i}"><rect {a} x="{x0}" y="{y}" width="{wide}" height="{7 * p}"/></clipPath><g clip-path="url(#w{i})">'
    out += "".join(f'<rect x="{x0 + c * p + 1}" y="{y + r * p + 1}" width="{p - 2}" height="{p - 2}" rx="4" fill="#fff"/>' for r, c in cells)
    return out + f'</g><g opacity="0"  {b}><rect x="{x0}" y="{y - 6}" width="8" height="{7 * p + 12}" rx="4" fill="{accent}"/></g>'
content = ""
for i, (cmd, name, facts, accent) in enumerate(SCREENS):
    base, t = TOPBAR + 50 + i * PITCH, i * PHASE
    content += prompt(i, cmd, None if i == 0 else t - PHASE + PROMPT, base) + word(i, name, base + 34, t, accent)
    top = base + 34 + 77 - (len(facts) - 1) * 21 + 10
    for n, (key, value) in enumerate(facts):
        content += f'<g {frames(f"f{i}{n}", (0, "opacity:0"), (t + FACTS + n * .22, "opacity:1"))}>' + text(key, 714, top + n * 42, SIZE, accent, MONO) + text(value, 714 + 6 * cw, top + n * 42, SIZE, "#e6e0d4", MONO) + "</g>"
# the last prompt retypes the first command, so the loop has no visible seam
content += prompt("z", SCREENS[0][0], LOOP - PHASE + PROMPT, TOPBAR + 50 + len(SCREENS) * PITCH)
moves = []
for i in range(len(SCREENS)):
    ease = "animation-timing-function:cubic-bezier(.4,0,.2,1)"
    moves += [((i + 1) * PHASE - .4, f"transform:translateY({-i * PITCH}px);{ease}"), ((i + 1) * PHASE, f"transform:translateY({-(i + 1) * PITCH}px)")]
scroll = frames("sc", (0, "transform:none"), *moves)
body = f'<defs><clipPath id="win"><rect y="{TOPBAR + 1}" width="{W}" height="{H - TOPBAR - 3}"/></clipPath></defs><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="17" fill="#0b0d12" stroke="#2b2f36" stroke-width="2"/><path d="M1 {TOPBAR}H{W - 1}" stroke="#2b2f36" stroke-width="2"/>'
body += "".join(f'<circle cx="{34 + i * 25}" cy="25" r="7" fill="#3a3f48"/>' for i in range(3)) + text("aditya@bengaluru", W / 2, 32, 19, "#8d8a83", MONO, anchor="middle")
body += f'<g clip-path="url(#win)"><g {scroll}>{content}</g></g>'
(OUT / "session.svg").write_text(svg(W, H, body, css, "Terminal that opens Weave, then Trace"))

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
    b += text(title, 34, 382, 60, ink, weight=750, track=-.035)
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
def link(name, label, icon):
    w, h = 600, 84
    b = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="21" fill="#0b0d12" stroke="#2b2f36" stroke-width="2"/><g transform="translate(30 22)">{icon}</g>'
    b += text(label, 88, 51, 25, "#fff", weight=600, track=-.01)
    b += '<path d="M544 51l18-18M549 33h13v13" fill="none" stroke="#8d8a83" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>'
    (OUT / f"link-{name}.svg").write_text(svg(w, h, b, "", label, shown=390))


link("linkedin", "LinkedIn", '<rect width="40" height="40" rx="9" fill="#0a66c2"/>' + text("in", 20, 31, 29, "#fff", weight=800, track=-.04, anchor="middle"))
link("donechime", "donechime, a chime for Claude Code", '<circle cx="20" cy="20" r="20" fill="#7a4bd6"/><path d="M11 20.500l6.500 6.500 12-13" fill="none" stroke="#fff" stroke-width="4.500" stroke-linecap="round" stroke-linejoin="round"/>')
