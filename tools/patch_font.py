"""Expose Sarabun's positional mark variants on PUA codepoints so Thai renders
correctly in engines without OpenType shaping (Ren'Py 8.0).
Writes the patched font + pua_map.json (name -> codepoint)."""
import json, sys
from fontTools.ttLib import TTFont
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen

src, dst, mapout = sys.argv[1:4]
f = TTFont(src)
gs = f.getGlyphSet()
order = f.getGlyphOrder()

def bounds(g):
    p = BoundsPen(gs); gs[g].draw(p); return p.bounds

TONES = ["0E48", "0E49", "0E4A", "0E4B", "0E4C"]
UPPER = ["0E31", "0E34", "0E35", "0E36", "0E37", "0E47", "0E4D"]
LOWER = ["0E38", "0E39", "0E3A"]

new = {}  # pua name -> (source glyph, dx)
for t in TONES:
    base, up, left = f"uni{t}", f"uni{t}.small", f"uni{t}.narrow"
    dx = bounds(left)[0] - bounds(base)[0]
    new[f"{t}.up"] = (up, 0)
    new[f"{t}.left"] = (left, 0)
    new[f"{t}.upleft"] = (up, dx)
for v in UPPER:
    new[f"{v}.left"] = (f"uni{v}.narrow", 0)
for l in LOWER:
    new[f"{l}.down"] = (f"uni{l}.small", 0)

glyf, hmtx = f["glyf"], f["hmtx"]
pua, cp = {}, 0xF700
for name, (srcg, dx) in new.items():
    gname = "pua_" + name.replace(".", "_")
    pen = TTGlyphPen(gs)
    gs[srcg].draw(TransformPen(pen, (1, 0, 0, 1, dx, 0)))
    g = pen.glyph()
    glyf[gname] = g
    g.recalcBounds(glyf)
    hmtx[gname] = (hmtx[srcg][0], getattr(g, "xMin", 0))
    for table in f["cmap"].tables:
        if table.isUnicode():
            table.cmap[cp] = gname
    pua[name] = cp
    cp += 1

f.setGlyphOrder(list(glyf.glyphOrder))
if "post" in f and hasattr(f["post"], "extraNames"):
    f["post"].formatType = 3.0  # drop glyph names table; avoids rebuild issues
# rename family so it never clashes with an installed Sarabun
for rec in f["name"].names:
    if rec.nameID in (1, 4, 16):
        rec.string = "Sarabun ZATO"
    elif rec.nameID == 6:
        rec.string = "SarabunZATO-Regular"
f.save(dst)
json.dump(pua, open(mapout, "w"), indent=1)
print(f"added {len(pua)} glyphs -> {dst}")
