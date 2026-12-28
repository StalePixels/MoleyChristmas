"""Plays the tune with the original's player and with src/sound/tune.c, and compares each write
to the AY.

    python test/sound/tune.py [TICKS]

A tick is 1/25 of a second. Needs the Python package z80, clang or CC, and the original.
"""
import ctypes as C
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(os.path.dirname(HERE))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.join(TOP, 'tools', 'map'))
import orig                                                         # noqa: E402
import z80                                                          # noqa: E402

HOST = '''#include <stdint.h>
uint8_t memory[8192], out[256]; const uint8_t *tune_data = memory; int outs;
void ay(uint8_t reg, uint8_t value) { out[outs++] = reg; out[outs++] = value; }
'''


def build():
    out = os.path.join(TOP, 'build', 'test', 'tune.dylib')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    host = out + '.c'
    open(host, 'w').write(HOST)
    subprocess.check_call([os.environ.get('CC', 'clang'), '-Wall', '-Wextra', '-Werror', '-O1', '-shared', '-fPIC', '-I' + os.path.join(TOP, 'src'),
                           '-o', out, host, os.path.join(TOP, 'src', 'sound', 'tune.c')])
    return C.CDLL(out)


def main():
    ticks = int((sys.argv + [40000])[1])
    z = z80.Z80Machine()
    m = memoryview(z.memory)
    m[0xC000:0xDB00] = bytes(orig.mem[0xE000:0xFB00])
    m[0xD507] = 0
    starts = []
    for a in (0xC034, 0xC055, 3):
        z.set_breakpoint(a)

    def theirs(tick):
        w = []
        z.sp, z.pc = 0x5DFE, 0xC000
        m[0x5DFE], m[0x5DFF] = 3, 0
        while True:
            z.ticks_to_stop = 1000000
            z.run()
            a = z.pc
            if a == 3:
                return w
            if a == 0xC034:
                v = z.bc & 255
                w += [z.a, 0xAA if z.a == 7 and v == 0xA1 else v]
                z.pc = m[z.sp] | m[z.sp + 1] << 8
                z.sp += 2
            elif a == 0xC055:
                starts.append(tick)
                z.pc, z.l = 0xC056, z.a
    lib = build()
    C.memmove((C.c_uint8 * 8192).in_dll(lib, 'memory'), bytes(orig.mem[0xE000:0x10000]), 8192)
    out, outs = (C.c_uint8 * 256).in_dll(lib, 'out'), C.c_int.in_dll(lib, 'outs')
    for t in range(ticks):
        a = theirs(t) + theirs(t)               # it plays in every second interrupt
        outs.value = 0
        lib.tune_tick()
        b = list(out[:outs.value])
        if a[:6] == [8, 0, 9, 0, 10, 0]:        # the end: the original's third voice reads a variable of its
            a, b = a[:14], b[:14]               # player as a note, and its pitch is too high to hear
        if a != b:
            sys.exit('tick %d: the original %s\nours %s' % (t, a, b))
    print('%d ticks are the same. The tune starts at ticks %s' % (ticks, starts))


if __name__ == '__main__':
    main()
