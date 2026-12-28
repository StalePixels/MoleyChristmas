/* The start, and the loop of the game. */
#include <stdint.h>
#include <arch/zxn.h>
#include <intrinsic.h>

#include "game.h"

static void picture(uint8_t what)
{
    VIEW(what);
    ready = 1;
    wait_taken();
}

/* Monty loses a life. */
static uint8_t lost(uint8_t how)
{
    uint8_t n;

    picture(SEE_PASS);
    if (how == R_FAINTED)
        for (n = 56; n; --n) {
            VIEW(SEE_FAINT);
            wait_ticks(1);
        }
    sound_play();
    if (how != R_RUN_OVER) {
        for (n = 0; n != 4; ++n)
            picture(SEE_BURST + n);
        wait_ticks(25);
    }
    return RULES(DO_GO_ON);
}

static void game(void)
{
    uint8_t how, n;

    RULES(DO_NEW);
    VIEW(SEE_NEW);
    for (;;) {
        picture(SEE_PASS);
        sound_play();
        how = RULES(DO_PASS);
        while (how != R_ON && how != R_WON)
            how = lost(how);
        if (how == R_WON) {
            picture(SEE_PASS);
            sound_play();
            wait_ticks(50);
            sp_far8(front_end, PAGE_FRONT);
            return;
        }
        if (st.lives & 0x80)
            break;
    }
    picture(SEE_OVER);
    for (n = 100; n; --n) {
        VIEW(SEE_OVER_GLOW);
        wait_ticks(1);
    }
}

int main(void)
{
    intrinsic_di();
    ZXN_NEXTREG(REG_TURBO_MODE, 0x03);      /* 28 MHz */
    sp_far8(boot_run, SPO_PAGE_BOOT);
    sp_far8(front_load, PAGE_FRONT);
    RULES(DO_LOAD);
    VIEW(SEE_START);
    machine_start();
    for (;;) {
        sp_far8(front_title, PAGE_FRONT);
        game();
    }
}
