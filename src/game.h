/* The plan of the program: its pages, and what the code pages and main memory call. */
#ifndef GAME_H
#define GAME_H

#include <stdint.h>
#include "mem/mem.h"
#include "spooge.h"
#include "rules/rules.h"

/* --- pages ------------------------------------------------------------------
 *
 * All pages of the game, code and data. gfx/pictures.json has DATA_MAIN too. */
#define PAGE_FRONT    24        /* code */
#define PAGE_VIEW     25        /* code */
#define PAGE_RULES    26        /* code */
#define PAGE_PLAIN    31        /* a picture of the original, one bit a pixel. For the loads only */
#define PAGE_LAYER_A  18        /* the two Layer 2 pictures of the game, 6 pages each */
#define PAGE_LAYER_B  32
#define PAGE_PANEL    43        /* the last 32 rows of the panel */
#define PAGE_CAST     44        /* 4 pages: 128 sprite patterns */
#define PAGE_ROOMS    48        /* 5 pages for each room: 144 rows, then 16 of the panel */
#define PAGE_TITLE    78        /* 6 pages, shown from here */
#define PAGE_END      84        /* 6 pages, shown from here */
/*      DATA_MAIN     90           5 pages: 0x6000 to 0xFFFF of the original */
#define PAGE_PALETTES 95        /* 512 bytes for each full picture */

#define ORIG_FIRST    0x6000

/* MMU2, MMU3 and MMU7 are windows after the loads. The interrupt uses MMU3 and puts it back.
 * MMU0 and MMU1 always have the ROM of the 48K Spectrum: the letters and two noises are there. */
#define WIN2 ((uint8_t *)0x4000)
#define WIN3 ((uint8_t *)0x6000)
#define WIN7 ((uint8_t *)0xE000)

/* --- the program's own pictures ----------------------------------------------
 *
 * data/art.bin, in the NEX after the program, has these one after the other. They are masks:
 * index XOR the original's pixel, 0x00 or 0xFF. tools/art.py writes it. */
#define ART_ROOM    36864U      /* 256 x 144 */
#define ART_FULL    49152U
#define ART_PANEL   12288U      /* 256 x 48 */
#define ART_CAST    29184U      /* 114 patterns */
#define ART_SIZE    (2UL * ART_FULL + 4096 + 6UL * ART_ROOM + ART_PANEL + ART_CAST)

/* Full pictures, in the order of the palettes. 0 to 5 are the rooms. */
#define SHOW_TITLE  6
#define SHOW_END    7

/* --- main memory ------------------------------------------------------------ */

/* What the next picture shows. The interrupt takes it when `ready` is set, puts the sprites
 * half way, and a tick later at their places. */
#define SPRITES 41
#define UPLOADS 20
typedef struct {
    uint8_t x, y, flags, pattern, high;     /* the five bytes of the hardware */
} sprite_t;
typedef struct {
    uint8_t slot;               /* 8-bit pattern, 0 to 63 */
    uint8_t cast;
} upload_t;
typedef struct {
    sprite_t half[SPRITES], full[SPRITES];
    upload_t upload[UPLOADS];
    uint8_t uploads;
    uint8_t layer;              /* the 16K bank of Layer 2 */
    uint8_t palette;            /* 0 or 1, of Layer 2 */
    uint8_t glow_first, glow_count;     /* colours to change in that palette */
    uint8_t glow[32];
} show_t;
extern show_t show;
extern volatile uint8_t ready;
extern volatile uint8_t late;   /* frames that had to wait for a picture */
extern volatile uint8_t ticks;  /* 50 a second, at 60 Hz too */
extern volatile uint8_t slow_cpu;   /* the CPU is at 3.5 MHz, for the speaker */

void machine_start(void);
void wait_taken(void);          /* until the interrupt has the picture */
void wait_ticks(uint8_t n);
uint8_t keys_any(void);
void sprites_off(void);         /* all of them, at once */
void pattern_put(uint8_t slot, uint8_t cast);       /* at once */

/* All 8K of a page. It uses windows 2 and 3. */
void copy_page(uint8_t to, uint8_t from);

/* --- sound ------------------------------------------------------------------ */
void sound_play(void);          /* the sounds that the rules asked for. The game stops for them */

/* --- page rules -------------------------------------------------------------- */
enum { DO_LOAD, DO_NEW, DO_PASS, DO_GO_ON };
void *rules_do(void *what);
#define RULES(what) ((uint8_t)(uint16_t)sp_far8_ptr(rules_do, (void *)(what), PAGE_RULES))

/* --- page view --------------------------------------------------------------- */
enum {
    SEE_START,                  /* once */
    SEE_PASS,
    SEE_BURST,                  /* 4 of them: Monty bursts, then he is gone */
    SEE_FAINT = SEE_BURST + 4,  /* the gauge flashes. Once for each tick */
    SEE_OVER,                   /* the room with no one in it, and the words */
    SEE_OVER_GLOW,
    SEE_NEW                     /* the picture of before is not that of a room */
};
void *view_do(void *what);
#define VIEW(what) sp_far8_ptr(view_do, (void *)(what), PAGE_VIEW)

/* --- page front -------------------------------------------------------------- */
void *front_load(void);         /* everything from the card. The title shows meanwhile */
void *front_title(void);        /* returns when a game starts */
void *front_end(void);          /* the ending, until a key */

#endif
