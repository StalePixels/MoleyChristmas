"""Looks in the NEX for anything of the original: python test/nothing.py [NEX]

It takes each run of 12 bytes at every 4th place of the tape that has at least 6 different
values, and each text of 8 letters. None may be in the NEX."""
import os
import re
import sys

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(TOP, 'tools', 'map'))
import orig                                                         # noqa: E402

nex = open((sys.argv + [os.path.join(TOP, 'build', 'release', 'MoleyChristmas.nex')])[1], 'rb').read()
there = {nex[i:i + 12] for i in range(len(nex) - 11)}
found = {}
for i in range(0, len(orig.data) - 12, 4):
    k = orig.data[i:i + 12]
    if len(set(k)) >= 6 and k in there:
        found[i] = k
texts = [t for t in re.findall(rb'[A-Za-z][A-Za-z ,.\']{7,}', bytes(orig.mem[0x8000:0xB000])) if t[:16] in nex]
for i, k in found.items():
    print('offset %d, address %04X: %s' % (i, i - 560 + 0x6000, k.hex(' ')))
for t in texts:
    print('text', t)
print('%d places and %d texts of the original are in the NEX' % (len(found), len(texts)))
sys.exit(bool(found or texts))
