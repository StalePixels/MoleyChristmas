"""How many frames a pass takes in each room: 2 at 50 Hz, and 2.4 at 60 Hz, which are 25 passes in
a second as in the original. No frame may wait for a picture. machine.py has the variables that it needs."""
import sys
from concurrent.futures import ThreadPoolExecutor

import machine

with ThreadPoolExecutor(2) as pool:
    outs = list(pool.map(lambda hz: machine.run('time.lua', 75, HZ=hz), (50, 60)))
bad = 0
for hz, out in zip((50, 60), outs):
    lines = [x for x in out.splitlines() if x.startswith('time room')]
    print('%d Hz\n  %s' % (hz, '\n  '.join(lines) or out[-600:]))
    bad |= len(lines) != 6 or any(abs(float(x.split()[3]) - hz / 25) > 0.03 or ', 0 frames' not in x for x in lines)
sys.exit(bad)
