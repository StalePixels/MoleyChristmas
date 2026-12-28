# Tests

They need the original in `original/`, and Python with `z80` and `Pillow`.

| Test | What it checks | It also needs |
|---|---|---|
| `tools/map/check.py` | the map against the tape | |
| `tools/art.py check` | the masks against the PNGs | `art/`, from `tools/art.py png` |
| `test/rules/rules.py` | the rules against the original's own code, pass by pass, with random keys | a C compiler |
| `test/rules/time.sh` | how long a pass of the original takes, room by room | an emulator |
| `test/sound/tune.py` | the tune against the original's player, each write to the AY | a C compiler |
| `test/next/pictures.py` | the finished pictures in the RAM of the Next against the PNGs | an emulator |
| `test/next/lockstep.py` | the rules in the NEX against the same code on this computer | an emulator, a C compiler |
| `test/sound/speaker.py` | how often and how long the speaker sounds, against the original's code | a build |
| `test/nothing.py` | that no bytes and no text of the original are in the NEX | a build |
| `test/next/play.py` | a game from the title through all rooms to the ending, and the next game | an emulator |
| `test/next/time.py` | 25 passes in a second and no late picture, in each room, at 50 Hz and at 60 Hz | an emulator |
| `test/next/look.py` | nothing: it makes pictures to look at. With `DOWNLOAD=1` it starts with no tape on the card | an emulator |

Those with an emulator read these variables, and name one that is missing:

- `PINESY`: the program that runs MAME's `tbblue`
- `PINESY_HARNESS`: the folder of pinesy-harness, which makes the SD card
- `PINESY_HARNESS_IMAGES`: a folder for card images, outside the project
- `MOLEY_NEX`: the NEX to test. Without it, the release build
- `MOLEY_ROMS`: for `time.sh`, the folder of MAME's ROM sets

Each run makes a card of its own and deletes it.
