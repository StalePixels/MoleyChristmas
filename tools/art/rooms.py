"""Paints the six rooms: art/room0.png to art/room5.png."""
import sys

from common import STAGE, ramp, room_attr, room_bits, room_cell, save
from kit import FIXED, GLOW, R, RoomCanvas, bin_, brick, cabinet, cassette, chair, limit, monitor, noise, tile

ITEMS = (0xEC, 0xED, 0xEE, 0xEF)
ROPE = (0x08, 0x45)
SHELF = (0x18,)


def canvas(n, air):
    return RoomCanvas(room_bits(n), air, lambda x, y: room_cell(n, x, y), lambda x, y: room_attr(n, x, y))


# --- backdrops: dark, so that what is in front stands out -------------------------------------

def office_wall(x, y):
    """Dark panels under a dado rail, with a pattern of small trees for the season."""
    r = ramp((0, 0, 1), (1, 1, 2), (1, 1, 3), n=4)
    if y in (62, 63):
        return (2, 1, 1)
    u, v = x % 24, y % 24
    if v in (4, 5, 6, 7) and abs(u - 8) <= v - 4:
        return (0, 1, 1)
    return r[1] if (x // 8) & 1 else r[0]


def factory_wall(x, y):
    """Riveted sheets of steel."""
    u, v = x % 32, y % 36
    if u == 0 or v == 0:
        return (0, 0, 0)
    if u == 1 or v == 1:
        return (1, 1, 2)
    if (u in (4, 28)) and (v in (4, 32)):
        return (2, 2, 3)
    return (0, 0, 1) if y > 88 else (0, 1, 1)


def tube(x, y):
    """The inside of a picture tube: blue, lighter in the middle, black outside its frame."""
    if not (5 <= x <= 250 and 8 <= y <= 136) or (x in (5, 250) and (y < 12 or y > 132)):
        return (0, 0, 0)
    d = (((x - 128) / 128) ** 2 + ((y - 70) / 76) ** 2) * 3.2
    r = [(0, 1, 4), (0, 1, 3), (0, 0, 3), (0, 0, 2)]
    return r[limit(int(d), 0, 3)]


STARS = [(noise(n, 7) * 16 + noise(n, 3), noise(n, 5) * 3 + noise(n, 11) % 3) for n in range(60)]


def night(x, y):
    """Three levels of the same night, each with hills at its foot."""
    level, v = (0, y) if y < 28 else (1, y - 28) if y < 84 else (2, y - 84)
    high = (28, 56, 60)[level]
    hill = high - 9 - noise(x // 12 + 40 * level, 2) // 5 - (noise(x // 5, level) > 11)
    if v >= hill:
        return (0, 1, 1) if v == hill else (0, 0, 0) if v > hill + 3 else (0, 0, 1)
    if (x, v) in STARS and v < hill - 4:
        return (4, 4, 5)
    return ((0, 0, 1), (0, 0, 2), (1, 0, 2), (1, 0, 3))[limit(v * 4 // high, 0, 3)]


def magazine_wall(x, y):
    """Warm paper with stripes above, wood below."""
    if y < 64:
        return ((1, 0, 1), (1, 0, 2))[(x // 6) & 1]
    if y in (72, 73):
        return (2, 1, 1)
    return (0, 0, 0) if x % 20 == 0 else (1, 0, 0) if y > 112 else (1, 0, 1)


def street_ground(x, y):
    """A road in the snow, at night."""
    if y < 40:
        if (x, y) in STARS and y < 24:
            return (4, 4, 5)
        roof = 22 - (noise(x // 14, 9) % 4) * 3
        if roof <= y < 30:
            return (0, 0, 1) if not (x % 7 in (2, 3) and y % 6 in (2, 3) and noise(x // 7, y // 6) > 10) else (4, 3, 1)
        return ((0, 0, 1), (0, 0, 2), (1, 0, 2), (1, 0, 2))[y // 10]
    if y < 48:
        return (3, 4, 5) if noise(x // 3, y // 2) > 4 else (4, 5, 6)
    if y >= 136:
        return (3, 4, 5) if noise(x // 3, y // 2) > 5 else (4, 5, 6)
    if y in (50, 51, 72, 73, 94, 95, 114, 115) and noise(x // 9, y) > 3:         # tracks in the slush
        return (2, 2, 2)
    return (1, 1, 2)


# --- the rooms -------------------------------------------------------------------------------

def room0():
    c = canvas(0, office_wall)
    c.gone(ITEMS)
    c.walls((0x01,), {a: 'slate' if a & 7 in (1, 5) or a >> 3 & 7 in (1, 5) else 'brick' for a in range(128)})
    c.floors(SHELF, {a: 'moss' if a & 7 == 4 else 'cyan' if a & 7 == 5 else 'snow' for a in range(128)})
    c.ropes(ROPE, 'tape')
    c.rect(88, 32, 96, 8, lambda x, y, b: R['wood'][6 - y // 2 + (y == 0)] if y < 6 else R['ink'][1])
    cassette(c, 0, 1, 'gold', 1)
    cassette(c, 10, 0, 'gold')
    cassette(c, 28, 0, 'gold', 1, 4)
    cassette(c, 3, 9, 'gold')
    for x, y in ((14, 2), (17, 2), (20, 2), (18, 5)):
        monitor(c, x, y, 'grey')
    chair(c, 12, 4, 'cyan')
    chair(c, 15, 4, 'cyan')
    chair(c, 20, 4, 'gold')
    chair(c, 21, 14, 'red')
    c.cells(23, 2, 3, 2, ['gold', 'dark wood', 'yellow', 'ink'])
    cabinet(c, 23, 4, 'steel')
    cabinet(c, 25, 4, 'steel')
    # the picture of a car, in a frame
    c.rect(96, 80, 24, 16, lambda x, y, b: R['gold'][6 if y == 0 or x == 0 else 3] if x in (0, 23) or y in (0, 15) else
           (R['white'][7] if y < 7 and x > 10 else R['red'][6 - y // 4] if y < 13 else (1, 3, 1)) if b else ((2, 4, 6) if y < 8 else (3, 5, 7) if y < 11 else (1, 3, 1)))
    # two letters of green light
    for x, y in ((16, 9), (18, 10)):
        c.cells(x, y, 2, 2, ['lime', None], base=5, fall=3)
        c.light(8 * x + 8, 8 * y + 8, 14, GLOW['green'])
    c.cells(15, 12, 3, 5, ['wood', 'dark wood', 'gold', 'ink'], fall=2)
    bin_(c, 13, 15, 'steel')
    save('room0', c.out, FIXED)


def room1():
    c = canvas(1, factory_wall)
    c.gone(ITEMS)
    c.walls((0x01, 0x3F), {a: 'plum' if a & 7 == 3 or a >> 3 & 7 == 3 or a & 7 == 1 else 'moss' for a in range(128)})
    c.floors(SHELF, {a: 'red' if a & 7 == 2 else 'plum' if a & 7 == 3 else 'gold' if a & 7 == 6 else 'steel' for a in range(128)})
    c.ropes(ROPE, 'tape')
    c.cells(3, 0, 3, 2, ['steel', 'steel'])
    c.cells(22, 8, 3, 1, ['steel', 'steel'])
    chair(c, 7, 3, 'purple')
    for x, r in ((5, 'cyan'), (8, 'cyan'), (11, 'cyan'), (14, 'gold')):
        chair(c, x, 14, r)
    # the television, with a set of its own colours in front of the last stage
    c.cells(13, 2, 6, 4, ['wood', 'glass', 'gold', 'ink'], fall=2)
    c.rect(111, 22, 34, 18, lambda x, y, b: None if b else R['glass'][limit(4 - (abs(x - 12) + abs(y - 6)) // 6 + (x + y in (9, 10)) * 2, 0)])
    # bulbs that hang from the roof
    for x, r in ((21, 'red'), (23, 'purple'), (26, 'yellow')):
        c.cells(x, 1, 1, 1, [r, 'white'], base=5)
        c.cells(x, 0, 1, 1, ['steel', 'steel'])
        c.light(8 * x + 4, 12, 13, GLOW['warm' if r == 'yellow' else r])
    c.cells(24, 0, 1, 1, ['steel', 'steel'])
    # the six machines: 0 to 5 in the order of the signal
    c.cells(1, 13, 3, 4, ['teal', 'ink', 'steel', 'ink'])
    fixed = dict(FIXED)
    glow = [ramp((0, 1, 0), (1, 5, 2), n=4), ramp((2, 2, 2), (6, 6, 6), n=4), ramp((0, 2, 3), (2, 6, 7), n=4), ramp((2, 2, 2), (6, 6, 6), n=4),
            ramp((3, 2, 0), (7, 6, 1), n=4), ramp((2, 2, 2), (6, 6, 6), n=4)]
    for k, r in enumerate(glow):
        fixed.update({STAGE + 4 * k + i: v for i, v in enumerate(r)})

    def lamp(k, x, y, w, h, f):
        c.rect(x, y, w, h, lambda u, v, b: None if f(u, v, b) is None else STAGE + 4 * k + limit(f(u, v, b), 0, 3))
    lamp(0, 14, 108, 17, 11, lambda u, v, b: 3 - (abs(u - 6) + abs(v - 4)) // 5)
    for k, x, y in ((1, 3, 12), (1, 5, 10), (3, 10, 10), (3, 11, 10), (5, 12, 5), (5, 12, 7), (5, 12, 8)):
        lamp(k, 8 * x, 8 * y, 8, 8, lambda u, v, b: 3 - (v > 5) - (u & 1) if b else None)
    for k, x in ((2, 6), (4, 12)):
        lamp(k, 8 * x, 72, 32, 16, lambda u, v, b: 3 - v // 5 if b else None)
        # knobs and letters
        c.rect(8 * x, 72, 32, 16, lambda u, v, b: None if b or not c.bit(8 * x + 2, 72 + v) or u < 2 or u > 30 else R['ink'][3 if v > 9 and (u + v) & 1 else 1])
    # the belt is a sprite. Here is its frame
    c.rect(152, 40, 80, 8, lambda x, y, b: R['steel'][5] if y == 4 else R['steel'][2] if y == 5 else R['ink'][1] if y < 4 else (R['steel'][2] if x % 16 in (7, 8) else None))
    c.rect(152, 40, 80, 4, lambda x, y, b: R['ink'][1])
    save('room1', c.out, fixed)


def room2():
    c = canvas(2, tube)
    c.gone(ITEMS)
    c.walls((0x01, 0x73), 'plum', tile)
    c.floors(SHELF, 'gold')
    c.ropes(ROPE, 'tape')
    # the frame of the tube
    c.rect(0, 0, 256, 144, lambda x, y, b: R['steel'][5] if b and (x < 8 or x > 247 or y < 16 or y > 135) and not (88 <= x < 176 and y > 100) else None)
    cassette(c, 1, 3, 'gold')
    cassette(c, 11, 2, 'cyan')
    cassette(c, 15, 6, 'lime')
    cassette(c, 19, 4, 'pink')
    c.rect(96, 104, 40, 8, lambda x, y, b: R['green'][limit(6 - y, 1)] if b else R['green'][1] if y < 5 else None)
    c.rect(160, 96, 32, 8, lambda x, y, b: R['steel'][limit(7 - y, 1)] if b else R['steel'][1] if y < 5 else None)
    # where the two reels turn
    for x in (56, 184):
        c.rect(x, 56, 16, 16, lambda u, v, b: R['steel'][4] if u in (0, 15) or v in (0, 15) else R['gold'][5] if 6 <= u <= 9 and 6 <= v <= 9 else R['ink'][1 + ((u - 8) ** 2 + (v - 8) ** 2 < 36)])
    # the cassette that the tape runs into: its foot, with four holes
    c.rect(88, 120, 88, 24, lambda x, y, b: (R['orange'][limit(6 - y // 5 + (y < 6) - (x > 80) * 2, 1)] if b else R['ink'][1] if y > 15 and 6 < x < 80 else None))
    c.rect(176, 128, 72, 8, lambda x, y, b: R['ink'][1] if y < 4 else R['steel'][5] if y == 4 else R['steel'][2] if y == 5 else (R['steel'][2] if x % 16 in (7, 8) else None))
    save('room2', c.out, FIXED)


def sign(c, x, y, board, ink):
    """A board on two legs. Its picture is what is not set."""
    c.cells(x, y, 3, 2, [R['white'], R['white'], board, ink])
    c.cells(x, y + 2, 3, 1, ['steel', 'steel'])


def car(c, x, y, r):
    c.cells(x, y, 3, 3, [r, 'glass', r, 'ink'])
    c.rect(8 * x, 8 * y + 15, 24, 8, lambda u, v, b: R['ink'][2] if b and v > 1 and (u < 5 or u > 18) else R['yellow'][7] if v in (0, 1) and u in (5, 6, 17, 18) else None)


def room3():
    c = canvas(3, night)
    # a barrier of steel, with snow on it
    for y in (3, 10, 17):
        c.rect(0, 8 * y, 256, 8, lambda x, v, b: (R['snow'][7] if v == 0 else R['steel'][limit(5 - v // 2 + (v == 4), 1)]) if b else R['snow'][5] if v == 0 else R['ink'][1])
    for x, y, r in ((1, 0, 'blue'), (15, 0, 'blue'), (22, 0, 'blue'), (2, 7, 'orange')):
        sign(c, x, y, r, 'white')
        c.rect(8 * x + 8, 8 * y + 4, 8 * 1, 8, lambda u, v, b: None)
        k = R[r]
        c.rect(8 * x, 8 * y, 26, 16, lambda u, v, b: None if not (4 <= u <= 21 and 3 <= v <= 12) else (k[limit(5 - v // 5)] if b else R['white'][7]))
    c.cells(11, 0, 2, 3, ['lime', 'green'])
    c.light(98, 13, 14, GLOW['green'])
    for x, y in ((5, 1), (6, 8), (8, 8), (10, 8), (15, 8), (17, 8), (19, 8)):
        # stripes of orange and white
        c.rect(8 * x, 8 * y, 16, 16, lambda u, v, b: None if not b and not (3 < v < 13 and 1 < u < 14 and abs(u - 7.5) < v / 2.2) else R['snow'][limit(6 - (u > 8) * 2)] if (v in (5, 6, 9, 10)) else R['orange'][limit(5 - (u > 8) * 2 + (u < 6))])
    c.cells(23, 4, 3, 6, ['steel', 'steel'])
    c.cells(25, 5, 1, 1, ['yellow', 'yellow'], base=6)
    c.light(204, 45, 26, GLOW['warm'])
    car(c, 30, 7, 'green')
    for x, r in ((3, 'gold'), (7, 'blue'), (11, 'red'), (15, 'white')):
        car(c, x, 14, r)
    # the door of the magazine
    c.cells(29, 12, 3, 1, ['steel', 'yellow', 'ink'])
    c.cells(29, 13, 3, 4, ['red', 'dark wood', 'red', 'yellow'], fall=1)
    c.light(246, 100, 16, GLOW['warm'])
    # milk and the paper on the step
    c.cells(27, 16, 1, 1, ['white', 'steel'])
    c.cells(28, 16, 1, 1, ['cream', 'cream'])
    save('room3', c.out, FIXED)


def room4():
    c = canvas(4, magazine_wall)
    c.gone(ITEMS)
    c.walls((0x01, 0x73, 0x3F), 'teal', tile)
    c.floors(SHELF, {a: 'plum' if a & 7 == 3 else 'dark wood' for a in range(128)})
    c.ropes(ROPE, 'tape')
    # the stairs are piles of magazines: a cover, the pages, a cover
    names = ('red', 'blue', 'gold', 'green', 'purple', 'orange', 'teal', 'pink', 'cyan')
    for y in range(8, 17):
        r, w = R[names[y - 8]], R['cream']
        runs, x = [], 0
        while x < 96:                       # the longest line is the cover
            z = x
            while c.bit(z, 8 * y + 1):
                z += 1
            runs.append((z - x, x, z - 1))
            x = z + 1
        _, a, z = max(runs)
        c.rect(0, 8 * y, 96, 8, lambda x, v, b: None if not a <= x <= z else r[6] if v == 1 else r[3] if v == 6 else (r[5] if x < a + 3 else w[limit(6 - v // 2 - (x > z - 3) * 2)] if x < z else None) if 1 < v < 6 else r[1] if v == 7 else None)
        c.rect(0, 8 * y, 96, 8, lambda x, v, b: r[7] if v == 0 and a <= x <= z else None)
    # the pillar
    c.rect(80, 80, 8, 56, lambda x, y, b: R['cream'][limit(6 - abs(x - 2), 1)] if x < 7 else R['ink'][0])
    c.cells(25, 2, 3, 2, ['white', None], fall=1)
    c.rect(203, 19, 20, 12, lambda x, y, b: None if c.bit(203 + x, 19 + y) and (y < 1 or x > 17) else ((5, 5, 7) if y == 11 else (7, 7, 7) if (x, y) in ((4, 3), (13, 2), (9, 6), (16, 7), (3, 8)) else (0, 0, 2) if y < 6 else (0, 1, 3)))
    c.rect(200, 23, 24, 2, lambda x, y, b: R['white'][5] if b and 2 < x < 22 else None)
    c.cells(17, 6, 6, 2, ['wood', 'dark wood', 'wood', 'gold'])
    monitor(c, 12, 12, 'grey', 'glass')
    monitor(c, 15, 12, 'grey', 'glass')
    cabinet(c, 12, 14, 'gold')
    cabinet(c, 14, 14, 'green')
    cabinet(c, 16, 14, 'green')
    for x in (19, 25, 28):
        chair(c, x, 14, 'cyan')
    bin_(c, 22, 15, 'gold')
    save('room4', c.out, FIXED)


def room5():
    c = canvas(5, street_ground)
    s = R['steel']
    # the fence and its wall, with snow on them
    c.rect(0, 24, 200, 8, lambda x, y, b: (R['snow'][7] if y < 1 else s[5] if y < 4 else s[3]) if b else None)
    c.rect(0, 32, 200, 8, lambda x, y, b: R['snow'][7] if y == 0 else brick(x, y - 1, R['brick'], 8, 4, 4) if y < 7 else R['ink'][1])
    # kerbs
    c.rect(0, 40, 256, 8, lambda x, y, b: s[6] if y == 1 and x % 8 else s[3] if y == 2 and x % 8 else R['ink'][1] if y in (1, 2, 3) else None)
    c.rect(0, 128, 256, 8, lambda x, y, b: s[limit(6 - y // 2)] if b else R['ink'][1] if y < 7 else None)
    # the line in the middle of the road
    c.rect(0, 80, 256, 8, lambda x, y, b: (6, 6, 5) if b and y < 2 else (5, 5, 4) if b else None)
    # the lamp
    c.rect(32, 0, 9, 40, lambda x, y, b: (R['yellow'][7 - (y == 5)] if y < 6 else s[limit(6 - (x - 2), 2)]) if b else ((7, 7, 5) if y in (2, 3) and 1 < x < 7 else None))
    c.light(36, 3, 24, GLOW['warm'])
    # the shop
    c.rect(200, 0, 56, 40, lambda x, y, b: brick(x, y, R['brick']))
    c.rect(198, 0, 2, 40, lambda x, y, b: R['snow'][6 - 2 * x])
    c.rect(223, 0, 33, 10, lambda x, y, b: R['gold'][6 if x < 1 or y > 8 else 4] if x < 2 or y > 7 else (R['yellow'][7] if b else R['red'][1]))
    c.cells(26, 2, 2, 3, ['green', 'dark wood', 'green', 'gold'], fall=1)
    c.rect(212, 20, 8, 5, lambda x, y, b: (7, 6, 2) if (x + y) & 1 else (6, 4, 1))
    c.rect(232, 16, 24, 16, lambda x, y, b: R['white'][6 - y // 6] if x in (0, 1, 22, 23) or y in (0, 1, 5, 14, 15) else ((7, 6, 3) if y < 5 else (6, 5, 2) if (x // 4 + y // 4) & 1 else (5, 3, 1)))
    c.rect(200, 38, 56, 2, lambda x, y, b: R['snow'][6 - y] if not 8 <= x < 24 else None)
    # the back of the van
    c.rect(0, 88, 8, 48, lambda x, y, b: (R['gold'][limit(6 - y // 10 + (y < 2), 2)] if b else R['ink'][2]))
    c.rect(8, 88, 2, 40, lambda x, y, b: R['steel'][6 - 3 * x])
    c.rect(0, 118, 8, 20, lambda x, y, b: R['ink'][3 if b else 1] if (x + 1) ** 2 + (y - 10) ** 2 < 80 else None)
    save('room5', c.out, FIXED)


if __name__ == '__main__':
    for n in [int(v) for v in sys.argv[1:]] or range(6):
        globals()['room%d' % n]()
