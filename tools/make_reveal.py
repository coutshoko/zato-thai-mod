"""Writes game/thai_reveal_fix.rpy.  Run: python tools/make_reveal.py
The table holds each Thai glyph's ink box (left, right, top, bottom) as a fraction of the font ascent, y up."""
import sys,os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));os.makedirs('game',exist_ok=True)
from fontTools.ttLib import TTFont
from fontTools.pens.boundsPen import BoundsPen
tab={}
for fn in ('Regular','Bold'):
    f=TTFont('fonts/SarabunZATO-Bold.ttf' if fn=='Bold' else 'fonts/SarabunZATO-Regular.ttf');gs=f.getGlyphSet();A=f['hhea'].ascent
    for c,g in f.getBestCmap().items():
        if 0xE01<=c<=0xE4F or 0xF700<=c<=0xF7FF:
            p=BoundsPen(gs);gs[g].draw(p)
            if not p.bounds: continue
            l,b,r,t=[v/A for v in p.bounds];o=tab.get(c,(9,-9,-9,9));tab[c]=(min(o[0],l),max(o[1],r),max(o[2],t),min(o[3],b))
T='{'+', '.join('%d: (%.3f, %.3f, %.3f, %.3f)'%((c,)+v) for c,v in sorted(tab.items()))+'}'
open('game/thai_reveal_fix.rpy','w',encoding='utf-8',newline='\n').write('''# Thai mod: draw half-typed text correctly (made by tools/make_reveal.py)
#
# While text is typing, Ren'Py reveals each row as a plain rectangle. Thai marks
# reach outside their own letter and row, so marks of letters not typed yet
# showed early, and marks under a finished row were cut off. This replaces the
# rectangles with tiles that leave out untyped marks and keep typed ones whole.
# The layout and spacing of the text do not change.

init 999 python:
    import renpy.text.text as _thai_tt

    # ink box of each Thai glyph: left, right, top, bottom / font ascent
    _thai_ink = '''+T+'''

    def _thai_box(g):
        k = _thai_ink.get(g.character)
        if k is None:
            return None
        a = g.ascent
        return (g.x + k[0] * a, g.x + k[1] * a, g.y - k[2] * a, g.y - k[3] * a)

    def _thai_union(spans):
        rv = []
        for a, b in sorted(s for s in spans if s[1] > s[0]):
            if rv and a <= rv[-1][1]:
                rv[-1][1] = max(b, rv[-1][1])
            else:
                rv.append([a, b])
        return rv

    def _thai_minus(spans, holes):
        rv = []
        for a, b in spans:
            for c, d in holes:
                if d <= a or c >= b:
                    continue
                if c > a:
                    rv.append([a, c])
                a = max(a, d)
            if a < b:
                rv.append([a, b])
        return rv

    def _thai_edge(row, below, edge, st, shown, limit):
        # Tiles around the lower edge of a typed row.
        # Returns (up, down, spans above the edge, spans below the edge).
        low, bottom = [], edge
        for g in row.glyphs:
            if g.time > st:
                continue
            b = _thai_box(g)
            if b and b[3] > edge:
                low.append((int(b[0]) - 1, int(b[1]) + 2))
                bottom = max(bottom, int(b[3]) + 2)
        holes, up = [], edge
        for g in (below.glyphs if below else ()):
            if g.time <= st:
                continue
            b = _thai_box(g)
            if b and b[2] < edge:
                # wider on the right, because italics lean that way
                holes.append((int(b[0]) - 2, int(b[1] + .25 * g.ascent) + 2))
                up = min(up, int(b[2]) - 1)
        low = _thai_union(low)
        spans = _thai_union(_thai_minus([list(shown)], _thai_union(holes)) + low)
        return up, min(bottom, limit), spans, low

    def _thai_tiles(self, st):
        width, height = self.size
        lines = self.lines
        k = 0
        while k < len(lines) and lines[k].max_time <= st:
            k += 1
        if k == len(lines):
            return None

        split = self.line_overlap_split
        edge = lambda l: min(l.y + l.height + split, height)
        row = lines[k]
        below = lines[k + 1] if k + 1 < len(lines) else None

        # how far the current row is typed, stopping short of untyped marks
        done = [g for g in row.glyphs if g.time != -1 and g.time <= st]
        shown = [0, 0]
        if done:
            shown = [min(g.x for g in done), max(g.x + g.advance for g in done)]
            for g in row.glyphs:
                if g.time > st:
                    b = _thai_box(g)
                    if b and int(b[0]) < shown[1] and g.x + g.advance >= shown[1]:
                        shown[1] = max(int(b[0]), shown[0])

        tiles = []
        y = 0
        if k:
            e = edge(lines[k - 1])
            up, down, a, b = _thai_edge(lines[k - 1], row, e, st, (0, width), height)
            tiles.append((0, up, [[0, width]]))
            tiles.append((up, e, a))
            tiles.append((e, down, _thai_union(b + [shown])))
            y = down

        e = edge(row)
        up, down, a, b = _thai_edge(row, below, e, st, shown, height)
        up = max(up, y)
        tiles.append((y, up, _thai_union([shown])))
        tiles.append((up, e, a))
        tiles.append((e, down, b))

        first = row.glyphs[0] in done if done else False
        rv = []
        for y0, y1, spans in tiles:
            for x0, x1 in spans:
                x0 = max(x0, 0)
                x1 = min(x1, width)
                if x1 > x0 and y1 > y0:
                    rv.append(_thai_tt.Blit(x0, y0, x1 - x0, y1 - y0,
                        left=(x0 == 0 or (first and x0 == shown[0])), right=(x1 == width),
                        top=(y0 == 0), bottom=(y1 == height)))
        return rv

    def _thai_blits_typewriter(self, st):
        try:
            if self.lines and any(g.character in _thai_ink for l in self.lines for g in l.glyphs):
                rv = _thai_tiles(self, st)
                if rv is not None:
                    return rv
        except Exception:
            pass
        return _thai_orig_blits_typewriter(self, st)

    if not hasattr(_thai_tt.Layout, "_thai_patched"):
        _thai_orig_blits_typewriter = _thai_tt.Layout.blits_typewriter
        _thai_tt.Layout.blits_typewriter = _thai_blits_typewriter
        _thai_tt.Layout._thai_patched = True
''')
print(len(tab),'glyphs')
