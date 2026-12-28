"""Paints the sprites: art/cast.png. The original's pictures look to the left."""
import os
import sys

from common import CAST, CLEAR, DRAWN, ITEM, cast_bits, ramp, save
from kit import R, layers, limit

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import art                                                          # noqa: E402

FUR = ramp((1, 0, 0), (4, 2, 2), (7, 5, 4))
NOSE = R['pink']
EDGE = (0, 0, 0)


def paint(b, colour, hole=None, edge=True):
    """colour(x, y): the ramp of a set pixel. hole(x, y): of one inside, or None for the same
    ramp in shadow. A dark line goes around it."""
    d = layers(b, 0, 0, 16, 16)
    out = [[CLEAR] * 16 for _ in range(16)]

    def set_(x, y):
        return b[y][x] if 0 <= x < 16 and 0 <= y < 16 else 0
    for y in range(16):
        for x in range(16):
            if b[y][x]:
                r = colour(x, y)
                r = R[r] if isinstance(r, str) else r
                s = 5 - y // 6 + (2 if not set_(x, y - 1) else 1 if not set_(x - 1, y) else 0) - (2 if not set_(x, y + 1) else 1 if not set_(x + 1, y) else 0)
                out[y][x] = r[limit(s, 2)]
            elif d[y][x]:
                r = hole(x, y) if hole else None
                if r is None:
                    r = colour(x, y)
                    r = R[r] if isinstance(r, str) else r
                    out[y][x] = r[0]
                else:
                    r = R[r] if isinstance(r, str) else r
                    out[y][x] = r if isinstance(r, tuple) else r[limit(4 - y // 5)]
            elif edge and (set_(x - 1, y) or set_(x + 1, y) or set_(x, y - 1) or set_(x, y + 1)):
                out[y][x] = EDGE
    return out


def box(x, y, *boxes):
    return any(a <= x <= c and b <= y <= e for a, b, c, e in boxes)


# where the nose and the paws of Monty are
NOSES = {0x00: ((0, 1, 5, 5),), 0x01: ((0, 1, 5, 5),), 0x02: ((0, 1, 5, 5),), 0x06: ((3, 1, 7, 4),), 0x07: ((0, 2, 4, 5),), 0x08: ((11, 1, 15, 4),),
         0x09: ((3, 1, 7, 4),), 0x12: ((2, 2, 6, 5),), 0x13: ((2, 2, 6, 5),), 0x14: ((2, 2, 6, 5),), 0x37: ((6, 4, 9, 6),), 0x38: ((6, 4, 9, 6),), 0x39: ((6, 4, 9, 6),)}
PAWS = {0x12: ((12, 2, 15, 6), (4, 14, 15, 15)), 0x13: ((12, 1, 15, 6), (4, 14, 15, 15)), 0x14: ((12, 2, 15, 6), (4, 14, 15, 15)), 0x06: ((12, 13, 15, 15),), 0x07: ((11, 13, 15, 15),), 0x08: ((0, 12, 4, 15),),
        0x09: ((11, 14, 15, 15),)}


def monty(n, b):
    noses, paws = NOSES.get(n, ()), PAWS.get(n, ((0, 14, 15, 15),))
    return paint(b, lambda x, y: NOSE if box(x, y, *noses) or box(x, y, *paws) else FUR, lambda x, y: (0, 0, 1) if y > 6 else (1, 0, 0))


def bands(b, names):
    """A pile, 4 rows for each: a cover of its own for each one."""
    return paint(b, lambda x, y: names[(15 - y) // 4], lambda x, y: R['cream'][6])


def by_rows(b, rows, hole=None):
    """rows: (up to this part of its height, ramp)."""
    ys = [y for y in range(16) if any(b[y])]
    top, high = ys[0], ys[-1] - ys[0] + 1
    return paint(b, lambda x, y: next(r for t, r in rows if (y - top) / high < t), hole)


def wheels(b, body, *at):
    def near(x, y):
        return min((x - u) ** 2 + (y - v) ** 2 for u, v in at)
    return paint(b, lambda x, y: 'steel' if near(x, y) < 6 else 'grey' if near(x, y) < 40 and y > 8 else 'white' if y == 6 else body,
                 lambda x, y: R['ink'][1] if near(x, y) < 40 and y > 8 else 'glass')


def pattern(i):
    b = cast_bits(i)
    if i >= ITEM:
        return character(i - ITEM, b)
    n = CAST[i]
    if n <= 0x09 or 0x12 <= n <= 0x14 or 0x37 <= n <= 0x39:
        return monty(n, b)
    if n <= 0x11:               # the man who copies, in a suit
        return paint(b, lambda x, y: 'dark wood' if y < 2 else 'skin' if y < 5 or (y in (7, 8) and (x < 3 or x > 12)) else 'ink' if y > 14 else 'white' if n > 0x0D and x > 12 else 'blue', lambda x, y: R['navy'][1])
    if n == 0x15:
        return wheels(b, 'red', (5, 14))
    if n == 0x16:
        return wheels(b, 'red', (14, 14))
    if n == 0x17:
        return wheels(b, 'red', (-1, 14))
    if n <= 0x1A:
        return paint(b, lambda x, y: 'yellow' if y > 12 and x in (2, 3, 12, 13) else 'orange', lambda x, y: 'glass' if y < 8 else R['ink'][1])
    if n <= 0x1E:
        return paint(b, lambda x, y: 'cream', lambda x, y: R['blue'][4])
    if n == 0x20:
        return paint(b, lambda x, y: 'gold' if y < 4 or y > 11 or x < 3 or x > 12 else 'grey', lambda x, y: R['cream'][6] if 3 < y < 11 else R['ink'][1])
    if n <= 0x24:
        return bands(b, ('cyan', 'pink', 'gold', 'lime'))
    if n <= 0x28:
        return bands(b, ('red', 'blue', 'green', 'purple'))
    if n <= 0x2B:               # the machine that copies, with its arm
        return paint(b, lambda x, y: 'red' if y > 7 and (x < 5 or x > 12) and y < 12 else 'gold' if y in (8, 9) else 'steel', lambda x, y: R['ink'][2])
    if n <= 0x30:
        return by_rows(b, ((0.36, 'tan'), (0.5, 'lime'), (0.66, 'brick'), (1.1, 'tan')), lambda x, y: R['gold'][5] if y % 3 else R['red'][3])
    if n <= 0x33:
        return paint(b, lambda x, y: 'orange' if y < 6 else 'skin', lambda x, y: (2, 0, 1) if y > 9 else R['ink'][1])
    if n <= 0x36:
        return paint(b, lambda x, y: 'skin' if x < 5 and y < 6 or y > 12 else 'tan' if (x + y) & 1 else 'wood', lambda x, y: R['dark wood'][1])
    if n <= 0x3C:
        return paint(b, lambda x, y: 'lime' if x < 7 else 'green', lambda x, y: R['yellow'][5] if x < 6 and y < 6 else R['moss'][2])
    if n <= 0x3F:
        return paint(b, lambda x, y: 'yellow', lambda x, y: (0, 0, 0))
    if n <= 0x42:
        return paint(b, lambda x, y: 'orange' if y > 11 or (x < 5 and y < 6) else 'yellow', lambda x, y: (0, 0, 0) if y < 6 else R['orange'][3])
    if n <= 0x46:
        return paint(b, lambda x, y: 'pink' if n == 0x45 or y < 4 or y > 11 or x < 3 or x > 12 else 'grey', lambda x, y: R['cream'][6] if 3 < y < 11 else R['ink'][1])
    if n <= 0x4B:
        return paint(b, lambda x, y: 'teal' if y > 11 else 'skin' if n == 0x4B and y < 12 or y in (0, 1) else 'white', lambda x, y: R['blue'][5] if 5 <= x <= 10 and 3 <= y <= 9 and not 7 <= x <= 8 else R['ink'][0] if y < 12 else R['teal'][1])
    if n <= 0x4E:
        return paint(b, lambda x, y: 'white' if y < 8 and 3 < x < 12 and y > 3 else 'cyan', lambda x, y: R['blue'][3])
    if n <= 0x51:
        return paint(b, lambda x, y: 'ink' if y > 13 and (x < 4 or x > 11) else 'steel' if y in (10, 11) else 'teal', lambda x, y: 'glass' if y < 7 else R['ink'][1])
    if n <= 0x54:
        return paint(b, lambda x, y: 'white' if (x - 7.5) ** 2 + (y - 7.5) ** 2 < 22 else 'grey', lambda x, y: R['ink'][1])
    if n <= 0x57:               # the lady of the office
        return paint(b, lambda x, y: 'gold' if y < 3 or (x > 8 and y < 7) else 'skin' if y < 6 or y > 10 else 'purple', lambda x, y: R['ink'][1])
    if n <= 0x72:
        return paint(b, lambda x, y: 'gold' if (x - 7.5) ** 2 + (y - 7.5) ** 2 < 8 else 'steel', lambda x, y: R['ink'][1])
    if n <= 0x9F:               # the needle is what the original leaves black
        return [[CLEAR if b[y][x] else R['red'][5 if x and b[y][x - 1] or y and b[y - 1][x] else 4] for x in range(16)] for y in range(16)]
    return paint(b, lambda x, y: 'yellow' if (x * 3 + y * 5) % 7 < 3 else 'orange', lambda x, y: (3, 0, 0), edge=n < 0xB2)


def character(k, b):
    if k < 4:                   # what there is to take: steps 0 to 7 of the first of 4 slices
        def shade(x, y):
            up, left = y and b[y - 1][x], x and b[y][x - 1]
            return 7 if not up else 6 if not left else 5 if (x + y) < 8 else 4
        d = layers(b, 0, 0, 8, 8)
        out = [[(shade(x, y) if b[y][x] else 1 if d[y][x] else CLEAR) if x < 8 and y < 8 else CLEAR for x in range(16)] for y in range(16)]
        for y in range(9):
            for x in range(9):
                if out[y][x] == CLEAR and any(0 <= u < 8 and 0 <= v < 8 and b[v][u] for u, v in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
                    out[y][x] = 0
        return out
    if k == 4:
        return [[(R['steel'][7 if y == 0 else 4] if b[y][x] else CLEAR) for x in range(16)] for y in range(16)]
    right = (k & 1) == 0        # a press, 24 wide: a rod of steel, and a foot with stripes
    out = []
    for y in range(16):
        row = []
        for x in range(16):
            u = x + (16 if right else 0)
            foot = k < 7 and y > 8
            low, high = (1, 21) if foot else (3, 20)
            if not low <= u <= high or (k < 7 and y == 8):
                row.append(CLEAR if not (k < 7 and y == 8 and 1 <= u <= 21) else (0, 0, 0))
            elif foot:
                row.append((0, 0, 0) if u in (low, high) or y == 15 else R['yellow'][6 - (y - 9) // 2] if (u + y) % 8 < 4 else R['ink'][1])
            else:
                t = (u - low) / (high - low)
                row.append(R['steel'][limit(int(7 - abs(t - 0.3) * 9), 1)] if y % 8 else R['steel'][1])
        out.append(row)
    return out


if __name__ == '__main__':
    fixed = {}
    for k, r in enumerate((('gold'), ('cyan'), ('pink'), ('lime'))):
        for s, c in enumerate(R[r]):
            fixed[16 * k + s] = (0, 0, 0) if s == 0 else c if s != 7 else (7, 7, 6)
    n = save('cast', art.cast_sheet(pattern), fixed, [i for i in range(64, 256) if i != CLEAR])
    print('cast: %d colours' % n)
