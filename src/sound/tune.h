/* The tune, for the AY. Its notes are the original's, in the player's file. */
#ifndef TUNE_H
#define TUNE_H

#include <stdint.h>

void tune_tick(void);           /* 25 times a second. The tune starts again when it ends */

/* What it needs. */
extern const uint8_t *tune_data;        /* the original's bytes at 0xE000 */
void ay(uint8_t reg, uint8_t value);

#endif
