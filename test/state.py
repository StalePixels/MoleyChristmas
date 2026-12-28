"""state_t of src/rules/rules.h, read from the header, for the tests."""
import ctypes as C
import os
import re

TOP = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
u8, u16 = C.c_uint8, C.c_uint16
HEAD = open(os.path.join(TOP, 'src', 'rules', 'rules.h')).read()
SIZES = {n: int(v) for n, v in re.findall(r'#define (\w+)\s+(\d+)\b', HEAD)}


def struct(name, known):
    body = re.search(r'typedef struct \{((?:(?!typedef).)*?)\} %s;' % name, HEAD, re.S).group(1)
    body = re.sub(r'/\*.*?\*/', '', body, flags=re.S)
    fields = []
    for kind, names in re.findall(r'(\w+) ([^;]+);', body):
        for n in names.split(','):
            m = re.match(r'\s*(\w+)(?:\[(\w+)\])?', n)
            t = known[kind]
            fields.append((m[1], t * SIZES.get(m[2], int(m[2]) if m[2].isdigit() else 0) if m[2] else t))
    return type(name, (C.Structure,), {'_pack_': 1, '_layout_': 'ms', '_fields_': fields})


KNOWN = {'uint8_t': u8, 'uint16_t': u16}
for _n in ('thing_t', 'item_t', 'car_t', 'state_t'):
    KNOWN[_n] = struct(_n, KNOWN)
State = KNOWN['state_t']
