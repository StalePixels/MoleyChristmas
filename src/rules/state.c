/* The state, in main memory: the bank of the rules and the bank of the view both use it. */
#include "rules/inside.h"

state_t st;
uint8_t cells[1024];
uint8_t next_room;
uint8_t jump_by[24], jump_picture[24], bounce_by[24], car_picture[8], energy_mask[6];
