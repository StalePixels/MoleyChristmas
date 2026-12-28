# The map of Moley Christmas

This is what `Moley Christmas.tap` holds and how the game behaves. `tools/map/map.json` has every part of the file with its place, and `tools/map/check.py` checks it. Addresses are those of the original's memory.

## The file

A BASIC loader, then one block, `montycode`: 40960 bytes to 0x6000, started at 0x8100. Nothing is packed or scrambled:

    offset in the file = address - 0x6000 + 560

There is no loading screen.

| Address | What |
|---|---|
| 0x6000 | the maps: 576 characters for each of rooms 0 to 5, then 768 for the ending |
| 0x7080 | the colours, in the same order |
| 0x8100 | code, texts and variables |
| 0xA564 | the title: 768 attributes, then 8 bytes for each cell that has bit 7 in its attribute |
| 0xB500 | the panel: the lowest third of a screen, in the order of the screen. Its attributes are at 0xBD00. The first two character rows do not show |
| 0xC000 | 192 sprites of 16 x 16: 16 bytes for the left half, then 16 for the right |
| 0xD800 | the characters of the rooms. Number 1 is the first. 0 is empty |
| 0xE000 | the tune and its player, for a 128K only. It moves to 0xC000 of bank 1 |
| 0xF800 | the characters of the ending |
| 0xFE00 | two tables for the sprite routine |

The start-up tests for a 128K. The IM 2 interrupt at 0x81A0 does nothing but the tune. A 48K has no tune.

## Time

The loop at 0x822B waits for one interrupt, and its work takes between one and two frames in every room. So a pass is 2 frames, and there are 25 in a second. All numbers below are for each pass. The sounds stop the game while they play.

## A pass

1. The energy goes down.
2. Monty moves.
3. The pictures of the others go on by one. Then the room's own rules run. They can send him to another room, and that room's rules run at once, in the same pass.
4. What he touches of the things to take is his.
5. The sprites are drawn.

## Monty

He is 16 x 16 at (x, y). A cell is `(y >> 3) * 32 + (x >> 3)` in the map. Below row 17 the map goes on into that of the next room.

**Keys.** Z left, X right, O up, K down, SPACE jump. With no key down, a Kempston joystick counts, then Sinclair joystick 1 (6, 7, 8, 9, 0). Left and right together, or up and down, are nothing at all, not even a jump.

**Walls** are characters 0x01, 0x3F and 0x73. **Floors** are those and 0x05 to 0x07, 0x13, 0x18 to 0x1A, 0x40 to 0x42, 0x55, 0x73, 0x7B and 0x9B. **Tapes** to climb are 0x08 and 0x45. 0x55 and 0x7B are a **belt**.

- **Left, right**: 2 pixels. A wall in any of the 2 cells beside him stops him, or in 3 when y is not a multiple of 8. He stops at x 1 or 2 at the left, and before 0xEF at the right.
- **What holds him**: the cells under him at x + 4 and x + 10, in the row of y + 16. A floor sets y to a multiple of 8, unless he is on a tape. A belt moves him 2 to the right. A tape at x + 4 or x + 8, at y or y + 15, holds him too. With nothing there he falls, 3 pixels each pass, with no way to steer.
- **Up**: 2 pixels, when there is a tape at y + 15. **Down**: 2 pixels, when there is one at y + 16, to y 0x7E.
- **Jump**: 24 steps from the table at 0x8E12, in the direction of the keys at its start. When his head comes to a wall (0x01 or 0x3F at x or x + 8) or to the top, he goes back to where he was, and step n becomes 23 - n. On the way down he lands on a floor or a tape. After the last step he falls. A jump also starts in the pass in which the floor ends under him.
- **Pictures**: the step changes on each second pass that moves him, in the order 0, 1, 2, 1. From 0x00 he walks, from 0x03 he climbs, from 0x37 he comes down the road of room 5. A jump has a table of pictures at 0x9129, and shows only the first.

**Energy** is 127 at the start of each room. It goes down by one in each eighth pass. In room 2 it goes down in each second pass until the reel is in its place, and then not at all. Some things take one more in each pass in which they touch him. When it is below 0, the gauge flashes for 56 frames and he loses a life.

**Two things touch** when both distances are less than 16.

**Lives**: 5, and the game goes on at 0. A lost life starts the room again. He bursts in three pictures and is gone for half a second, except under the car of room 3.

**Things to take** are characters 0xEC to 0xEF in the map. One counts when it is less than 8 from any of the points (x, y), (x + 8, y), (x, y + 8), (x + 8, y + 8). It gives 35. All are back when a room starts.

**The high score** takes the last score when the next game starts.

## The rooms

`beat` is a picture of three in the order 0, 1, 2, 1, that changes in each second pass. `beat4` is one of four, that changes in each pass. A **patrol** goes 2 pixels each pass, and turns at a wall or at an edge.

| Room | Start | He has |
|---|---|---|
| 0 | 0x04, 0x64, then 0x04, 0x78 after a lost life | nothing |
| 1 | 0x04, 0x78 | as before |
| 2 | 0x04, 0x68 | the reel |
| 3 | 0x18, 0x08 | copies |
| 4 | 0xEE, 0x78 | nothing |
| 5 | 0x28, 0x70 | as before |

### 0: the office

Four patrols and one plant. The plant at (0x54, 0x10) and the dragon that starts at (0x78, 0x28) cost a life. Two people and a hamburger take energy. The hamburger also bounces, by the table at 0x9E1A.

A slip starts at (0x64, 0x10). While there is something to take, it goes a pixel to the right in each 16th pass, and after that in each pass. From x 0xD8 on it falls where there is no floor. At y 0x78 the shredder takes it, a picture in each pass. He must touch it there with nothing left to take: 200, and room 1. A touch too early, or a slip that is gone, costs a life.

