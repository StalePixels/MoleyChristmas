"""The pictures that the program makes in RAM against the PNGs in art/, and the original's bytes
against the tape. The program and tools/art.py find the original's pixels by different code.

    python test/next/pictures.py

machine.py has the variables that it needs. art/ needs the PNGs: tools/art.py png.
"""
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path[:0] = [HERE, os.path.join(HERE, '..', '..', 'tools', 'art')]
import machine                                                      # noqa: E402
from common import DRAWN, ROOT, Image, orig                         # noqa: E402

FIRST = 43


def main():
    with tempfile.TemporaryDirectory() as d:
        log = os.path.join(d, 'log')
        out = machine.run('pictures.lua', 30, LOG=log)
        if not os.path.exists(log):
            sys.exit('the game did not start\n' + out[-800:])
        ram = open(log, 'rb').read()

    def page(p, n, at=0):
        return ram[(p - FIRST) * 8192 + at:(p - FIRST) * 8192 + at + n]
    px = {n: bytes(Image.open(os.path.join(ROOT, 'art', n + '.png')).tobytes()) for n in ['room%d' % k for k in range(6)] + ['title', 'end', 'panel', 'cast']}
    bad = []

    def same(name, a, b):
        n = sum(x != y for x, y in zip(a, b)) + abs(len(a) - len(b))
        print('%-14s %s' % (name, 'the same' if not n else '%d of %d bytes differ' % (n, len(b))))
        if n:
            bad.append(name)
    for k in range(6):
        same('room %d' % k, page(48 + 5 * k, 36864), px['room%d' % k])
        same('  its panel', page(48 + 5 * k, 4096, 36864), px['panel'][:4096])
    same('panel', page(43, 8192), px['panel'][4096:])
    same('title', page(78, 184 * 256), px['title'][:184 * 256])     # the text goes by in the last rows
    same('ending', page(84, 49152), px['end'])
    cast = b''.join(px['cast'][((n >> 4) * 16 + y) * 256 + (n & 15) * 16:][:16] for n in range(DRAWN) for y in range(16))
    same('sprites', page(44, 256 * DRAWN), cast)
    same('original', page(90, 40960), bytes(orig.mem[0x6000:]))
    art = open(os.path.join(ROOT, 'data', 'art.bin'), 'rb').read(4096)
    same('colours', page(95, 4096), art)
    sys.exit(bool(bad))


if __name__ == '__main__':
    main()
