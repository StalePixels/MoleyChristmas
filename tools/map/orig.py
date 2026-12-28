"""The memory of the original as its loader leaves it, from the tape file.

mem      64K, with the game's block at its address
where(a) the offset in the file of the byte at address a, or None
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAME = 'Moley Christmas.tap'
data = open(os.path.join(ROOT, 'original', NAME), 'rb').read()

FIRST, OFFSET, LENGTH = 0x6000, 560, 40960
START = 0x8100

mem = bytearray(65536)
mem[FIRST:FIRST + LENGTH] = data[OFFSET:OFFSET + LENGTH]


def where(a):
    return a - FIRST + OFFSET if FIRST <= a < FIRST + LENGTH else None
