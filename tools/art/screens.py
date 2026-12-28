"""Paints the panel, the title and the ending: art/panel.png, art/title.png, art/end.png."""
from common import GAUGE, LAMPS, M, PANEL, PANEL_BACK, PANEL_COUNT, PANEL_TEXT, WORDS, panel_bits, ramp, room_attr, room_bits, save, title_bits
from kit import FIXED, R, Canvas, limit, noise

LCD = ramp((7, 7, 5), (4, 7, 2), (1, 5, 1), n=8)
BACK = (0, 1, 0)


def chequered(c, x, y):
    """In an area of single pixels in turn, which stands for a half tone."""
    v = c.bit(x, y)
    near = [c.bit(x + u, y + w) for u, w in ((0, -1), (-1, 0), (0, 1), (1, 0))]
    return sum(k != v for k in near) >= 3


def panel():
    b = panel_bits()
    face, low, rim = (3, 0, 1), (2, 0, 0), [(7, 7, 3), (7, 5, 1), (5, 3, 0), (3, 1, 0)]
    fixed = {**FIXED, PANEL_BACK: BACK, **{PANEL_TEXT + i: v for i, v in enumerate(LCD)}, **{GAUGE + i: v for i, v in enumerate(ramp((1, 1, 2), (3, 4, 5), (6, 7, 7), n=7))}}
    c = Canvas(b, lambda x, y: (0, 0, 0))

    def plate(x0, y0, w, h, f):
        c.rect(x0, y0, w, h, lambda x, y, v: f(x, y, w - 1, h - 1))
    # the board, with a rim of gold
    plate(1, 0, 183, 47, lambda x, y, w, h: (0, 0, 0) if (x in (0, w)) and (y in (0, h)) else rim[0] if y == 0 or x == 0 else rim[2] if y == h or x == w else rim[1] if 1 in (x, y) else rim[3] if x == w - 1 or y == h - 1 else low if (x % 12 == 6 and y % 12 == 6) or x == 2 or y == 2 else face)
    # the two counts
    for x, w in ((6, 82), (102, 82 - 6)):
        plate(x, 7, w, 10, lambda u, v, a, h: rim[3] if v == 0 or u == 0 else rim[1] if v == h or u == a else PANEL_BACK)
        c.rect(x + 1, 8, w - 2, 8, lambda u, v, k, x=x: PANEL_TEXT + v if k and x + 1 + u < (56 if x < 50 else 144) and x + u > 6 and not (x > 50 and u < 2) else PANEL_BACK)
    # five places for lives, and one for what Monty has
    for n in range(5):
        plate(7 + 24 * n, 23, 18, 18, lambda x, y, w, h: rim[3] if y == 0 or x == 0 else rim[1] if y == h or x == w else (0, 0, 1) if y < 3 or x < 3 else (0, 0, 2))
    plate(149, 21, 22, 22, lambda x, y, w, h: rim[0] if y == 0 or x == 0 else rim[2] if y == h or x == w else rim[1] if y in (1, h - 1) or x in (1, w - 1) else (0, 0, 0) if y in (2, 3) or x in (2, 3) else (1, 1, 1))
    # the gauge: a rim of steel, a face of cream
    plate(191, 0, 64, 47, lambda x, y, w, h: (0, 0, 0) if x in (0, w) and y in (0, h) else GAUGE + 6 if y == 0 or x == 0 else GAUGE + 1 if y == h or x == w else GAUGE + (4 - y // 14))
    d = [[0] * 64 for _ in range(48)]
    for y in range(6, 33):
        xs = [x for x in range(192, 255) if b[y][x] and b[y][x - 1] and b[y][x + 1]]
        if xs:
            for x in range(min(xs) - 1, max(xs) + 2):
                d[y][x - 191] = 1
    cream = [(7, 7, 6), (7, 7, 5), (6, 6, 4)]

    def face_at(x, y):
        x, y = x - 191, y
        return 0 <= x < 64 and 0 <= y < 48 and d[y][x]
    for y in range(4, 34):
        for x in range(193, 254):
            if face_at(x, y):
                inside = 208 <= x < 240 and 16 <= y < 32
                mark = not b[y][x] and not inside and all(face_at(x + u, y + v) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)))
                c.out[y][x] = (0, 0, 0) if mark else cream[0 if y < 14 else 1 if y < 26 else 2]
            elif any(face_at(x + u, y + v) for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                c.out[y][x] = GAUGE
    c.rect(222, 31, 4, 2, lambda x, y, v: (2, 0, 0))
    plate(201, 34, 35, 9, lambda x, y, w, h: rim[3])
    c.rect(202, 35, 33, 7, lambda x, y, v: cream[1] if v else (0, 0, 0))
    print('panel: %d colours' % save('panel', c.out, fixed, list(range(PANEL, PANEL + PANEL_COUNT))))


def letters(c, attr, y0, y1, skip=lambda x, y: False):
    """Text: each row of a letter has its step, in a ramp for the colour that the original has."""
    ramps = {1: 'blue', 2: 'red', 3: 'pink', 4: 'lime', 5: 'cyan', 6: 'yellow', 7: 'white'}
    for y in range(y0, y1):
        for x in range(256):
            if c.b[y][x] and not skip(x, y):
                c.out[y][x] = R[ramps[attr(x >> 3, y >> 3) & 7]][7 - (y & 7) // 2]


def title():
    def sky(x, y):
        if y >= 184:
            return WORDS + 7
        return (0, 0, 1) if y < 176 else (0, 0, 0)
    c = Canvas(title_bits(), sky)

    def attr(x, y):
        return M[0xA564 + 32 * y + x] & 0x7F

    def logo(x, y):
        return y < 60 and 56 <= x < 210
    green, leaf = R['lime'], R['green']
    for y in range(60):
        for x in range(56, 210):
            a, v = attr(x >> 3, y >> 3), c.b[y][x]
            if chequered(c, x, y):
                k = leaf[limit(4 - y // 14, 1)]
            elif v:
                k = (green if a & 0x40 else leaf)[limit((7 if y < 32 else 6) - y % 32 // 7 + (not c.bit(x, y - 1)), 2)]
            else:
                k = None
            if k:
                c.out[y][x] = k
    letters(c, attr, 0, 184, logo)
    print('title: %d colours' % save('title', c.out, FIXED))


def end():
    b = room_bits(6)
    hills = [168 + (noise(x // 40, 4) % 5) - abs((x % 40) - 20) // 6 for x in range(256)]

    def sky(x, y):
        if 64 <= y < 72:
            return WORDS + 7
        if y >= hills[x]:
            return R['snow'][limit(6 - (y - hills[x]) // 5, 3)]
        if y > 74 and noise(x, y) == 15 and noise(y, x) == 7:
            return (6, 6, 7)
        return ((0, 0, 1), (0, 0, 1), (0, 0, 2), (0, 0, 2), (1, 0, 2), (1, 0, 3), (2, 1, 3))[y // 28]
    c = Canvas(b, sky)

    def attr(x, y):
        return room_attr(6, x, y)

    def picture(x, y):
        return y >= 72 or (x >= 184 and y < 48) or (x < 40 and y < 44 and attr(x >> 3, y >> 3) & 7 != 7) or (x < 40 and 22 < y < 44)
    letters(c, attr, 0, 64, picture)
    # the pudding: a leaf, cream, plums, a plate
    for y in range(8, 44):
        for x in range(0, 40):
            ink = attr(x >> 3, y >> 3) & 7
            paper = attr(x >> 3, y >> 3) >> 3 & 7
            v = ink if b[y][x] else paper
            if x > 26 and y < 15 or not v and not (y > 14 and b[y][x - 1] and b[y][min(x + 1, 255)]):
                continue
            c.out[y][x] = (R['green'][5 - (y - 8) // 3] if v == 4 else R['wood'][limit(5 - (x - 14) // 5 - (y - 20) // 7, 1)] if v == 2 else R['ink'][1] if v == 0
                           else R['white'][limit(7 - (y - 13) // 4 if y < 28 else 7 - (y - 28) // 4)])
    # the man in the hat: fur, skin, a coat
    for y in range(48):
        for x in range(184, 256):
            a = attr(x >> 3, y >> 3)
            v = (a & 7) if b[y][x] else (a >> 3 & 7)
            u = x - 184
            if v == 2:
                c.out[y][x] = R['red'][4 - (y > 36) - (u > 60)]
            elif v:
                skin = 34 <= u <= 62 and 6 <= y <= 38 and not (u < 36 and y < 9)
                c.out[y][x] = R['skin'][5 - (u > 57) - (y > 33) + (y < 14)] if skin else R['snow'][7 - (u > 58) - (y > 40)]
            elif b[y][x - 1] and any(c.bit(x + k, y) for k in range(1, 12)) and u > 2:
                c.out[y][x] = R['ink'][1]
            elif any(c.bit(x - k, y) for k in range(1, 6)) and any(c.bit(x + k, y) for k in range(1, 6)) and u > 26:
                c.out[y][x] = R['ink'][1]
    # the tree, and its lamps
    fixed, lamp = dict(FIXED), {(15, 14): 0, (15, 16): 1, (14, 17): 2, (15, 19): 3, (16, 19): 4, (14, 20): 5, (17, 21): 6}
    for k in range(7):
        fixed.update({LAMPS + 3 * k + i: v for i, v in enumerate(((5, 3, 0), (7, 6, 1), (7, 7, 5)))})
    for y in range(72, 192):
        for x in range(90, 170):
            a = attr(x >> 3, y >> 3)
            ink, paper = a & 7, a >> 3 & 7
            v = ink if b[y][x] else paper
            if (x >> 3, y >> 3) in lamp and v == 7:
                near = sum(b[y + j][x + i] == b[y][x] for i, j in ((0, -1), (-1, 0), (0, 1), (1, 0)))
                c.out[y][x] = LAMPS + 3 * lamp[x >> 3, y >> 3] + (0 if near < 3 else 2 if near == 4 and not (b[y - 1][x - 1] == b[y][x] == b[y + 1][x + 1]) else 1)
            elif v == 4:
                branch = (y * 2 + abs(x - 121)) % 14
                c.out[y][x] = R['green'][limit(5 - branch // 4 - (x > 124) - (x > 134) + (x < 112), 1)] if y < 180 else R['wood'][5 - (x > 124) * 2]
            elif v == 2:
                c.out[y][x] = R['red'][limit(6 - (x - 104) // 9, 2)]
            elif v == 0 and b[y][x - 1] | b[y][min(255, x + 1)] and a & 7 == 4 and y < 172 and any(c.bit(x - k, y) for k in range(1, 9)) and any(c.bit(x + k, y) for k in range(1, 9)):
                c.out[y][x] = R['gold'][5]
    print('end: %d colours' % save('end', c.out, fixed))


if __name__ == '__main__':
    panel()
    title()
    end()
