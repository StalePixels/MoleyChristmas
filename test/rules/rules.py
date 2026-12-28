"""Plays the original's own code and src/rules/ side by side, with the same keys and the same
random numbers, and compares the whole state after each pass.

    python test/rules/rules.py [GAMES] [PASSES] [FIRST SEED]

A game goes to a new room or puts Monty in a new place at random times. Needs the Python
package z80, clang or CC, and the original in original/.
"""
import ctypes as C
import os
import random
import subprocess
import sys
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
TOP = os.path.dirname(os.path.dirname(HERE))
sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(TOP, 'tools', 'map'), os.path.join(TOP, 'test')]
import orig                                                         # noqa: E402
import z80                                                          # noqa: E402
from state import State, u8                                         # noqa: E402

FILES = ('state.c', 'pass.c', 'monty.c', 'rooms.c')
WAYS = {1: 'fainted', 2: 'burst', 3: 'run over', 4: 'won'}


def build():
    out = os.path.join(TOP, 'build', 'test', 'rules-%d.dylib' % os.getpid())
    os.makedirs(os.path.dirname(out), exist_ok=True)
    src = [os.path.join(TOP, 'src', 'rules', f) for f in FILES]
    subprocess.check_call([os.environ.get('CC', 'clang'), '-Wall', '-Wextra', '-Werror', '-O1', '-fno-common', '-shared', '-fPIC', '-fpack-struct',
                           '-I' + os.path.join(TOP, 'src'), '-o', out, os.path.join(HERE, 'host.c')] + src)
    lib = C.CDLL(out)
    os.remove(out)
    assert lib.state_size() == C.sizeof(State), (lib.state_size(), C.sizeof(State))
    return lib


# At a pile of room 2 that is not complete, the original can lose the life and then jump to its
# own variables at 0x9904. It gets the address that it has at the other dangers of the room.
LOST, ASTRAY, ROOM_2 = 0x9592, 0x9904, 0x9556
LOOP, OVER, END, KEYS, RANDOM, SOUND, ROOM, FAINT, HALF = 0x822B, 0x8292, 0x82DA, 0x915F, 0x9ECE, 0xA017, 0x859D, 0xA2D1, 0x9238
QUIET = (0x87C4, 0x8740, 0x876D, 0x878A, 0x9F68, 0x8709, 0x9F43)    # these only draw
HALTS = (0x822B, 0x95AD, 0x95BC, 0x9CEB)


class Theirs:
    """The original from the start of a game, with no hardware. frame() is one pass."""

    def __init__(self, r_list):
        self.z = z = z80.Z80Machine()
        self.m = m = memoryview(z.memory)
        m[:] = bytes(orig.mem)
        self.r, self.r_at, self.key, self.heard, self.how = r_list, 0, 0, [], 0
        for a in QUIET + HALTS + (OVER, END, KEYS, RANDOM, SOUND, ROOM, FAINT, LOST):
            z.set_breakpoint(a)
        z.sp, z.pc = 0x5E00, 0x81DC
        self.over = self.won = False
        self.run()

    def ret(self):
        z, m = self.z, self.m
        z.pc = m[z.sp] | m[z.sp + 1] << 8
        z.sp += 2

    def run(self):
        z, m = self.z, self.m
        self.heard, stops = [], 0
        while True:
            z.ticks_to_stop = 40000000
            z.run()
            a = z.pc
            if a == LOOP:
                return
            if a in HALTS:
                z.pc = a + 1
            elif a == RANDOM:
                z.a = self.r[self.r_at & 4095]
                self.r_at += 1
                self.ret()
            elif a == KEYS:
                z.a = self.key
                self.ret()
            elif a == SOUND:
                self.heard.append(z.a)
                self.ret()
            elif a == ROOM:
                z.pc = 0x85D9
            elif a == OVER:
                self.over = True
                return
            elif a == END:
                self.won = True
                return
            elif a == LOST:
                if z.hl == ASTRAY:
                    z.hl = ROOM_2
                z.sp = m[0x95E2] | m[0x95E3] << 8       # its first instruction
                z.pc = a + 4
            elif a in QUIET or a == FAINT:
                self.ret()
            else:                                   # the run ended by its ticks
                stops += 1
                assert stops < 20, 'the original hangs at %04x' % a

    def frame(self):
        self.z.pc = LOOP + 1
        self.run()

    def go(self, room):
        """Goes to a room, and does the rest of a pass there."""
        z, m = self.z, self.m
        z.sp -= 2
        m[z.sp], m[z.sp + 1] = 0x5E, 0x82
        m[0x95E2], m[0x95E3] = z.sp & 255, z.sp >> 8
        z.pc = m[0x926E + 2 * room] | m[0x926F + 2 * room] << 8
        self.run()


