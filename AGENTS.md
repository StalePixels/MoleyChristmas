# MoleyChristmas

A NEX program for the ZX Spectrum Next, written in C for z88dk with zsdcc. It uses
the framework at `lib/gitinit2gameshit` (the `sp_` functions).

## Where to read

- The framework's `README.md`, then `docs/tools.md` and `docs/getting-started.md`.
- One doc per library folder in the framework's `docs/`. Read a folder's doc
  before you call its functions: it gives each function's arguments, the MMU
  slots and registers it changes, the library functions it calls, and where it
  may be linked.

## How this project is built

- `Makefile` is the hand-written build. It includes `banks.mk`.
- `banks.mk` belongs to `sp.py`. Do not edit it; run `sp.py` to change it.
- `src/main.lst` lists the files compiled into main memory. Each bank has
  `src/<bank>/<bank>.lst`. Paths in a `.lst` are relative to the `.lst`.
  A line `@path.lst` takes in another list; `sp.py lib add` writes one for a
  library function with a list of its own (the framework's docs/tools.md).
- `make` builds `build/debug/MoleyChristmas.nex`. `make release` builds `build/release/MoleyChristmas.nex`,
  with zsdcc's slower, deeper register allocator search. Each type builds only
  what changed in its own folder: change type without `make clean`.

## Use sp.py, not hand edits

`sp.py` is `lib/gitinit2gameshit/tools/sp.py`. Run it from this directory.

- `sp.py bank add NAME NUMBER` makes a 16K bank and adds it to `banks.mk`.
  `sp.py bank add NAME PAGE --page` makes an 8K page instead.
- `sp.py bank list` shows main memory and the banks, with their files.
- `sp.py lib add FUNCTION BANK` adds a library function, and every library
  function it calls, to a list. `BANK` is a bank name, a bank number, a page
  name, or `main`. Read its warnings: they quote the doc rules about where the
  function may be linked.
- `sp.py core set VERSION` states the core version the project requires, for
  example 3.03.03. A framework folder that needs a newer core stops the build.
- `sp.py check` compiles every framework file.
- `sp.py size` lists the bytes that each bank and page uses and has free, after
  a build. With a bank or page name, or `main`, it lists what is in it.
- `sp.py trk compile SONG.spm --out FILE` compiles a song for the music player,
  the framework's `tracker` folder (`docs/tracker.md`).

Your own `.c` files go in the `.lst` of the bank, or of main memory, where they
belong. Code in a bank runs at 0xC000; call it from main memory with `sp_far16`
or `sp_far16_ptr`. Code in a page runs at 0xC000 too; call it with `sp_far8` or
`sp_far8_ptr` (see the framework's `docs/mem.md`).

## The original game

The program reads its graphics and data from the original files on the SD card.

**Nothing of the original goes into git, the NEX or a release zip**: no code, no
data, no picture made from it. `.gitignore` covers the original files and the
finished PNGs. Masks and palettes are tracked.

- `game.cfg` has the original files, their size and CRC32, the server, the
  start-up screen's text and colours, and the place of the loading screen.
  `tools/config.py` checks it and writes `src/config.h`.
- A `.z80` file is unpacked to RAM at start-up, from its `page` in `game.cfg` on.
  A place in it is a place in the unpacked memory, in every table, tool and call.
  `tools/originals.py` gives the tools those bytes.
- `src/spooge.h` has the memory plan, the results and the start-up.
- `src/disk/disk.h` is the interface for the game: load a group of pictures and
  its data, load a palette, find a picture, read any bytes of an original file.
- `gfx/pictures.json` has the tables of the pictures and the data.
  `tools/pack.py` writes `src/disk/pics.h` and `src/disk/regions.h` from it.
  `gfx/README.md` describes the tables, the masks and `tools/masks.py`.
- `spooge.mk` has the build rules for all of these. The `Makefile` includes it.

Do not edit `src/config.h`, `src/disk/pics.h` or `src/disk/regions.h`: `make`
writes them. A change to the tables can change the numbers in them.

The pages `boot` (40) and `disk` (41) run at 0xC000. Main memory calls them with
`sp_far8` and `sp_far8_ptr`, and a request or a file name for them is in main
memory. The start-up runs with interrupts off. `src/boot/net.lst` has the
network functions, and `make` leaves it out when no file has an `nbn_path`.

RAM from page 48 up is the game's. `gfx/pictures.json` gives out the pages that
the original's data and pictures use, and `game.cfg` those of a `.z80`.
`src/spooge.h` has the ones below.

## This game

`docs/map.md` says what the tape holds and how the game behaves. The code is
made from it. `src/game.h` has all pages of the game and the calls between them.

| Path | What it is |
|---|---|
| `src/main.c` | the start, the loop of the game, a lost life, the end |
| `src/machine.c` | the interrupt, the clock, keys and joysticks, the original's bytes |
| `src/rules/` | page 26: the rules. `rules.h` has the whole state. `state.c` is in main memory |
| `src/view/` | page 25: rooms, digits and sprites, from the state |
| `src/front/` | page 24: the loads, the title, the ending |
| `src/sound/` | the tune, and the speaker |
| `src/cast.h` | the order of the sprite patterns, for the program and for the tools |
| `data/art.bin` | the masks of all pictures, and their colours. It goes in the NEX after the program |
| `tools/art.py`, `tools/art/` | masks from PNGs and back, and the programs that paint |
| `tools/map/` | the map as data, and its check |
| `test/` | the tests, with a README |

**Time.** A pass of the rules is 2 ticks of 1/50 second, as in the original. At
60 Hz one frame in six does nothing. The view makes two lists of sprites from
the state after a pass: half way and at the place. The interrupt sends one on
each tick, so what shows is a pass behind the rules. `ready` hands a picture to
the interrupt, and `late` counts the frames that had to wait for one.

**Picture.** Nothing on Layer 2 changes in a room but the digits. Everything
that moves or goes away is a sprite: people, things to take, the presses, the
belt, the needle, the lives. A new room is a copy to the Layer 2 picture that
does not show, with its colours in the palette that does not show, then a flip.
The title and the ending show from their own pages.

**Pictures and masks.** The original makes its rooms from characters, so
`gfx/pictures.json` cannot describe them. `src/front/front.c` builds each
picture in one bit for each pixel in page 31, and turns the bytes of the mask
over where a bit is set. `tools/art.py` does the same on your computer. To
change a picture: `tools/art.py png`, paint, `tools/art.py make`. The programs
in `tools/art/` paint all of them again. A palette leaves some indexes for the
program: `src/view/view.h` and `tools/art/common.py` have the same numbers.

**Memory.** The program needs 1 MB. MMU0 and MMU1 always have the ROM: letters
and two noises come from there. MMU2, MMU3 and MMU7 are windows once the loads
are done. The interrupt uses MMU3 and puts it back.

**Sound.** The game stops for a sound of the speaker, as in the original. The
CPU is then at 3.5 MHz, and the interrupt goes to 28 MHz for its own work. The
tune goes on.

## Rules for a change

- The rules change the state and never the screen. The view reads it only.
- The rules are those of the original in every pass, faults too. After a change
  in `src/rules/` run `test/rules/rules.py`.
- No text of the original in a source file. Print it from the loaded data.
