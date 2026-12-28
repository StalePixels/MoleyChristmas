/* How Monty moves: by keys, by falling, by a jump, and what holds him. */
#include "rules/inside.h"

enum { ON_GROUND, ON_ROPE, IN_AIR };

/* Characters with a meaning. */
static uint8_t is_wall(uint8_t c)
{
    return c == 0x01 || c == 0x3F || c == 0x73;
}

static uint8_t is_belt(uint8_t c)
{
    return c == 0x55 || c == 0x7B;
}

static uint8_t is_floor(uint8_t c)
{
    if (c < 0x40)
        return c == 0x01 || (c >= 0x05 && c <= 0x07) || c == 0x13 || (c >= 0x18 && c <= 0x1A) || c == 0x3F;
    return c <= 0x42 || is_belt(c) || c == 0x73 || c == 0x9B;
}

uint8_t cell_at(uint8_t x, uint8_t y)
{
    return cells[(uint16_t)(y >> 3) << 5 | x >> 3];
}

static uint8_t rope(uint8_t y)
{
    uint8_t x = MONTY->x, c;

    c = cell_at(x + 4, y);
    if (c == 0x08 || c == 0x45)
        return 1;
    c = cell_at(x + 8, y);
    return c == 0x08 || c == 0x45;
}

/* A wall anywhere beside a thing: it has 2 cells above each other, or a part of 3. */
static uint8_t blocked(const thing_t *t, uint8_t x)
{
    const uint8_t *p = cells + ((uint16_t)(t->y >> 3) << 5 | x >> 3);
    uint8_t n = t->y & 7 ? 3 : 2;

    for (; n; --n, p += 32)
        if (is_wall(*p))
            return 1;
    return 0;
}

uint8_t go_left(thing_t *t)
{
    uint8_t x = t->x;

    if (x == 1 || x == 2)
        return 0;
    x -= 2;
    if (blocked(t, x))
        return 0;
    t->x = x;
    return 1;
}

uint8_t go_right(thing_t *t)
{
    uint8_t x = t->x + 2;

    if (x >= 0xEF || blocked(t, x + 8))
        return 0;
    t->x = x;
    return 1;
}

static void settle(void)
{
    if (!rope(MONTY->y))
        MONTY->y &= 0xF8;
}

/* What is under him. A belt takes him along, a floor sets him straight, and with nothing
 * there he starts to fall. */
static uint8_t support(void)
{
    uint8_t x = MONTY->x + 4, y = MONTY->y + 16, c;

    c = cell_at(x, y);
    if (!is_floor(c))
        c = cell_at(x + 6, y);
    if (is_floor(c)) {
        if (is_belt(c))
            go_right(MONTY);
        settle();
        return ON_GROUND;
    }
    if (rope(MONTY->y) || rope(MONTY->y + 15))
        return ON_ROPE;
    st.mode = M_FALL;
    return IN_AIR;
}

static void up(uint8_t keys)
{
    st.climbing = 0;
    if (!rope(MONTY->y + 15))
        return;
    if (support() != ON_GROUND)
        st.climbing = 1;
    if (keys & K_UP && MONTY->y && --MONTY->y)
        --MONTY->y;
}

static void down(void)
{
    uint8_t y = MONTY->y;

    if (rope(y + 16) && (uint8_t)(y + 2) < 0x80)
        MONTY->y = y + 2;
}

static void jumping(void)
{
    uint8_t by, bad;

    if (st.stick & K_RIGHT)
        go_right(MONTY);
    if (st.stick & K_LEFT)
        go_left(MONTY);
    by = jump_by[st.timer];
    MONTY->y += by;
    if (by & 0x80) {
        bad = !MONTY->y || MONTY->y >= 0x80;
        if (!bad) {
            uint8_t c = cell_at(MONTY->x, MONTY->y);
            uint8_t d = cell_at(MONTY->x + 8, MONTY->y);
            bad = c == 0x01 || c == 0x3F || d == 0x01 || d == 0x3F;
        }
        if (bad) {                      /* his head hits: back, and down from here on */
            MONTY->x = st.was_x;
            MONTY->y = st.was_y;
            st.timer = 0x17 - st.timer;
            return;
        }
    } else {
        support();
        if (st.mode != M_FALL) {
            st.mode = M_WALK;
            settle();
            return;
        }
    }
    st.mode = M_JUMP;
    if (++st.timer == 0x18)
        st.mode = M_FALL;
}

/* He looks where he goes, and his picture changes on each second pass that moves him. */
static void look(void)
{
    uint8_t base = 0;

    if (MONTY->x != st.was_x)
        MONTY->turned = st.was_x < MONTY->x ? 0 : 0x80;
    if (st.mode == M_JUMP) {
        MONTY->picture = jump_picture[st.timer];
        return;
    }
    if (st.climbing)
        base = 0x03;
    if (st.coming_down)
        base = 0x37;
    if (MONTY->x != st.was_x || MONTY->y != st.was_y) {
        st.step_on ^= 1;
        if (st.step_on) {
            st.step_count = (st.step_count + 1) & 3;
            st.step = st.step_count == 3 ? 1 : st.step_count;
        }
    }
    MONTY->picture = base + st.step;
}

/* The road of room 5 has no floor and no jump. */
static void road(uint8_t keys)
{
    st.climbing = st.coming_down = 0;
    if (keys & K_LEFT && MONTY->x >= 0x04)
        MONTY->x -= 2;
    if (keys & K_RIGHT && MONTY->x < 0xEE)
        MONTY->x += 2;
    if (keys & K_UP && MONTY->y >= 0x1A) {
        MONTY->y -= 2;
        st.climbing = 1;
    }
    if (keys & K_DOWN && MONTY->y < 0x70) {
        MONTY->y += 2;
        st.coming_down = 1;
    }
}

void monty_pass(void)
{
    uint8_t keys = controls(), dx;

    st.was_x = MONTY->x;
    st.was_y = MONTY->y;
    switch (st.mode) {
    case M_FALL:
        MONTY->y += 3;
        if (support() != IN_AIR)
            st.mode = M_WALK;
        return;
    case M_JUMP:
        jumping();
        return;
    case M_RIDE:                        /* he hitches a lift, with his eyes on it */
        MONTY->picture = 0x12 + st.beat;
        dx = st.things[2].x;
        MONTY->turned = dx < MONTY->x ? 0x80 : 0;
        return;
    case M_HIDDEN:
        MONTY->picture = NOTHING;
        return;
    }
    if (st.room == 5)
        road(keys);
    else {
        if (keys & K_LEFT)
            go_left(MONTY);
        if (keys & K_RIGHT)
            go_right(MONTY);
        up(keys);
        if (keys & K_DOWN)
            down();
        support();
        if (keys & K_JUMP) {
            st.stick = keys;
            st.mode = M_JUMP;
            st.timer = 0;
        }
    }
    look();
}
