"""Checks tools/map/map.json against the original, and decodes what it describes.

    python tools/map/check.py

It stops at an item outside the file or over another one, at a pointer that leads to no item,
at code that is in no item of code, and at a text or a tune that does not end where its item
does. Pictures and texts go to build/map/. Needs Pillow.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path[:0] = [HERE, os.path.join(os.path.dirname(HERE), 'art')]
import dis                                                          # noqa: E402
import orig                                                         # noqa: E402
from common import cast_bits, panel_bits, room_attr, room_bits, spectrum, rgb, title_bits, CAST, DRAWN    # noqa: E402
from PIL import Image                                               # noqa: E402

OUT = os.path.join(orig.ROOT, 'build', 'map')
M = orig.mem
FROM_JUMPS = [0x897B, 0x89E3, 0x8A58]           # a jump into 8 shifts, changed for each sprite


def word(a):
    return M[a] | M[a + 1] << 8


def fail(text, *a):
    sys.exit('map: ' + text % a)


def picture(name, bits, colour):
    im = Image.new('RGB', (len(bits[0]), len(bits)))
    im.putdata([rgb(colour(x, y, v)) for y, r in enumerate(bits) for x, v in enumerate(r)])
    im.resize((im.width * 2, im.height * 2), 0).save(os.path.join(OUT, name + '.png'))


def main():
    os.makedirs(OUT, exist_ok=True)
    items = json.load(open(os.path.join(HERE, 'map.json')))
    by, owner = {i['id']: i for i in items}, [None] * len(orig.data)
    if len(by) != len(items):
        fail('two items have the same id')
    for i in items:
        for p in i['pieces']:
            a, n = p['offset'], p['length']
            if a + n > len(owner):
                fail('%s is outside the file', i['id'])
            for k in range(a, a + n):
                if owner[k]:
                    fail('%s is over %s at %d', i['id'], owner[k]['id'], k)
                owner[k] = i
        if 'address' in i and orig.where(int(i['address'], 16)) != i['pieces'][0]['offset']:
            fail('%s is not at its address', i['id'])

    def at(address):
        o = orig.where(address)
        return owner[o] if o is not None else None
    # code: all that the entries reach is in an item of code
    entries = [orig.START, 0x81A0] + FROM_JUMPS
    for i in items:
        if i.get('to') == 'code':
            a = int(i['address'], 16)
            entries += [word(a + 2 * k) for k in range(i['count'])]
    entries += [0x9ECE]
    for e in entries:
        if not at(e) or at(e)['kind'] != 'code':
            fail('an entry leads to %04X, which is no code', e)
    code, _ = dis.follow(M, entries, lo=0x8100, hi=0xB000)
    for a, (n, _) in code.items():
        if at(a)['kind'] != 'code' or at(a + n - 1) is not at(a):
            fail('there is code at %04X, in %s', a, at(a)['id'])
    # rooms: each number of a map is a character of its set
    for i in items:
        a, n = (int(i['address'], 16), i['pieces'][0]['length']) if 'address' in i else (0, 0)
        if i['kind'] == 'map':
            top = max(M[a:a + n])
            if n != i['width'] * i['height'] or top > by[i['characters']]['count']:
                fail('%s has a character %02X', i['id'], top)
        elif i['kind'] in ('table',) and n != i['count'] * i['size']:
            fail('%s has the wrong length', i['id'])
        elif i['kind'] in ('characters', 'sprites') and n != i['count'] * (8 if i['kind'] == 'characters' else 32):
            fail('%s has the wrong length', i['id'])
        elif i['kind'] == 'text':
            t = bytes(M[a:a + n])
            if i.get('ends') == '0' and (t.find(0) != n - 1):
                fail('%s does not end where its item does', i['id'])
            if any(not 32 <= c < 127 for c in t.rstrip(b'\0')):
                fail('%s is no text', i['id'])
            open(os.path.join(OUT, i['id'].replace('/', '-') + '.txt'), 'wb').write(t.rstrip(b'\0'))
    if sum(v >> 7 for v in M[0xA564:0xA864]) != by['title/characters']['count']:
        fail('the title has another number of characters')
    # the tune: three rows of pairs, each with known commands to the start of the next
    a = 0xE75B
    starts = [a + 4, a + 4 + word(a), a + 4 + word(a + 2), 0xE75B + by['tune/song']['pieces'][0]['length']]
    for v in range(3):
        for p in range(starts[v], starts[v + 1] - 1, 2):
            if 0 < M[p] < 0x80 and M[p] not in (1, 2, 3, 9, 10, 11, 13, 15, 16, 17, 18, 19, 20, 25):
                fail('the tune has a command %d at %04X', M[p], p)
    # the pictures
    for n in range(7):
        picture('room%d' % n if n < 6 else 'end', room_bits(n), lambda x, y, v, n=n: spectrum(room_attr(n, x >> 3, y >> 3), v))
    picture('title', title_bits(), lambda x, y, v: spectrum(M[0xA564 + (y >> 3) * 32 + (x >> 3)] & 0x7F, v))
    picture('panel', panel_bits(), lambda x, y, v: spectrum(M[0xBD40 + (y >> 3) * 32 + (x >> 3)], v))
    sheet = [[0] * 256 for _ in range(128)]
    for n in range(DRAWN):
        for y, r in enumerate(cast_bits(n)):
            sheet[(n >> 4) * 16 + y][(n & 15) * 16:(n & 15) * 16 + 16] = r
    picture('cast', sheet, lambda x, y, v: (7, 7, 7) if v else (0, 0, 2))
    extra = [n for n in range(192) if n not in CAST and any(M[0xC000 + 32 * n:0xC020 + 32 * n])]
    print('%d items. Sprites in the file that the program leaves out: %s' % (len(items), ['%02X' % n for n in extra] or 'none'))
    a = 0
    while a < len(owner):
        b = a
        while b < len(owner) and (owner[b] is None) == (owner[a] is None):
            b += 1
        if owner[a] is None:
            print('in no item: %d to %d, address %04X' % (a, b - 1, a - 560 + 0x6000))
        a = b


if __name__ == '__main__':
    main()
