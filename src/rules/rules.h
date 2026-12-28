/* The state of the game, and what the rules do with it. docs/map.md has the rules in words.
 *
 * The rules change the state and never the screen. The view reads it and never changes it. */
#ifndef RULES_H
#define RULES_H

#include <stdint.h>

#define THINGS   8              /* 0 is Monty */
#define ITEMS    8
#define CARS     5
#define ROOMS    6              /* 0 to 5. 6 is the ending */
#define ROOM_END 6
#define NOTHING  0xBF           /* the empty picture */

/* Keys, in the original's order. */
#define K_RIGHT 0x01
#define K_LEFT  0x02
#define K_DOWN  0x04
#define K_UP    0x08
#define K_JUMP  0x10

enum { M_WALK, M_FALL, M_JUMP, M_RIDE, M_HIDDEN };

typedef struct {
    uint8_t x, y, picture;
    uint8_t turned;             /* bit 7: looks to the left */
} thing_t;

typedef struct {
    uint8_t x, y, on;
} item_t;

typedef struct {
    uint8_t speed, picture, wait;
} car_t;

typedef struct {
    thing_t things[THINGS];
    uint8_t room, entering;
    uint8_t mode, timer, stick;
    uint8_t was_x, was_y, climbing, coming_down;
    uint8_t lives;              /* bit 7: the game is over */
    uint8_t energy;             /* 127 to 0. Bit 7: there is none */
    uint16_t score, high;
    uint8_t passes;
    uint8_t item;               /* the picture of what Monty has */
    uint8_t items_left;
    item_t items[ITEMS];
    /* what moves in turn: Monty's steps, then 3 pictures and 4 pictures of the others */
    uint8_t step_on, step_count, step;
    uint8_t beat_on, beat_count, beat, beat4;
    /* room 0 */
    uint8_t slip_wait, bounce;
    /* room 1 */
    uint8_t reels_go, signal[6];
    /* room 2 */
    uint8_t press, press_wait, press_row, drop, drop_row, reel, tape_on;
    /* room 3 */
    uint8_t bus_wait, right_wait, left_wait, door_wait, door, inside;
    /* room 4 */
    uint8_t copies_go, copies_wait;
    /* room 5 */
    uint8_t carrying;
    car_t cars[CARS];
} state_t;

extern state_t st;
extern uint8_t cells[1024];     /* the characters of the room, and those that follow in the map */

#define PRESS_COLUMN 4
#define DROP_COLUMN  27
#define LIFT_TOP     10         /* the first row of both */

/* What a pass can end with. */
enum {
    R_ON,
    R_FAINTED,                  /* no energy: the gauge flashes, then as R_DIED */
    R_DIED,                     /* Monty bursts where he is */
    R_RUN_OVER,                 /* a life is lost with no picture of it */
    R_WON
};

void rules_load(void);          /* once, when the original's data is there */
void rules_new(void);           /* a new game */
uint8_t rules_pass(void);
uint8_t rules_go_on(void);      /* the rest of a pass that ended with a lost life */

/* What the rules ask for. */
enum { S_BURST, S_RUN_OVER, S_TAKE, S_HURT, S_START = 5 };
void sound(uint8_t which);
uint8_t controls(void);
uint8_t refresh(void);          /* the R register, 0 to 127 */
uint8_t orig_get(uint16_t at);
void orig_copy(uint8_t *to, uint16_t at, uint16_t n);

#endif
