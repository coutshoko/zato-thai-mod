# Thai mod: draw half-typed text correctly (made by tools/make_reveal.py)
#
# While text is typing, Ren'Py reveals each row as a plain rectangle. Thai marks
# reach outside their own letter and row, so marks of letters not typed yet
# showed early, and marks under a finished row were cut off. This replaces the
# rectangles with tiles that leave out untyped marks and keep typed ones whole.
# The layout and spacing of the text do not change.

init 999 python:
    import renpy.text.text as _thai_tt

    # ink box of each Thai glyph: left, right, top, bottom / font ascent
    _thai_ink = {3585: (0.031, 0.500, 0.549, 0.000), 3586: (0.011, 0.532, 0.549, -0.009), 3587: (0.011, 0.554, 0.549, -0.009), 3588: (0.028, 0.525, 0.549, 0.000), 3589: (0.028, 0.529, 0.549, 0.000), 3590: (0.011, 0.576, 0.549, -0.009), 3591: (0.012, 0.391, 0.549, 0.000), 3592: (0.018, 0.476, 0.549, -0.009), 3593: (0.022, 0.504, 0.549, -0.010), 3594: (0.011, 0.575, 0.572, -0.009), 3595: (0.011, 0.592, 0.572, -0.009), 3596: (0.031, 0.719, 0.549, -0.009), 3597: (0.031, 0.735, 0.549, -0.268), 3598: (0.012, 0.522, 0.549, -0.301), 3599: (0.012, 0.522, 0.549, -0.302), 3600: (-0.003, 0.493, 0.553, -0.296), 3601: (0.011, 0.653, 0.549, 0.000), 3602: (0.028, 0.761, 0.549, -0.009), 3603: (0.031, 0.787, 0.549, -0.009), 3604: (0.027, 0.515, 0.549, 0.000), 3605: (0.028, 0.529, 0.549, 0.000), 3606: (0.031, 0.501, 0.549, -0.009), 3607: (0.012, 0.576, 0.549, 0.000), 3608: (0.039, 0.494, 0.551, -0.009), 3609: (0.012, 0.566, 0.549, -0.009), 3610: (0.012, 0.551, 0.549, -0.009), 3611: (0.012, 0.566, 0.766, -0.009), 3612: (0.059, 0.549, 0.549, 0.000), 3613: (0.059, 0.549, 0.766, 0.000), 3614: (0.012, 0.632, 0.549, 0.000), 3615: (0.012, 0.632, 0.766, 0.000), 3616: (0.012, 0.531, 0.549, -0.009), 3617: (0.030, 0.530, 0.549, -0.009), 3618: (0.040, 0.491, 0.549, -0.009), 3619: (0.022, 0.442, 0.553, -0.009), 3620: (0.031, 0.501, 0.549, -0.234), 3621: (0.026, 0.503, 0.549, -0.009), 3622: (0.012, 0.522, 0.549, -0.234), 3623: (0.014, 0.441, 0.549, -0.009), 3624: (0.028, 0.550, 0.592, 0.000), 3625: (0.012, 0.679, 0.549, -0.009), 3626: (0.026, 0.532, 0.592, -0.009), 3627: (0.012, 0.551, 0.549, 0.000), 3628: (0.012, 0.679, 0.610, 0.000), 3629: (0.031, 0.504, 0.549, -0.009), 3630: (0.048, 0.522, 0.551, -0.009), 3631: (0.017, 0.478, 0.549, 0.000), 3632: (0.038, 0.478, 0.534, 0.011), 3633: (-0.375, 0.078, 0.868, 0.631), 3634: (0.014, 0.418, 0.549, 0.000), 3635: (-0.243, 0.418, 0.849, 0.000), 3636: (-0.513, -0.053, 0.853, 0.610), 3637: (-0.513, -0.053, 0.893, 0.610), 3638: (-0.513, -0.020, 0.904, 0.610), 3639: (-0.513, -0.053, 0.893, 0.610), 3640: (-0.269, -0.060, -0.056, -0.331), 3641: (-0.428, -0.060, -0.056, -0.328), 3642: (-0.190, -0.050, -0.056, -0.197), 3647: (0.064, 0.532, 0.720, -0.075), 3648: (0.067, 0.294, 0.539, -0.009), 3649: (0.067, 0.566, 0.539, -0.009), 3650: (-0.047, 0.366, 0.932, -0.009), 3651: (-0.061, 0.372, 0.941, -0.009), 3652: (-0.061, 0.394, 0.947, -0.009), 3653: (-0.178, 0.226, 0.549, -0.234), 3654: (0.068, 0.546, 0.549, -0.234), 3655: (-0.475, -0.081, 0.969, 0.632), 3656: (-0.174, -0.064, 0.846, 0.640), 3657: (-0.348, 0.034, 0.909, 0.640), 3658: (-0.452, 0.020, 0.894, 0.640), 3659: (-0.253, 0.014, 0.864, 0.640), 3660: (-0.301, 0.004, 0.920, 0.640), 3661: (-0.243, 0.002, 0.849, 0.617), 3662: (-0.296, -0.018, 0.954, 0.638), 3663: (0.056, 0.530, 0.463, -0.009), 63232: (-0.156, -0.060, 1.138, 0.943), 63233: (-0.367, -0.243, 0.846, 0.640), 63234: (-0.349, -0.243, 1.138, 0.943), 63235: (-0.302, 0.051, 1.196, 0.943), 63236: (-0.519, -0.124, 0.909, 0.640), 63237: (-0.473, -0.103, 1.196, 0.943), 63238: (-0.355, 0.091, 1.174, 0.943), 63239: (-0.567, -0.110, 0.894, 0.640), 63240: (-0.470, -0.020, 1.174, 0.943), 63241: (-0.239, 0.023, 1.163, 0.943), 63242: (-0.494, -0.199, 0.864, 0.640), 63243: (-0.480, -0.192, 1.163, 0.943), 63244: (-0.293, -0.005, 1.199, 0.943), 63245: (-0.458, -0.125, 0.920, 0.640), 63246: (-0.450, -0.127, 1.199, 0.943), 63247: (-0.501, -0.071, 0.868, 0.631), 63248: (-0.669, -0.201, 0.853, 0.610), 63249: (-0.669, -0.201, 0.893, 0.610), 63250: (-0.669, -0.167, 0.904, 0.610), 63251: (-0.669, -0.201, 0.893, 0.610), 63252: (-0.594, -0.193, 0.969, 0.632), 63253: (-0.492, -0.212, 0.849, 0.617), 63254: (-0.269, -0.060, -0.258, -0.503), 63255: (-0.411, -0.060, -0.258, -0.523), 63256: (-0.189, -0.049, -0.258, -0.413)}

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
