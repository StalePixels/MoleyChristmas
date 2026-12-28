"""The rules in the NEX against the same C code on this computer: the compiler for the Next
can have faults that a test on the computer does not see.

    python test/next/lockstep.py [PICTURES] [SEED ...]

machine.py has the variables that it needs. Runs of different seeds go side by side, 2 at a time.
"""
import ctypes as C
import os
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, '..', 'rules'), os.path.join(HERE, '..')]
sys.dont_write_bytecode = True
import machine                                                      # noqa: E402
import rules                                                        # noqa: E402
from state import State, u8                                         # noqa: E402

SIZE = C.sizeof(State)
ONE = 3 + 64 + SIZE


def play(seed, passes):
    with tempfile.TemporaryDirectory() as d:
        log = os.path.join(d, 'log')
        out = machine.run('lockstep.lua', 25 + passes // 22, LOG=log, PASSES=passes, SEED=seed, STATE=SIZE)
        data = open(log, 'rb').read() if os.path.exists(log) else b''
    return [data[i:i + ONE] for i in range(0, len(data) - ONE + 1, ONE)], out


def main():
    passes = int((sys.argv + [600])[1])
    seeds = [int(v) for v in sys.argv[2:]] or [1, 2, 3]
    lib = rules.build()
    st = State.in_dll(lib, 'st')
    C.memmove((u8 * 65536).in_dll(lib, 'memory'), bytes(rules.orig.mem), 65536)
    key, next_room = u8.in_dll(lib, 'key'), u8.in_dll(lib, 'next_room')
    r_at, r_list = C.c_uint32.in_dll(lib, 'r_at'), (u8 * 4096).in_dll(lib, 'r_list')
    cells = (u8 * 1024).in_dll(lib, 'cells')
    bad = 0
    with ThreadPoolExecutor(2) as pool:
        for seed, (steps, out) in zip(seeds, pool.map(lambda s: play(s, passes), seeds)):
            if len(steps) < 50:
                print('seed %d: the game did not play\n%s' % (seed, out[-600:]))
                bad += 1
                continue
            lib.rules_load()
            lib.rules_new()
            same, rooms, way = 0, set(), 0
            C.memmove(C.addressof(st), steps[0][67:], SIZE)
            for n in range(1, len(steps)):
                a, b = steps[n - 1], steps[n]
                if way and a[67:] == b[67:]:            # a picture of the lost life
                    continue
                before = bytes(st), bytes(cells), next_room.value
                for k in (b[1], a[1]):
                    C.memmove(C.addressof(st), before[0], SIZE)
                    C.memmove(cells, before[1], 1024)
                    next_room.value, key.value, r_at.value = before[2], k, 0
                    C.memmove(r_list, b[3:67], 64)
                    did = lib.rules_go_on() if way else lib.rules_pass()
                    if bytes(st) == b[67:]:
                        break
                rooms.add(st.room)
                if b[0]:                                # the test changed the state after the pass
                    C.memmove(C.addressof(st), b[67:], SIZE)
                elif bytes(st) != b[67:] or r_at.value != b[2]:
                    ours, theirs = bytes(st), b[67:]
                    names = sorted({[f for f, _ in State._fields_ if getattr(State, f).offset <= i][-1] for i in range(SIZE) if ours[i] != theirs[i]})
                    print('seed %d, picture %d, room %d: random numbers %d and %d, differ in %s' % (seed, n, st.room, r_at.value, b[2], names))
                    print('  computer', ours[:46].hex(' ', 4), '\n  Next    ', theirs[:46].hex(' ', 4))
                    bad += 1
                    break
                else:
                    same += 1
                way = did if did in (1, 2, 3) else 0
                if did == 4 or st.lives & 0x80:
                    break
            print('seed %d: %d passes are equal, rooms %s' % (seed, same, sorted(rooms)))
    sys.exit(bad != 0)


if __name__ == '__main__':
    main()
