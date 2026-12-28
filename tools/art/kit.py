"""Ways to paint what the original has in one bit for each pixel.

A thing has layers: what is outside it is layer 0, the set pixels around it are 1, the holes in
those are 2, set pixels in a hole are 3, and so on. So a cassette is a shell (1), a label (2), a
window (3) and a tape (4), and each layer has a ramp of its own. The light is at the upper left.
"""
from common import CLEAR, PANEL_BACK, PANEL_TEXT, WORDS, ramp

R = {
    'white': ramp((2, 2, 3), (5, 5, 6), (7, 7, 7)), 'grey': ramp((1, 1, 1), (3, 3, 4), (6, 6, 7)),
    'steel': ramp((1, 1, 2), (3, 4, 5), (6, 7, 7)), 'ink': ramp((0, 0, 0), (1, 1, 1), (2, 2, 3)),
    'red': ramp((1, 0, 0), (5, 0, 0), (7, 4, 3)), 'brick': ramp((1, 0, 0), (4, 1, 1), (6, 3, 2)),
    'orange': ramp((2, 0, 0), (7, 3, 0), (7, 6, 2)), 'gold': ramp((2, 1, 0), (6, 4, 0), (7, 7, 3)),
    'yellow': ramp((3, 2, 0), (7, 6, 0), (7, 7, 5)), 'cream': ramp((3, 2, 1), (6, 5, 3), (7, 7, 6)),
    'green': ramp((0, 1, 0), (0, 4, 1), (4, 7, 3)), 'lime': ramp((0, 2, 0), (3, 6, 0), (7, 7, 3)),
    'moss': ramp((0, 1, 0), (1, 3, 1), (4, 6, 2)), 'teal': ramp((0, 1, 1), (0, 4, 4), (4, 7, 6)),
    'cyan': ramp((0, 1, 3), (1, 5, 7), (6, 7, 7)), 'blue': ramp((0, 0, 2), (1, 2, 6), (4, 6, 7)),
    'navy': ramp((0, 0, 1), (1, 1, 3), (3, 4, 6)), 'slate': ramp((0, 1, 2), (2, 3, 4), (4, 5, 6)),
    'purple': ramp((1, 0, 2), (4, 1, 5), (6, 4, 7)), 'plum': ramp((1, 0, 1), (3, 1, 3), (6, 3, 5)),
    'pink': ramp((3, 0, 1), (7, 3, 4), (7, 6, 6)), 'skin': ramp((3, 1, 0), (6, 3, 2), (7, 6, 5)),
    'wood': ramp((1, 0, 0), (4, 2, 1), (7, 5, 3)), 'dark wood': ramp((1, 0, 0), (3, 1, 0), (5, 3, 1)),
    'tan': ramp((2, 1, 0), (5, 3, 1), (7, 6, 4)), 'tape': ramp((2, 1, 0), (5, 3, 1), (7, 5, 3)),
    'screen': ramp((0, 1, 0), (0, 2, 1), (1, 4, 2)), 'glass': ramp((0, 1, 2), (1, 2, 4), (3, 5, 6)),
    'snow': ramp((3, 4, 6), (5, 6, 7), (7, 7, 7)),
}
GLOW = {'green': ((0, 1, 0), (0, 2, 0), (0, 3, 1)), 'warm': ((1, 1, -1), (2, 1, -1), (4, 3, -1)), 'red': ((1, 0, 0), (2, 0, 0), (3, 1, 1)),
        'purple': ((1, 0, 1), (2, 0, 2), (3, 1, 3))}
# What the program changes, in every picture: the letters over it, and the digits.
FIXED = {**{WORDS + i: c for i, c in enumerate(((7, 7, 7), (7, 7, 6), (7, 7, 4), (7, 6, 2), (7, 5, 1), (7, 4, 0), (6, 3, 0)))}, WORDS + 7: (0, 0, 0)}


def limit(v, low=0, high=7):
    return low if v < low else high if v > high else v


def noise(a, b):
    """0 to 15, always the same for the same place."""
    v = (a * 374761393 + b * 668265263) & 0xFFFFFFFF
    v = (v ^ v >> 13) * 1274126177 & 0xFFFFFFFF
    return (v ^ v >> 16) & 15


def layers(b, x0, y0, w, h):
    d, front, n = [[None] * w for _ in range(h)], [], 0
    edge = [(x, y) for y in range(h) for x in range(w) if x in (0, w - 1) or y in (0, h - 1)]
    now = [(x, y) for x, y in edge if not b[y0 + y][x0 + x]]
    while True:
        todo, front = list(now), []
        for x, y in todo:
            d[y][x] = n
        while todo:
            x, y = todo.pop()
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    u, v = x + dx, y + dy
                    if (dx or dy) and 0 <= u < w and 0 <= v < h and d[v][u] is None:
                        if b[y0 + v][x0 + u] == n % 2:
                            if n % 2 or not (dx and dy):
                                d[v][u] = n
                                todo.append((u, v))
                        elif not (dx and dy):
                            front.append((u, v))
        n += 1
        now = [(x, y) for x, y in front if d[y][x] is None]
        if n == 1:
            now += [(x, y) for x, y in edge if d[y][x] is None]
        if not now:
            break
    for r in d:
        for x, v in enumerate(r):
            if v is None:
                r[x] = 0
    return d


