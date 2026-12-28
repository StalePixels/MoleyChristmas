/* What the files of the rules share. */
#ifndef INSIDE_H
#define INSIDE_H

#include "rules/rules.h"

/* What a room's own rules end with. */
enum { STAY, GO, BURST, RUN_OVER, WON };
extern uint8_t next_room;       /* for all but STAY and WON */

extern uint8_t jump_by[24], jump_picture[24], bounce_by[24], car_picture[8], energy_mask[6];

#define MONTY (&st.things[0])

/* monty.c */
uint8_t cell_at(uint8_t x, uint8_t y);
uint8_t go_left(thing_t *t);            /* 0: there is a wall or the edge */
uint8_t go_right(thing_t *t);
void monty_pass(void);

/* rooms.c */
uint8_t room_rules(void);

#endif
