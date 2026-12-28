"""What the paint programs and tools/art.py share: the original's pixels, and pictures with
the colours of the Next.

A canvas is a list of rows. A pixel is a colour (r, g, b), 0 to 7 each, or a number: an index
with a fixed meaning, or CLEAR.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(ROOT, 'tools', 'map'))
import orig                                                         # noqa: E402
from PIL import Image                                               # noqa: E402

CLEAR = 227
M = orig.mem
ROOMS = 6

# The indexes that the program knows: src/view/view.h has the same.
PANEL, PANEL_COUNT = 160, 16                    # the colours of the panel, in every room
PANEL_TEXT, PANEL_BACK, GAUGE = 176, 184, 185   # 8 rows of a digit, what is behind, 7 of the rim
STAGE = 200                                     # 4 for each of the 6 machines of room 1
LAMPS = 200                                     # 3 for each of the 7 lamps of the ending
WORDS = 248                                     # 7 for letters and 1 for their paper
FREE = [i for i in range(256) if not 160 <= i < 192 and not 200 <= i < 224 and i < 248 and i != CLEAR]


def character(base, c, y):
    return M[base + 8 * (c - 1) + y] if c else 0


def room_bits(n):
    """The original's room, 1 for a pixel that is set."""
    rows, base = (192, 0xF800) if n == 6 else (144, 0xD800)
    return [[character(base, M[0x6000 + 576 * n + (y >> 3) * 32 + (x >> 3)], y & 7) >> (7 - (x & 7)) & 1 for x in range(256)] for y in range(rows)]


def room_cell(n, column, row):
    return M[0x6000 + 576 * n + 32 * row + column]


def room_attr(n, column, row):
    return M[0x7080 + 576 * n + 32 * row + column]


def title_bits():
    at, out = 0xA864, [[0] * 256 for _ in range(192)]
    for cell in range(768):
        if M[0xA564 + cell] & 0x80:
            for y in range(8):
                for x in range(8):
                    out[(cell >> 5) * 8 + y][(cell & 31) * 8 + x] = M[at + y] >> (7 - x) & 1
            at += 8
    return out


def panel_bits():
    return [[M[0xB540 + ((y & 7) << 8) + ((y >> 3) << 5) + (x >> 3)] >> (7 - (x & 7)) & 1 for x in range(256)] for y in range(48)]


HEAD = open(os.path.join(ROOT, 'src', 'cast.h')).read()
RUNS = [(int(a, 16), int(b, 16)) for a, b in re.findall(r'\{ (0x\w+), (0x\w+) \}', HEAD)]
CAST = [a + k for a, n in RUNS for k in range(n)]           # the original's numbers
ITEM = int(re.search(r'C_ITEM\s+(\d+)', HEAD)[1])
DRAWN = int(re.search(r'C_DRAWN\s+(\d+)', HEAD)[1])
CHARACTERS = [(0xEC, 0, 0, 0), (0xED, 0, 0, 0), (0xEE, 0, 0, 0), (0xEF, 0, 0, 0), (0x55, 0x55, 0, 0),
              (0xF4, 0xF5, 0xF7, 0xF8), (0xF6, 0, 0xF9, 0), (0xF4, 0xF5, 0xF4, 0xF5), (0xF6, 0, 0xF6, 0)]
assert len(CAST) == ITEM and ITEM + len(CHARACTERS) == DRAWN


def cast_bits(n):
    """Pattern n of src/cast.h, 16 x 16."""
    if n < ITEM:
        a = 0xC000 + 32 * CAST[n]
        return [[(M[a + y] << 8 | M[a + 16 + y]) >> (15 - x) & 1 for x in range(16)] for y in range(16)]
    c = CHARACTERS[n - ITEM]
    return [[character(0xD800, c[(y >> 3) * 2 + (x >> 3)], y & 7) >> (7 - (x & 7)) & 1 for x in range(16)] for y in range(16)]


def spectrum(attr, ink):
    v = 7 if attr & 0x40 else 5
    c = attr & 7 if ink else attr >> 3 & 7
    rgb = (v * (c >> 1 & 1), v * (c >> 2), v * (c & 1))
    return (7, 1, 7) if rgb == (7, 0, 7) else rgb       # that one is transparent


def rgb(c):
    return tuple(v * 255 // 7 for v in c)


def ramp(*stops, n=8):
    """n colours from the first stop to the last one."""
    out = []
    for i in range(n):
        t = i * (len(stops) - 1) / (n - 1)
        k = min(int(t), len(stops) - 2)
        out.append(tuple(int(a + (b - a) * (t - k) + 0.5) for a, b in zip(stops[k], stops[k + 1])))
    return out


def save(name, rows, fixed, free=FREE):
    """art/NAME.png. `fixed` is {index: colour}. Each other colour gets a free index."""
    colours, index = dict(fixed), {}
    left = [i for i in free if i not in fixed]
    out = []
    for r in rows:
        for v in r:
            if isinstance(v, tuple):
                if v not in index:
                    assert left, '%s has too many colours' % name
                    index[v] = left.pop(0)
                    colours[index[v]] = v
                v = index[v]
            out.append(v)
    p = [0] * 768
    for i, c in colours.items():
        assert not (c[0] == 7 and c[1] == 0 and c[2] >= 6), (name, i, c)        # it does not show
        p[3 * i:3 * i + 3] = rgb(c)
    p[3 * CLEAR:3 * CLEAR + 3] = (255, 0, 255)
    im = Image.new('P', (len(rows[0]), len(rows)))
    im.putpalette(p)
    im.putdata(out)
    os.makedirs(os.path.join(ROOT, 'art'), exist_ok=True)
    im.save(os.path.join(ROOT, 'art', name + '.png'))
    return len(index)
