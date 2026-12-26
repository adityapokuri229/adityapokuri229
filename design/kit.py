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
