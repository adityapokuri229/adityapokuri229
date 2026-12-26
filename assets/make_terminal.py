"""Draws the terminal at the top of the README. Edit SCRIPT, then run: python3 assets/make_terminal.py"""
from html import escape
from pathlib import Path

PROMPT = "~ $ "
SCRIPT = [
    ("cmd", "whoami"),
    ("out", "Aditya Pokuri, student builder in Bengaluru"),
    ("gap", ""),
    ("cmd", "ls projects/"),
    ("row", "yap", "hold two keys, talk, and it types what you meant"),
    ("row", "trace", "a study app for CBSE students"),
    ("row", "reelqueue", "schedules Reels and Shorts from a git repo"),
    ("row", "bengaluru", "the city's trees and buses, on maps"),
    ("gap", ""),
    ("cmd", "echo $NEXT"),
    ("out", "something small that does one job well"),
    ("end", ""),
]
THEMES = {
    "dark": dict(bg="#0d1117", bar="#161b22", line="#30363d", text="#e6edf3", dim="#9198a1", accent="#4ade80", name="#7dd3fc"),
    "light": dict(bg="#ffffff", bar="#f6f8fa", line="#d1d9e0", text="#1f2328", dim="#59636e", accent="#15803d", name="#0369a1"),
}
W, LEFT, SIZE, CHAR, LEADING, TOP = 840, 30, 17, 10.2, 29, 78


def text(x, y, value, cls):
    width = round(len(value) * CHAR, 1)
    return f'<text x="{x}" y="{y}" class="{cls}" textLength="{width}" xml:space="preserve">{escape(value)}</text>'


def draw(c):
    y, clock, body, css = TOP, 0.4, [], []
    for i, (kind, *parts) in enumerate(SCRIPT):
        if kind == "gap":
            y += LEADING // 2
            continue
        x = LEFT + len(PROMPT) * CHAR
        if kind in ("cmd", "end"):
            body.append(f'<g class="show" style="animation-delay:{clock:.2f}s">{text(LEFT, y, PROMPT, "accent")}</g>')
        if kind == "cmd":
            value, width = parts[0], len(parts[0]) * CHAR + 2
            seconds = len(value) * 0.06
            css.append(f"@keyframes t{i}{{from{{width:0}}to{{width:{width:.1f}px}}}}")
            body.append(
                f'<clipPath id="c{i}"><rect x="{x}" y="{y - 20}" height="28" width="{width:.1f}" '
                f'style="animation:t{i} {seconds:.2f}s steps({len(value)}) {clock + 0.3:.2f}s both"/></clipPath>'
                f'<g clip-path="url(#c{i})">{text(x, y, value, "text")}</g>')
            clock += 0.3 + seconds + 0.25
        elif kind == "end":
            body.append(f'<g class="show" style="animation-delay:{clock:.2f}s"><rect class="cursor" x="{x}" y="{y - 15}" width="10" height="19"/></g>')
        else:
            inner = text(LEFT, y, parts[0], "dim") if kind == "out" else (
                text(LEFT, y, parts[0], "name") + text(LEFT + 13 * CHAR, y, parts[1], "dim"))
            body.append(f'<g class="show" style="animation-delay:{clock:.2f}s">{inner}</g>')
            clock += 0.12
        y += LEADING
    h = y - LEADING + 32
    label = "Terminal: Aditya Pokuri, student builder in Bengaluru. Projects: yap, trace, reelqueue and bengaluru."
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {h}" role="img" aria-label="{label}">
<style>
text{{font:{SIZE}px ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,"Liberation Mono",monospace}}
.text{{fill:{c["text"]}}}.dim{{fill:{c["dim"]}}}.name{{fill:{c["name"]};font-weight:600}}.accent{{fill:{c["accent"]}}}
.cursor{{fill:{c["accent"]};animation:blink 1.1s step-end infinite}}
.show{{animation:show .01s linear both}}
@keyframes show{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes blink{{50%{{opacity:0}}}}
{"".join(css)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect x=".5" y=".5" width="{W - 1}" height="{h - 1}" rx="10" fill="{c["bg"]}" stroke="{c["line"]}"/>
<path d="M.5 40V10.5a10 10 0 0 1 10-10h{W - 21}a10 10 0 0 1 10 10V40z" fill="{c["bar"]}" stroke="{c["line"]}"/>
<g fill="{c["line"]}"><circle cx="24" cy="20.5" r="6"/><circle cx="44" cy="20.5" r="6"/><circle cx="64" cy="20.5" r="6"/></g>
{chr(10).join(body)}
</svg>
'''


for theme, colours in THEMES.items():
    Path(__file__).with_name(f"terminal-{theme}.svg").write_text(draw(colours), encoding="utf-8")