### 1: the factory

A reel rolls along the floor and costs a life. A signal goes through six machines, for 0x68, 0x18, 0x58, 0x18, 0x58 and 0x28 passes. From the 8th pass on, the third machine kills between x 0x23 and 0x4F, and the fifth between 0x52 and 0x7D, both for y 0x3B to 0x48.

Then two reels turn for 100 passes at (0x70, 0x18) and (0x80, 0x18). They kill after some passes. The second one goes along the belt to x 0xEC and falls. He must catch it below y 0x38 and with nothing left to take: 300, and room 2. When it is at y 0x50, he loses a life.

### 2: the copying machine

- **The press** at column 4 comes down a row each pass from row 10, to the floor, goes up again, and waits for a random number of passes (r or 0x10). It kills when his row is that of its foot or the one above, and his column is 2 to 6.
- **The deck** kills between x 0x5E and 0xA7 from y 0x70 on.
- **The reel.** He must stand at exactly (0x2E, 0x38). Then both reels turn, and kill.
- **The copies.** After 0x3C passes a cassette comes up out of the deck, goes along the belt to x 0xDC, and is a part of a pile. The reels then turn again. A pile has four, and there are two of them, one on the other. When both are complete, he must touch them: 400, and room 3. If the next cassette comes first, the press at column 27 comes down on them, and he loses a life. Before a pile is complete, it costs a life.
- An eye goes at twice the speed between the left side and x 0x52, a duck between the deck and x 0xCC. Both cost a life.

### 3: the motorway

Three levels. An end of one leads to the next: at the right of the highest to the left of the middle one, and from there to the lowest. The right end of the lowest is the way out: 500, and room 4. The left ends lead back.

- **The car that stops for him**: 64 passes after the start, and then 127 passes after its last way, it takes him from a place under a sign on the highest level (x 0x38 to 0x57, 0x90 to 0xAF, or from 0xC8). It goes a pixel each pass to x 0xE8. He stands still and watches it.
- **Two on the middle level**: one goes 4 pixels each pass to the right, one a pixel to the left. They take energy. Each waits for a random time at its end (r or 0x14, r or 0x28).
- **The parked car** at x 0x91: from x 0x8C to 0x9B at the lowest level, its door opens and shuts in 14 passes. Between x 0x92 and 0x97 it takes him, and he loses a life when it has shut.

### 4: the magazine

Three patrols take energy: a cassette, a yellow mouth and a ghost. The pile of copies at (0x98, 0x20) goes down as a man carries them, one after 100 passes and then one in each 48. The last one lies at (0xB8, 0x30) for 100 passes. He must take it then, with nothing left to take: 600, and room 5. Too early or too late costs a life.

### 5: the street

There is no floor: he goes 2 pixels in all four directions, between x 0x04 and 0xEE and y 0x18 and 0x70.

Five cars. Each has a random wait (r and 0x1F, or 1), a picture and a lane. The lanes to the right are at y 0x28 to 0x40 and those to the left at 0x60 to 0x48, 8 apart. The speed is 1 to 4 pixels, more in each further lane. A car costs a life.

A pile of four magazines is at (0x10, 0x70). He takes one at a time to the shop at (0xD0, 0x26). The fourth ends the game: 1000, and the ending.

## Random numbers

The original takes the R register: for the wait of the press, the two of room 3, the door of the parked car, and three times for each new car.

## The sounds

| Number | When | What |
|---|---|---|
| 0 | a lost life | 10 half waves each of 62 x n T-states, with n 3, 7, 15, 31, 63, 127 |
| 1 | the parked car | 2250 bytes of the ROM, bit 4 of each, with a wait that grows from 0 to 34 turns of 13 T-states. Then sound 0 |
| 2 | something taken | as sound 0, with n 127, 31, 7, 1 |
| 3 | energy taken | 100 random bytes of the first 64 of the ROM, 65 T-states each |
| 5 | reels start | 5 waves of 2 x 1300 T-states |

4 and 6 are in the table and nothing asks for them.

## The tune

The player runs in every second interrupt, 25 times a second. The tune takes 9217 of its ticks, a bit more than 6 minutes, and starts again. It starts with the first title and never stops.

At 0xE75B there are two words: the length of the first voice's row, and where the third row starts, from the first one. A row has pairs of bytes:

- 0x80 and up: a note, and twice its length in ticks. 0 is a rest. A length of 0xFF makes the note the target of a slide.
- 1 to 25: a command and its value.

| Command | What |
|---|---|
| 1 | the peak of the volume, for all voices, or with bit 7 for this one |
| 2 | two numbers of the table at 0xE6BD: how fast it rises and falls |
| 3 | noise, 0 for off |
| 9 | the delay before slides and vibrato, times 2 |
| 10 | the volume to hold, in the high half |
| 11 | the depth of the vibrato: the two highest bits, turned over |
| 13 | the step of a slide: twice the value and 3 |
| 15 | 0 no slide, 1 to the target, 3 down, others up |
| 16, 17 | go back to 17, this many times |
| 18, 19 | the same, around those |
| 20 | how much higher all notes are |
| 25 | each note slides to one this much higher |

A pitch is the word at 0xE66D for the note in its octave, divided by 2 for each octave.

## Faults that a player can see

- He can jump in the pass in which the floor ends under him.
- The press of room 2 goes on where the last game left it.
- The high score shows a game late.

One fault is not in the new game. In room 2, a touch of a pile that is not complete can lose the life and then run the original's own variables as code, because the address for the restart is not set (0x9667, with HL still 0x9904). The room then does not start again. In the new game it always does, as at every other danger of the room.