# name: address in the original
SAME = dict(room=0x8107, mode=0x811C, timer=0x811D, stick=0x811E, lives=0x810C, energy=0x810D, items_left=0x86F5, passes=0xA2A0,
            step_count=0x9124, step=0x9125, beat_count=0x9ECB, beat=0x9ECC, beat4=0x9ECD, slip_wait=0x9377, bounce=0x9E19, reels_go=0x94DE,
            press_wait=0x98FF, drop=0x97B4, reel=0x9904, tape_on=0x9905, bus_wait=0x9B1C, right_wait=0x9B1D, left_wait=0x9B1E,
            door_wait=0x9B1F, door=0x9B20, inside=0x9B21, copies_go=0x9C1A, copies_wait=0x9C1B, carrying=0x9DF2)
FLAGS = dict(climbing=0x810B, coming_down=0x811F, step_on=0x9126, beat_on=0x9ECA, press=0x98FE)
SIGNAL = (0x94DF, 0x94E0, 0x94E3, 0x94E1, 0x94E4, 0x94E2)


def differences(t, lib, st):
    m, out = t.m, []

    def cmp(name, a, b):
        if a != b:
            out.append('%s: original %s, ours %s' % (name, a, b))
    for n, a in SAME.items():
        cmp(n, m[a], getattr(st, n))
    for n, a in FLAGS.items():
        cmp(n, m[a] != 0, getattr(st, n) != 0)
    cmp('signal', [m[a] for a in SIGNAL], list(st.signal))
    cmp('press_row', m[0x9900] | m[0x9901] << 8, 0x6484 + 32 * st.press_row)
    if st.room == 2:
        cmp('drop_row', m[0x9902] | m[0x9903] << 8, 0x649B + 32 * st.drop_row)
    cmp('score', m[0x8113] | m[0x8114] << 8, st.score)
    for i in range(8):
        a, o = 0x8121 + 4 * i, st.things[i]
        cmp('thing %d' % i, [m[a], m[a + 1], m[a + 2], m[a + 3] >> 7], [o.x, o.y, o.picture, o.turned >> 7])
    for i in range(8):
        a, o = 0x86D5 + 4 * i, st.items[i]
        cmp('item %d' % i, (m[a], m[a + 1]) if m[a + 3] else None, (o.x, o.y) if o.on else None)
    if st.room == 5:
        cmp('cars', [bytes(m[0x9DDC + 4 * i + 1:0x9DDC + 4 * i + 4]).hex() for i in range(5)], [bytes(st.cars[i]).hex() for i in range(5)])
    cmp('random numbers', t.r_at, C.c_uint32.in_dll(lib, 'r_at').value)
    k = C.c_uint32.in_dll(lib, 'sounds').value
    cmp('sounds', t.heard, list((u8 * 64).in_dll(lib, 'heard'))[:k])
    return out


# Places that a room's own rules look at.
PLACES = {2: [(0x2E, 0x38), (0x20, 0x68), (0xCC, 0x68), (0xCC, 0x58), (0x5E, 0x70)], 3: [(0x40, 0x08), (0x98, 0x08), (0xD0, 0x08), (0x92, 0x78), (0xEA, 0x78), (0xE8, 0x40)],
          1: [(0x30, 0x40), (0x60, 0x40), (0xE8, 0x48)], 0: [(0xDC, 0x70)], 4: [(0xB8, 0x30)], 5: [(0x10, 0x70), (0xD0, 0x28)]}


