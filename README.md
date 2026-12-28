# Moley Christmas Enhancer

A mod of the Gremlin game that Your Sinclair gave away for Christmas 1987, for the ZX Spectrum Next. Monty Mole takes the game's master tape from the office of Gremlin to the factory, has it copied, brings it to the magazine, and carries the magazines to the shop.

The mod has 256-colour pictures, hardware sprites that move on every frame, and the tune of the 128K version. Its start-up is that of [SPO/OGE](https://github.com/StalePixels/SPOOGE).

<img src="docs/screenshots/office.png" width="256" height="192" alt="Monty in the office of Gremlin"> <img src="docs/screenshots/machine.png" width="256" height="192" alt="The machine that copies the tapes"> <img src="docs/screenshots/street.png" width="256" height="192" alt="Monty crosses the street to the shop with a magazine">

## Get the game

The game is on SPUN, the Next's package manager: [Moley Christmas Enhancer](https://spun.nextbestnetwork.com/catalogue/1lrx5z). On a Next with SPUN:

```
.spun get 1lrx5z
```

Or download the [zip](https://spun.nextbestnetwork.com/catalogue/1lrx5z/download) and copy its files to a folder on the SD card. The game's page is [www.stalepixels.com/dev/spooge/moley_christmas](https://www.stalepixels.com/dev/spooge/moley_christmas/).

## Start it

Open `MoleyChristmas.nex` in the NextZXOS Browser. The first run downloads the original tape image through the Next's WiFi and saves it as `Moley Christmas.tap`, beside the NEX. Later runs need no network. You can also put the file there yourself. The program checks its size and its CRC32 at each start, and never writes over a file that is on the card.

## Controls

| | Keys | Joystick |
|---|---|---|
| Left, right | Z, X | left, right |
| Up, down | O, K | up, down |
| Jump, start | SPACE | fire |

The joystick is a Kempston one, or Sinclair joystick 1. You do not have to choose.

## How to play

There are six rooms, one after the other.

1. **The office.** Take everything. Then catch the slip of paper at the right, before the shredder has all of it.
2. **The factory.** Take everything while the signal goes along the machines. Then catch the reel that falls off the belt.
3. **The copying machine.** Stand at the left spindle with the reel. Wait until both piles of cassettes are complete, then take them.
4. **The motorway.** Go along all three levels to the door at the lower right. A car stops for you on the highest one.
5. **The magazine.** Take everything. Then take the last copy, at the right of the man who carries them.
6. **The street.** Bring the four magazines to the shop, one at a time.

Energy goes down all the time, and faster where something touches you. Each room starts with a full gauge.

## Build

You need Docker, with the image `z88dk/z88dk:latest`, git and Python 3.9 or later. After a clone, get the framework:

```
git submodule update --init
```

`make` builds `build/debug/MoleyChristmas.nex` and `make release` builds `build/release/MoleyChristmas.nex`. The build does not need the original tape.

## Licence

The framework in the program, Git Init to Games Hit, is Copyright (c) 2026 Xalior/Stale Pixels, under the [MIT licence](https://github.com/StalePixels/gitinit2gameshit/blob/main/LICENSE).
