# Text -> SVG path data, so README SVGs never depend on fonts GitHub can't load.
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

_cache = {}


def _load(path, wght):
    key = (path, wght)
    if key not in _cache:
        import os
        tt = TTFont(path)
        if "fvar" in tt:
            # static instance with overlaps removed: variable glyphs (k, x...) keep
            # overlapping contours that cancel out once drawn as one SVG path
            from fontTools.varLib.instancer import instantiateVariableFont, OverlapMode
            inst = path.rsplit(".", 1)[0] + ".w%d.ttf" % (wght or 400)
            if not os.path.exists(inst):
                instantiateVariableFont(tt, {"wght": wght or 400}, overlap=OverlapMode.REMOVE).save(inst)
            path = inst
            tt = TTFont(path)
        gs = tt.getGlyphSet()
        blob = hb.Blob.from_file_path(path)
        font = hb.Font(hb.Face(blob))
        _cache[key] = (tt, gs, font, tt["head"].unitsPerEm, tt.getGlyphOrder())
    return _cache[key]


def measure(text, path, size, wght=None, tracking=0.0):
    return text_path(text, path, size, 0, 0, wght=wght, tracking=tracking)[1]


def text_path(text, path, size, x, y, anchor="start", wght=None, tracking=0.0):
    """tracking in em. Returns (d, width)."""
    tt, gs, font, upem, order = _load(path, wght)
    buf = hb.Buffer(); buf.add_str(text); buf.guess_segment_properties()
    hb.shape(font, buf, {"kern": True, "liga": True})
    s = size / upem
    adv = [p.x_advance + tracking * upem for p in buf.glyph_positions]
    width = sum(adv) * s - tracking * size
    if anchor == "middle":
        x -= width / 2
    elif anchor == "end":
        x -= width
    pen = SVGPathPen(gs)
    cx = 0
    for info, pos, a in zip(buf.glyph_infos, buf.glyph_positions, adv):
        name = order[info.codepoint]
        tp = TransformPen(pen, (s, 0, 0, -s, x + (cx + pos.x_offset) * s, y - pos.y_offset * s))
        gs[name].draw(tp)
        cx += a
    d = pen.getCommands()
    # round to keep files small
    import re
    d = re.sub(r"-?\d+\.\d+", lambda m: ("%.1f" % float(m.group())).rstrip("0").rstrip("."), d)
    return d, width
