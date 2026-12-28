/* The sounds of the speaker. The original stops for each of them, and the tune goes on. So the
 * CPU goes to 3.5 MHz here, and the interrupt does its work at 28 MHz in between. */
#include <arch/zxn.h>

#include "game.h"

/* n times off and on, 62 * wait T-states for each half. */
void speaker_tone(uint8_t wait, uint8_t n) __z88dk_callee;
void speaker_hiss(void);        /* 100 steps of random bytes of the ROM */
void speaker_crash(void);       /* the ROM's first bytes, slower and slower */

#define SOUNDS 8
static uint8_t queue[SOUNDS], queued;

void sound(uint8_t which)
{
    if (queued != SOUNDS)
        queue[queued++] = which;
}

static void play(uint8_t which)
{
    uint8_t wait;

    switch (which) {
    case S_TAKE:                        /* four tones, up */
        for (wait = 0x7F; wait; wait >>= 2)
            speaker_tone(wait, 5);
        break;
    case S_HURT:
        speaker_hiss();
        break;
    case S_START:
        speaker_tone(21, 5);
        break;
    case S_RUN_OVER:
        speaker_crash();
        /* and then as a burst */
    default:                            /* six tones, down */
        for (wait = 3; wait != 0xFF; wait = wait << 1 | 1)
            speaker_tone(wait, 5);
    }
}

void sound_play(void)
{
    uint8_t n;

    if (!queued)
        return;
    slow_cpu = 1;
    ZXN_NEXTREG(REG_TURBO_MODE, 0x00);
    for (n = 0; n != queued; ++n)
        play(queue[n]);
    queued = 0;
    slow_cpu = 0;
    ZXN_NEXTREG(REG_TURBO_MODE, 0x03);
}