class Canvas:
    def __init__(self, bits, air):
        self.b, self.w, self.h = bits, len(bits[0]), len(bits)
        self.air = air
        self.out = [[air(x, y) for x in range(self.w)] for y in range(self.h)]

    def bit(self, x, y):
        return self.b[y][x] if 0 <= x < self.w and 0 <= y < self.h else 0

    def rect(self, x0, y0, w, h, f):
        """f(x, y, bit) for each pixel, from the corner. None leaves it."""
        for y in range(y0, min(y0 + h, self.h)):
            for x in range(x0, min(x0 + w, self.w)):
                v = f(x - x0, y - y0, self.b[y][x])
                if v is not None:
                    self.out[y][x] = v

    def thing(self, x0, y0, w, h, ramps, base=4, fall=2):
        """Paints by layers, in pixels. ramps: the ramp of layer 1, 2 ... None leaves a layer.
        fall: how many steps darker the foot is than the top."""
        w, h = min(w, self.w - x0), min(h, self.h - y0)
        d = layers(self.b, x0, y0, w, h)
        for y in range(h):
            for x in range(w):
                n = d[y][x]
                if not n:
                    continue
                r = ramps[min(n, len(ramps)) - 1]
                if r is None:
                    continue
                r = R[r] if isinstance(r, str) else r

                def same(u, v):
                    return d[v][u] == n if 0 <= u < w and 0 <= v < h else True
                s = base + 1 - (y * fall + h // 2) // h
                if n % 2 == 0:                      # a hole: in shadow at its upper left
                    s -= 1 + (not same(x, y - 1) or not same(x - 1, y))
                else:
                    s += (2 if not same(x, y - 1) else 1 if not same(x - 1, y) else 0) - (2 if not same(x, y + 1) else 1 if not same(x + 1, y) else 0)
                self.out[y0 + y][x0 + x] = r[limit(s, 1 if n % 2 else 0)]

    def cells(self, x, y, w, h, *a, **k):
        self.thing(8 * x, 8 * y, 8 * w, 8 * h, *a, **k)

    def shadow(self, x0, y0, w, h, by=1):
        """Darkens what is there."""
        for y in range(max(y0, 0), min(y0 + h, self.h)):
            for x in range(max(x0, 0), min(x0 + w, self.w)):
                v = self.out[y][x]
                if isinstance(v, tuple):
                    self.out[y][x] = tuple(max(0, c - by) for c in v)

    def light(self, cx, cy, radius, steps):
        """A glow around a lamp on the backdrop only: what it adds far away, nearer, and near."""
        for y in range(max(0, cy - radius), min(self.h, cy + radius + 1)):
            for x in range(max(0, cx - radius), min(self.w, cx + radius + 1)):
                d = ((x - cx) ** 2 + (y - cy) ** 2) / radius ** 2
                if d < 1 and self.out[y][x] == self.air(x, y) and not self.b[y][x]:
                    k = 2 if d < 0.15 else 1 if d < 0.45 else 0
                    self.out[y][x] = tuple(limit(v + c) for v, c in zip(self.out[y][x], steps[k]))


def brick(x, y, r, wide=16, high=8, shift=8):
    """A pixel of a wall."""
    row = y // high
    u, v = (x + row * shift) % wide, y % high
    if v == high - 1 or u == wide - 1:
        return r[1]
    s = 4 + (noise((x + row * shift) // wide, row) % 3 == 0) - (noise(row, (x + row * shift) // wide) % 5 == 0)
    if v == 0 or u == 0:
        s += 1
    elif v == high - 2 or u == wide - 2:
        s -= 1
    return r[limit(s)]


def tile(x, y, r):
    """A pixel of a wall of 8 x 8 tiles, with a lighter one here and there."""
    u, v = x & 7, y & 7
    if u == 7 or v == 7:
        return r[1]
    s = 4 + (noise(x >> 3, y >> 3) % 4 == 0)
    return r[limit(s + (u == 0 or v == 0) - (u == 6 or v == 6) + (u == 1 and v == 1))]


class RoomCanvas(Canvas):
    """A room, with its characters and attributes."""

    def __init__(self, bits, air, char, attr):
        super().__init__(bits, air)
        self.char, self.attr = char, attr

    def each(self, characters, f):
        """f(cell x, cell y, attribute) for each cell with one of the characters."""
        for y in range(self.h >> 3):
            for x in range(32):
                if self.char(x, y) in characters:
                    f(x, y, self.attr(x, y))

    def walls(self, characters, ramps, how=brick):
        """The wall keeps its outline. Its top and its left side have the light."""
        def one(cx, cy, attr):
            r = ramps[attr] if isinstance(ramps, dict) else ramps
            r = R[r] if isinstance(r, str) else r

            def wall(x, y):
                return not (0 <= x < 32 and 0 <= y < self.h >> 3) or self.char(x, y) in characters
            top, left, right, low = wall(cx, cy - 1), wall(cx - 1, cy), wall(cx + 1, cy), wall(cx, cy + 1)

            def f(x, y, b):
                c = how(8 * cx + x, 8 * cy + y, r)
                if not top and y < 2:
                    c = r[7 - y]
                elif not low and y == 7:
                    c = r[0]
                elif not left and x == 0:
                    c = r[6]
                elif not right and x == 7:
                    c = r[1]
                return c
            self.rect(8 * cx, 8 * cy, 8, 8, f)
        self.each(characters, one)

    def floors(self, characters, ramps):
        """A shelf with a ragged lower edge. The chequered top becomes a line to stand on."""
        def one(cx, cy, attr):
            r = ramps[attr] if isinstance(ramps, dict) else ramps
            r = R[r] if isinstance(r, str) else r
            self.rect(8 * cx, 8 * cy, 8, 8, lambda x, y, b: r[7 if y == 0 else 6 if y == 1 else limit(6 - y, 1)] if b or y < 2 else None)
            self.shadow(8 * cx, 8 * cy + 6, 8, 4)
        self.each(characters, one)

    def ropes(self, characters, r):
        """Tape that hangs down: a light and a dark side, and a twist in each cell."""
        r = R[r] if isinstance(r, str) else r
        self.each(characters, lambda cx, cy, a: self.rect(8 * cx, 8 * cy, 8, 8, lambda x, y, b: (r[6] if not self.bit(8 * cx + x - 1, 8 * cy + y) else r[3 + (y & 3 == 1)]) if b else None))

    def gone(self, characters):
        """What the sprites show is not in the room."""
        self.each(characters, lambda cx, cy, a: self.rect(8 * cx, 8 * cy, 8, 8, lambda x, y, b: self.air(8 * cx + x, 8 * cy + y)))


# --- things that are in more than one room ------------------------------------------------

def cassette(c, x, y, shell, h=2, w=3):
    c.cells(x, y, w, h, [shell, 'cream', 'grey', 'tape'])


def chair(c, x, y, cloth):
    """Back and seat of cloth, a leg of steel."""
    r, s = R[cloth], R['steel']

    def f(u, v, b):
        if v < 7:
            return r[limit(6 - v // 2 + (u < 8) - (0 if b else 2))] if b or (0 < v < 6 and 1 < u < 14 and c.bit(8 * x + u - 1, 8 * y + v) and c.bit(8 * x + u + 1, 8 * y + v)) else None
        if v < 9 or v > 12:
            return s[limit(6 - (u & 3 == 1) - (v > 20) - u // 8)] if b else None
        return r[limit(5 - (v - 9) + (0 if b else -1))] if b or (v in (10, 11) and 1 < u < 15 and c.bit(8 * x + u - 1, 8 * y + v)) else (s[3] if b else None)
    c.rect(8 * x, 8 * y, 17, 24, f)


def monitor(c, x, y, case, glow='screen'):
    """A tube with a glow, and a keyboard under it."""
    r, s = R[case], R[glow]

    def f(u, v, b):
        if v >= 12:
            return r[5 if v == 12 else 3 if b else 0] if b or 1 < u < 14 else None
        inside = 3 <= u <= 12 and 2 <= v <= 9
        if inside:
            k = 5 - (abs(u - 6) + abs(v - 4)) // 3
            return s[limit(k + 2 if b and (u + v) & 1 and v & 1 else k, 1)]
        return r[limit(6 - v // 3 - (u > 11))] if b else None
    c.rect(8 * x, 8 * y, 16, 16, f)


def cabinet(c, x, y, r, h=3):
    r = R[r]

    def f(u, v, b):
        d = (v - 3) % 5
        edge = u in (0, 1, 14, 15) or v < 2 or v > 8 * h - 3
        if edge:
            return r[2 if u > 13 else 6 if u < 1 or v < 1 else 5]
        if not b and 5 <= u <= 10:
            return R['ink'][2] if d in (0, 1, 2) and 6 <= u <= 9 else r[1]
        return r[limit(5 - d // 2 - (u > 11))] if b else r[1]
    c.rect(8 * x, 8 * y, 16, 8 * h, f)


def bin_(c, x, y, r):
    """A bin with paper in it."""
    p = R['white']
    c.rect(8 * x, 8 * y, 16, 16, lambda u, v, b: None if not b and v < 7 else
           (p[limit(7 - (u + v) % 3)] if v < 7 else R[r][limit(6 - (u - 2) // 3 - (v == 8) * 2)]) if b else (R[r][1] if 2 < u < 13 and v < 14 else None))
