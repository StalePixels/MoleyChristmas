/* The sprite patterns, in the order that they have in data/art.bin and in RAM.
 *
 * First the pictures of the original that something uses, by the numbers that it gives them
 * (its address is 0xC000 + 32 * number). Then what the original has as characters. The last
 * ones are made by the program from those before. tools/art.py reads this file. */
#ifndef CAST_H
#define CAST_H

#define CAST_RUNS { \
    { 0x00, 0x1B }, { 0x1C, 0x03 }, { 0x20, 0x09 }, { 0x29, 0x03 }, { 0x2E, 0x19 }, \
    { 0x49, 0x0F }, { 0x6F, 0x04 }, { 0x90, 0x10 }, { 0xB0, 0x03 } }
#define CAST_RUN_COUNT 9

#define C_ITEM   105            /* 4: characters 0xEC to 0xEF */
#define C_BELT   109            /* the belt, 2 characters 0x55 or 0x7B beside each other */
#define C_END    110            /* the lower end of a press, left and right: 2 x 3 characters */
#define C_ROD    112            /* the rods that hold it, left and right */
#define C_DRAWN  114            /* all above are in data/art.bin */

#define C_PARTS  114            /* 10: lower parts of C_END and C_ROD */
#define C_TURN   124            /* the belt as it is now */

#endif
