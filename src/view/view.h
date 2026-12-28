/* What the files of the view share. */
#ifndef VIEW_H
#define VIEW_H

#include <arch/zxn.h>
#include "game.h"
#include "cast.h"

#define CLEAR 227

/* Indexes that every full picture leaves for the program: tools/art/common.py has the same. */
#define I_PANEL_TEXT 176        /* 8 steps, a row each: the digits */
#define I_PANEL_BACK 184        /* what is behind them */
#define I_GAUGE      185        /* 7: the rim of the gauge, for its flash */
#define I_STAGE      200        /* 4 for each of the 6 machines of room 1 */
#define I_WORDS      248        /* 7: letters over a room, a scroll, and the paper of both */
#define I_WORDS_BACK 255

extern uint8_t hidden;          /* the Layer 2 picture that does not show, 0 or 1 */
#define LAYER(n) ((n) ? PAGE_LAYER_B : PAGE_LAYER_A)

/* room.c */
void room_show(void);           /* the room of the state, on the hidden picture, which then shows */
void room_glow(void);
void digits_pass(void);
void words(uint8_t column, uint8_t row, uint16_t text, uint8_t count);
void glow_set(uint8_t first, uint8_t count);    /* 8-bit colours, already in show.glow */
void palette_write(uint8_t which, uint8_t picture);     /* 0 or 1, from the picture's colours */

/* sprites.c */
void sprites_start(void);
void sprites_room(void);        /* the patterns of a new room */
void sprites_pass(void);
extern uint8_t burst;           /* 1 to 4: Monty bursts, and is gone */
extern uint8_t nobody;          /* only what stands in the room */

#endif
