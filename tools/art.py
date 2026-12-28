#!/usr/bin/env python3
"""The pictures of the program and their masks.

    python tools/art.py make        data/art.bin and gfx/palettes/cast.nxp, from art/*.png
    python tools/art.py png         art/*.png again, from those two
    python tools/art.py check       compares them

A mask is the index of each pixel XOR the original's pixel, 0x00 or 0xFF. So it needs the
original in original/. The PNGs have the original's shapes and are not in git. Needs Pillow.
The order in data/art.bin is that of src/front/front.c:

    colours     8 x 512 bytes: rooms 0 to 5, title, ending
    title       256 x 192
    ending      256 x 192
    rooms 0-5   256 x 144 each
    panel       256 x 48
    cast        a pattern of 16 x 16 for each number of src/cast.h
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'art'))
from common import CLEAR, DRAWN, ROOT, Image, cast_bits, panel_bits, room_bits, title_bits      # noqa: E402

FULL = ['room%d' % n for n in range(6)] + ['title', 'end']
ART, NXP = os.path.join(ROOT, 'data', 'art.bin'), os.path.join(ROOT, 'gfx', 'palettes', 'cast.nxp')


def path(name):
    return os.path.join(ROOT, 'art', name + '.png')


def cast_sheet(get):
    """The patterns in rows of 16."""
    rows = [[CLEAR] * 256 for _ in range((DRAWN + 15) // 16 * 16)]
    for n in range(DRAWN):
        for y, r in enumerate(get(n)):
            rows[(n >> 4) * 16 + y][(n & 15) * 16:(n & 15) * 16 + 16] = r
    return rows


def plains():
    yield 'title', title_bits()
    yield 'end', room_bits(6)
    for n in range(6):
        yield 'room%d' % n, room_bits(n)
    yield 'panel', panel_bits()


def nxp(im):
    p = im.getpalette() + [0] * 768
    out = bytearray()
    for i in range(256):
        r, g, b = (v * 7 // 255 for v in p[3 * i:3 * i + 3])
        out += bytes([r << 5 | g << 2 | b >> 1, b & 1])
    return bytes(out)


def make():
    ims = {n: Image.open(path(n)) for n in FULL + ['panel', 'cast']}
    out = bytearray(b''.join(nxp(ims[n]) for n in FULL))
    panel = nxp(ims['panel'])
    for n in range(6):          # the colours of the panel are in every room
        out[512 * n + 320:512 * n + 384] = panel[320:384]
        out[512 * n + 496:512 * n + 512] = panel[496:512]
    for name, bits in plains():
        px = list(ims[name].get_flattened_data())
        assert len(px) == 256 * len(bits), name
        out += bytes(v ^ (255 if b else 0) for v, b in zip(px, (b for r in bits for b in r)))
    px = ims['cast'].load()
    for n in range(DRAWN):
        b = cast_bits(n)
        out += bytes(px[(n & 15) * 16 + x, (n >> 4) * 16 + y] ^ (255 if b[y][x] else 0) for y in range(16) for x in range(16))
    return bytes(out), nxp(ims['cast'])


def png():
    data, cast = open(ART, 'rb').read(), open(NXP, 'rb').read()

    def one(name, w, px, colours):
        im = Image.new('P', (w, len(px) // w))
        p = []
        for i in range(256):
            a, b = colours[2 * i], colours[2 * i + 1]
            p += [v * 255 // 7 for v in (a >> 5, a >> 2 & 7, (a & 3) << 1 | b)]
        im.putpalette(p)
        im.putdata(px)
        os.makedirs(os.path.dirname(path(name)), exist_ok=True)
        im.save(path(name))
    at = 4096
    for name, bits in plains():
        n = 256 * len(bits)
        k = 512 * (FULL.index(name) if name in FULL else 0)
        one(name, 256, [v ^ (255 if b else 0) for v, b in zip(data[at:at + n], (b for r in bits for b in r))], data[k:k + 512])
        at += n

    def pattern(n):
        b, a = cast_bits(n), at + 256 * n
        return [[data[a + 16 * y + x] ^ (255 if b[y][x] else 0) for x in range(16)] for y in range(16)]
    one('cast', 256, [v for r in cast_sheet(pattern) for v in r], cast)


def main():
    what = sys.argv[1] if len(sys.argv) == 2 else ''
    if what == 'png':
        png()
        return
    if what not in ('make', 'check'):
        sys.exit(__doc__)
    art, cast = make()
    if what == 'make':
        for p, d in ((ART, art), (NXP, cast)):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p, 'wb').write(d)
        print('data/art.bin: %d bytes' % len(art))
    elif open(ART, 'rb').read() != art or open(NXP, 'rb').read() != cast:
        sys.exit('the masks are not those of the PNGs')
    else:
        print('the masks are those of the PNGs')


if __name__ == '__main__':
    main()
