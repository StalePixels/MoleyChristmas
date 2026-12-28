"""The speaker's routines against the original's: how many times each one writes to the speaker,
and how long it takes.

    python test/sound/speaker.py [FOLDER]

FOLDER is build/debug/tmp or build/release/tmp, where the program was linked."""
import os
import re
import sys

TOP = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(TOP, 'tools', 'map'))
import orig                                                         # noqa: E402
import z80                                                          # noqa: E402

folder = (sys.argv + [os.path.join(TOP, 'build', 'release', 'tmp')])[1]
at = {n: int(a, 16) for n, a in re.findall(r'^_(speaker_\w+)\s+= \$(\w+) ; addr', open(os.path.join(folder, 'MoleyChristmas.map')).read(), re.M)}
nex = open(os.path.join(folder, 'linked.nex'), 'rb').read()
# banks 5, 2, 0 come first in a NEX, when it has them
order, place = [b for b in (5, 2, 0) if nex[18 + b]], 512
bank = {b: nex[512 + 16384 * i:512 + 16384 * (i + 1)] for i, b in enumerate(order)}


def run(memory, pc, stack=()):
    z, writes = z80.Z80Machine(), []
    m = memoryview(z.memory)
    for a, d in memory:
        m[a:a + len(d)] = d
    z.set_output_callback(lambda a, v: writes.append(v))
    words = [3] + list(stack)
    z.sp = 0x7F00 - 2 * len(words)
    for i, w in enumerate(words):
        m[z.sp + 2 * i], m[z.sp + 2 * i + 1] = w & 255, w >> 8
    z.pc, z.e = pc, 0x10
    z.set_breakpoint(3)
    ticks = 0
    while z.pc != 3:
        z.ticks_to_stop = 1000
        z.run()
        ticks += 1000 - z.ticks_to_stop
    return len(writes), ticks


ours = [(0x8000, bank[2])] + ([(0xC000, bank[0])] if 0 in bank else [])
theirs = [(0x8100, bytes(orig.mem[0x8100:0xC000]))]


def tones(waits):
    n = [run(ours, at['speaker_tone'], [w | 5 << 8]) for w in waits]
    return sum(a for a, _ in n), sum(t for _, t in n)


crash = run(ours, at['speaker_crash'])
down = tones((3, 7, 15, 31, 63, 127))
table = [('a lost life', run(theirs, 0xA06B), down), ('something taken', run(theirs, 0xA033), tones((127, 31, 7, 1))),
         ('energy taken', run(theirs, 0xA086), run(ours, at['speaker_hiss'])), ('the parked car', run(theirs, 0xA04E), (crash[0] + down[0], crash[1] + down[1])),
         ('reels start', run(theirs, 0xA09C), tones((21,)))]
bad = 0
for name, a, b in table:
    off = b[1] / a[1] - 1
    print('%-16s original %6d writes, %7d T-states. Ours %6d writes, %7d T-states, %+.1f%%' % ((name,) + a + b + (100 * off,)))
    bad |= abs(off) > 0.03
sys.exit(bad)
