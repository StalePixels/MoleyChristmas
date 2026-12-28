/* The view: it reads the state and makes the next picture. It never changes the state. */
#include "view.h"

static uint8_t room_seen;       /* or NOTHING */
static uint8_t flashed;         /* the gauge has other colours than its own */

static void pass(void)
{
    if (st.room != room_seen) {
        room_seen = st.room;
        room_show();
        sprites_room();
    } else if (flashed)
        palette_write(hidden ^ 1, st.room);
    flashed = 0;
    digits_pass();
    room_glow();
    sprites_pass();
}

void *view_do(void *what)
{
    static uint8_t beat;
    uint8_t n = (uint8_t)(uint16_t)what;

    switch (n) {
    case SEE_START:
        sprites_start();
        break;
    case SEE_NEW:
        room_seen = NOTHING;
        hidden = 1;                     /* the title and the ending have the first palette */
        break;
    case SEE_PASS:
        pass();
        break;
    case SEE_FAINT:                     /* the rim of the gauge goes through the colours */
        flashed = 1;
        ++beat;
        for (n = 0; n != 7; ++n)
            show.glow[n] = 0x24 * ((beat + n) & 7) ^ (beat & 1 ? 0xC0 : 0x1B);
        glow_set(I_GAUGE, 7);
        ready = 1;                      /* with the same sprites */
        break;
    case SEE_OVER:
        nobody = 1;
        pass();
        nobody = 0;
        words(10, 9, 0x82AB, 12);
        break;
    case SEE_OVER_GLOW:
        ++beat;
        for (n = 0; n != 7; ++n)
            show.glow[n] = (uint8_t)(beat + n) & 4 ? 0xFC : 0xFF;
        glow_set(I_WORDS, 7);
        ready = 1;
        break;
    default:
        burst = n - SEE_BURST + 1;
        pass();
        burst = 0;
    }
    return 0;
}
