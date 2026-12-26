"""Shared drawing helpers. Text becomes outlines, so it looks the same on every device."""
import io
from functools import lru_cache
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

SANS = "/usr/share/fonts/adwaita-sans-fonts/AdwaitaSans-Regular.ttf"
MONO = "/usr/share/fonts/adwaita-mono-fonts/AdwaitaMono-Regular.ttf"
MONOB = "/usr/share/fonts/adwaita-mono-fonts/AdwaitaMono-Bold.ttf"


@lru_cache(None)
def face(path, weight=None):
    font = TTFont(path)
    if weight and "fvar" in font:
        axes = {a.axisTag: a.defaultValue for a in font["fvar"].axes}
        axes["wght"] = weight
        if "opsz" in axes:
            axes["opsz"] = 32 if weight >= 650 else 18
        font = instantiateVariableFont(font, axes)
    buf = io.BytesIO(); font.save(buf)
    shaped = hb.Font(hb.Face(buf.getvalue()))
    return font, shaped, font.getGlyphSet(), font["head"].unitsPerEm


def layout(s, size, path, weight, track):
    font, shaped, glyphs, upm = face(path, weight)
    b = hb.Buffer(); b.add_str(s); b.guess_segment_properties()
    hb.shape(shaped, b, {"kern": True, "liga": False, "calt": False})
    k, x, out = size / upm, 0, []
    for info, pos in zip(b.glyph_infos, b.glyph_positions):
        out.append((font.getGlyphName(info.codepoint), x + pos.x_offset * k))
        x += pos.x_advance * k + track * size
    return out, x - track * size, glyphs, k


def width(s, size, path=SANS, weight=400, track=0):
    return layout(s, size, path, weight, track)[1]


def text(s, x, y, size, fill, path=SANS, weight=400, track=0, anchor="start", extra=""):
    run, w, glyphs, k = layout(s, size, path, weight, track)
    x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
    pen = SVGPathPen(glyphs, ntos=lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
    for name, gx in run:
        glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, x + gx, y)))
    return f'<path d="{pen.getCommands()}" fill="{fill}" {extra}/>'


GAP = 20  # pixels between any two blocks on the page


def svg(w, h, body, css="", label="", shown=800):
    """`shown` is the drawing's width on the page. Half a gap of empty space goes on every side,
    so blocks placed edge to edge end up exactly GAP apart."""
    p = round(GAP / 2 * w / shown, 3)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-p} {-p} {w + 2 * p:.3f} {h + 2 * p:.3f}" role="img" aria-label="{label}">'
            f'<style>{css}@media(prefers-reduced-motion:reduce){{*{{animation-duration:.01s!important;animation-delay:0s!important;animation-iteration-count:1!important}}}}</style>{body}</svg>')


# The Weave logo is handwriting: six pen strokes, taken from askweave.xyz.
WEAVE_STROKES = [
    "M45 446 C 58 410, 72 383, 98 383 C 120 383, 130 400, 130 422 L 130 490 C 130 515, 145 531, 168 531 C 196 531, 220 515, 231 500",
    "M236 420 L 236 490 C 236 515, 252 531, 275 531 C 310 531, 341 492, 341 444 C 341 424, 332 402, 322 387",
    "M322 387 C 334 408, 360 452, 422 464 C 476 464, 515 448, 515 416 C 515 394, 498 381, 477 381 C 445 381, 424 410, 424 452 C 424 500, 450 531, 492 531 C 535 531, 571 496, 592 452 C 603 406, 626 383, 657 383 C 685 383, 706 398, 720 420",
    "M592 452 C 590 470, 596 505, 620 522 C 640 535, 690 535, 716 500",
    "M725 383 L 725 490 C 725 515, 740 531, 763 531 C 792 531, 806 495, 818 452 C 832 405, 848 383, 875 383 C 895 383, 905 400, 905 422 L 905 490 C 905 515, 920 531, 943 531 C 978 531, 1011 492, 1011 444 C 1011 424, 1002 402, 992 387",
    "M992 387 C 1004 408, 1030 452, 1092 464 C 1146 464, 1185 448, 1185 416 C 1185 394, 1168 381, 1147 381 C 1115 381, 1094 410, 1094 452 C 1094 500, 1120 531, 1162 531 C 1195 531, 1216 512, 1230 493",
]


def weave_logo(x, y, w, colour, attrs=lambda i: ""):
    """`y` is the top. `attrs(i)` can animate stroke i."""
    k = w / 1224
    return (f'<g transform="translate({x - 26 * k:.2f} {y - 364 * k:.2f}) scale({k:.4f})" fill="none" stroke="{colour}" stroke-width="27" stroke-linecap="round" stroke-linejoin="round">'
            + "".join(f'<path d="{d}" {attrs(i)}/>' for i, d in enumerate(WEAVE_STROKES)) + "</g>")


def trace_mark(x, baseline, cap, ink="#f4f4f5"):
    """The Trace mark, sized for letters `cap` tall. The T starts 1.77 * cap after x, as in the real logo."""
    k = cap / 74.5
    return (f'<g transform="translate({x - 11.25 * k:.2f} {baseline - 87.25 * k:.2f}) scale({4.1667 * k:.4f})" fill="none" stroke="{ink}" stroke-width="2.6" stroke-linecap="round">'
            '<path d="M4 5h16"/><path d="M12 5v7.500a5 5 0 0 0 5 5"/><circle cx="19.600" cy="17.500" r="2.300" fill="#d7ff3a" stroke="none"/></g>')
