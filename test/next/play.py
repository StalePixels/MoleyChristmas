"""A game from the title through all six rooms to the ending, and the next game after it.
machine.py has the variables that it needs."""
import sys

import machine

# where show_t of src/game.h has its layer: two lists of 41 sprites, 20 uploads, their number
out = machine.run('play.lua', 50, LAYER=2 * 41 * 5 + 20 * 2 + 1)
lines = [x for x in out.splitlines() if x.startswith('play')]
print('\n'.join(lines) or out[-600:])
good = ['play: layer at the ending 42', 'play: rooms 0 1 2 3 4 5, score 0, then a new game with lives 5, high score 3000']
sys.exit(lines != good)
