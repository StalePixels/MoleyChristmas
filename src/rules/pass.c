/* A pass of the game, the way from room to room, and what Monty can take. */
#include <string.h>

#include "rules/inside.h"

#define MAPS 0x6000             /* 576 characters for each room */

static void room_enter(void)
{
    uint8_t n = 0, i, c;
    const uint8_t *p = cells;
    item_t *item = st.items;
    thing_t *t = st.things + 1;

    st.room = next_room;
    for (i = THINGS - 1; i; --i, ++t) {
        t->x = 7;
        t->y = 0;
        t->picture = NOTHING;
        t->turned = 0x80;
    }
    st.entering = 1;
    st.energy = 0x7F;
    orig_copy(cells, MAPS + (uint16_t)st.room * 576, sizeof cells);
    memset(st.items, 0, sizeof st.items);
    for (i = 0; i != 144; i += 8)
        for (c = 0; ; c += 8) {
            if (*p >= 0xEC && *p < 0xF0) {
                item->x = c;
                item->y = i;
                item->on = 1;
                ++item;
                ++n;
            }
            ++p;
            if (c == 248)
                break;
        }
    st.items_left = n;
}

static void put_monty(uint8_t x, uint8_t y)
{
    MONTY->x = x;
    MONTY->y = y;
}

static void go(void)
{
    if (next_room >= 3)
        st.mode = st.timer = 0;
    room_enter();
    switch (next_room) {
    case 0:
    case 1:
        put_monty(0x04, 0x78);
        break;
    case 2:
        st.item = 0x6F;
        put_monty(0x04, 0x68);
        break;
    case 3:
        st.item = 0x24;
        put_monty(0x18, 0x08);
        break;
    case 4:
        st.item = NOTHING;
        put_monty(0xEE, 0x78);
        break;
    default:
        put_monty(0x28, 0x70);
    }
}

void rules_load(void)
{
    orig_copy(jump_by, 0x8E12, 24);
    orig_copy(jump_picture, 0x9129, 24);
    orig_copy(bounce_by, 0x9E1A, 24);
    orig_copy(car_picture, 0x9DD4, 8);
    orig_copy(energy_mask, 0xA2A2, 6);
    memset(&st, 0, sizeof st);
    st.press_row = st.drop_row = LIFT_TOP;
}

/* A new game leaves the press of room 2 and all that moves in turn as they are. The high
 * score takes the last score only now. */
void rules_new(void)
{
    if (st.score > st.high)
        st.high = st.score;
    st.score = 0;
    st.mode = st.timer = st.stick = st.coming_down = 0;
    st.item = NOTHING;
    next_room = 0;
    room_enter();
    put_monty(0x04, 0x64);
    st.lives = 5;
}

static uint8_t near(uint8_t a, uint8_t b)
{
    return (a < b ? b - a : a - b) < 8;
}

static void take(void)
{
    uint8_t n, x = MONTY->x, y = MONTY->y;
    item_t *i = st.items;

    for (n = ITEMS; n; --n, ++i)
        if (i->on && (near(i->x, x) || near(i->x, x + 8)) && (near(i->y, y) || near(i->y, y + 8))) {
            i->on = 0;
            --st.items_left;
            st.score += 35;
            sound(S_TAKE);
        }
}

static uint8_t lose(uint8_t how)
{
    sound(how == R_RUN_OVER ? S_RUN_OVER : S_BURST);
    --st.lives;
    st.mode = st.timer = 0;
    if (how != R_RUN_OVER)
        MONTY->picture = NOTHING;
    return how;
}

static uint8_t rest(void)
{
    for (;;) {
        st.beat4 = (st.beat4 + 1) & 3;
        st.beat_on ^= 1;
        if (st.beat_on) {
            st.beat_count = (st.beat_count + 1) & 3;
            st.beat = st.beat_count == 3 ? 1 : st.beat_count;
        }
        if (st.energy & 0x80) {
            next_room = st.room;
            return lose(R_FAINTED);
        }
        switch (room_rules()) {
        case GO:
            go();
            continue;
        case BURST:
            return lose(R_DIED);
        case RUN_OVER:
            return lose(R_RUN_OVER);
        case WON:
            return R_WON;
        }
        break;
    }
    if (!(st.lives & 0x80))
        take();
    st.entering = 0;
    return R_ON;
}

uint8_t rules_go_on(void)
{
    go();
    return rest();
}

uint8_t rules_pass(void)
{
    ++st.passes;
    if (st.room == 2) {                 /* fast, until the reel is in its place */
        if (!(st.passes & 1) && !st.reel)
            --st.energy;
    } else if (!(st.passes & energy_mask[st.room]))
        --st.energy;
    monty_pass();
    return rest();
}