def game(lib, seed, passes, seen):
    r = random.Random(seed)
    r_list = [r.randrange(128) for _ in range(4096)]
    st = State.in_dll(lib, 'st')
    C.memmove((u8 * 65536).in_dll(lib, 'memory'), bytes(orig.mem), 65536)
    C.memmove((u8 * 4096).in_dll(lib, 'r_list'), bytes(r_list), 4096)
    r_at, sounds = C.c_uint32.in_dll(lib, 'r_at'), C.c_uint32.in_dll(lib, 'sounds')
    key = u8.in_dll(lib, 'key')
    r_at.value = sounds.value = key.value = 0
    lib.rules_load()
    lib.rules_new()
    t = Theirs(r_list)
    held, k, log, way, last = 0, 0, [], 0, 9
    for p in range(passes):
        d = differences(t, lib, st)
        if d:
            return 'game %d, pass %d, room %d\n  %s\n  before: %s' % (seed, p, st.room, '\n  '.join(d), ' | '.join(log[-4:]))
        seen['modes'].add(st.mode)
        seen['rooms'].add(st.room)
        if st.room == last + 1:
            seen['ways'].add(st.room)
        last = st.room
        if not held:
            k = r.choice((0, 1, 2, 1, 2, 4, 8, 17, 18, 17, 18, 16, 9, 10, 5, 6, 8, r.randrange(32)))
            if k & 3 == 3 or k & 12 == 12:
                k = 0
            held = r.randrange(1, 30)
        held -= 1
        key.value = t.key = k
        if r.random() < (0.12 if seed % 4 == 3 else 0.01):
            x, y = r.choice(PLACES[st.room]) if r.random() < (0.95 if seed % 4 == 3 else 0.6) else (r.randrange(4, 236) & 0xFE, r.randrange(4, 120) & 0xFE)
            st.things[0].x, st.things[0].y = t.m[0x8121], t.m[0x8122] = x, y
            st.mode = st.timer = t.m[0x811C] = t.m[0x811D] = 0
        if r.random() < 0.01:
            for i in range(8):                      # as if he had taken all
                st.items[i].on = t.m[0x86D5 + 4 * i + 2] = t.m[0x86D5 + 4 * i + 3] = 0
            st.items_left = t.m[0x86F5] = 0
        if st.room == 2 and r.random() < 0.02:      # the copies are nearly done
            st.things[4].x, st.things[4].y, st.things[4].picture = t.m[0x8131], t.m[0x8132], t.m[0x8133] = 0xDC, 0x70, 0x24
            st.things[5].x, st.things[5].y, st.things[5].picture = t.m[0x8135], t.m[0x8136], t.m[0x8137] = 0xDC, 0x60, r.choice((0x21, 0x23, 0x24))
        if r.random() < (0.02 if seed & 1 else 0.001):
            st.lives = t.m[0x810C] = 5
            st.energy = t.m[0x810D] = 0x7F
        log.append('k %02x room %d mode %d t %d x %d y %d' % (k, st.room, st.mode, st.timer, st.things[0].x, st.things[0].y))
        sounds.value = 0
        if r.random() < 0.004:
            u8.in_dll(lib, 'next_room').value = n = r.randrange(6)
            last = 9
            t.go(n)
            way = lib.rules_go_on()
        else:
            t.frame()
            way = lib.rules_pass()
        if way:
            seen['ends'].add(WAYS[way])
        while way in (1, 2, 3):
            way = lib.rules_go_on()
        if t.won or way == 4 or t.over or st.lives & 0x80:
            if t.won != (way == 4) or t.over != bool(st.lives & 0x80 and way != 4):
                return 'game %d, pass %d: original won %s over %s, ours %d lives %02x' % (seed, p, t.won, t.over, way, st.lives)
            seen['over'] += 1
            seen['passes'] += p
            return ''
    seen['passes'] += passes
    return ''


def some(seeds, passes):
    lib, seen, bad = build(), dict(modes=set(), rooms=set(), ends=set(), ways=set(), over=0, passes=0), []
    for s in seeds:
        e = game(lib, s, passes, seen)
        if e:
            bad.append(e)
    return seen, bad


def main():
    a = [int(v) for v in sys.argv[1:]] + [None] * 3
    games, passes, first = a[0] or 60, a[1] or 3000, a[2] or 0
    seeds, n = range(first, first + games), 4
    with ProcessPoolExecutor(n) as pool:
        parts = list(pool.map(some, [seeds[i::n] for i in range(n)], [passes] * n))
    bad = [b for _, bs in parts for b in bs]
    for b in bad[:3]:
        print(b)
    all_ = {k: set().union(*(s[k] for s, _ in parts)) if isinstance(parts[0][0][k], set) else sum(s[k] for s, _ in parts) for k in parts[0][0]}
    print('%d games, %d differ. %d passes, modes %s, rooms %s, rooms won %s, ends %s, %d games ended' % (
        games, len(bad), all_['passes'], sorted(all_['modes']), sorted(all_['rooms']), sorted(all_['ways']), sorted(all_['ends']), all_['over']))
    sys.exit(bool(bad))


if __name__ == '__main__':
    main()
