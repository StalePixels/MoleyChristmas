/* What happens in each room. */
#include <string.h>

#include "rules/inside.h"

#define T(n) (&st.things[n])

static uint8_t touches(const thing_t *t)
{
    uint8_t dx = t->x < MONTY->x ? MONTY->x - t->x : t->x - MONTY->x;
    uint8_t dy = t->y < MONTY->y ? MONTY->y - t->y : t->y - MONTY->y;

    return dx < 16 && dy < 16;
}

static uint8_t burst(uint8_t room)
{
    next_room = room;
    return BURST;
}

static uint8_t go_to(uint8_t room, uint16_t points)
{
    next_room = room;
    st.score += points;
    return GO;
}

/* It takes energy while it touches him. */
static void hurts(const thing_t *t)
{
    if (touches(t)) {
        sound(S_HURT);
        --st.energy;
    }
}

static void put(thing_t *t, uint8_t x, uint8_t y, uint8_t picture)
{
    t->x = x;
    t->y = y;
    t->picture = picture;
}

/* A thing that goes from wall to wall. It has 3 pictures. */
static void patrol(thing_t *t, uint8_t x, uint8_t y, uint8_t turned, uint8_t picture)
{
    if (st.entering) {
        t->x = x;
        t->y = y;
        t->turned = turned;
    }
    if (t->turned & 0x80) {
        if (!go_left(t))
            t->turned = 0;
    } else if (!go_right(t))
        t->turned = 0x80;
    t->picture = picture + st.beat;
}

/* The same with 4 pictures. */
static void roll(thing_t *t, uint8_t x, uint8_t y, uint8_t turned, uint8_t picture)
{
    patrol(t, x, y, turned, picture);
    t->picture = picture + st.beat4;
}

/* --- 0: the office. Take everything, then catch the slip before the shredder has it. */
static uint8_t slip(thing_t *t)
{
    if (st.entering)
        put(t, 0x64, 0x10, 0x1C);
    if (t->x >= 0xD8) {
        if (t->y == 0x78) {
            if (t->picture == NOTHING)
                return burst(0);
            if (touches(t))
                return st.items_left ? burst(0) : go_to(1, 200);
            if (++t->picture == 0x1F)
                t->picture = NOTHING;
            return STAY;
        }
        switch (cell_at(t->x, t->y + 16)) {
        case 0x01: case 0x05: case 0x06: case 0x07: case 0x13: case 0x18: case 0x19: case 0x1A:
        case 0x3F: case 0x40: case 0x41: case 0x42: case 0x55: case 0x73: case 0x7B: case 0x9B:
            break;
        default:
            ++t->y;
            return STAY;
        }
    }
    if (st.items_left) {
        st.slip_wait = (st.slip_wait + 1) & 15;
        if (st.slip_wait)
            return STAY;
    }
    ++t->x;
    return STAY;
}

static uint8_t office(void)
{
    put(T(1), 0x54, 0x10, 0x31 + st.beat);
    if (touches(T(1)))
        return burst(0);
    patrol(T(2), 0x6E, 0x78, 0, 0x55);
    hurts(T(2));
    patrol(T(3), 0x87, 0x78, 0xFF, 0x55);
    hurts(T(3));
    patrol(T(4), 0x78, 0x28, 0xFF, 0x3A);
    if (touches(T(4)))
        return burst(0);
    if (st.entering)
        st.bounce = 0;
    if (++st.bounce == 24)
        st.bounce = 0;
    T(5)->y += bounce_by[st.bounce];
    patrol(T(5), 0x00, 0x48, 0, 0x2E);
    hurts(T(5));
    return slip(T(6));
}

/* --- 1: the factory. A signal goes along the machines, then the two reels roll. */
static const struct {
    uint8_t passes, from, to;           /* the machine kills between two places */
} stages[6] = {
    { 0x68, 0, 0 }, { 0x18, 0, 0 }, { 0x58, 0x23, 0x50 }, { 0x18, 0, 0 }, { 0x58, 0x52, 0x7E }, { 0x28, 0, 0 }
};

static uint8_t signal(void)
{
    uint8_t n, was;

    put(T(2), 0x70, 0x18, 0x6F);
    put(T(3), 0x80, 0x18, 0x6F);
    for (n = 0; n != 6; ++n) {
        was = st.signal[n];
        if (was == stages[n].passes)
            continue;
        ++st.signal[n];
        if (stages[n].from && was >= 7 && MONTY->x >= stages[n].from && MONTY->x < stages[n].to && MONTY->y >= 0x3B && MONTY->y < 0x49)
            return burst(1);
        return STAY;
    }
    st.reels_go = 1;
    sound(S_START);
    return STAY;
}

static uint8_t factory(void)
{
    thing_t *t = T(1);
    uint8_t was;

    t->turned ^= 0x80;                  /* the reel rolls with its back in front */
    roll(t, 0xB4, 0x78, 0x80, 0x6F);
    t->turned ^= 0x80;
    if (touches(t))
        return burst(1);
    if (st.entering) {
        st.reels_go = 0;
        memset(st.signal, 0, sizeof st.signal);
    }
    if (!st.reels_go)
        return signal();
    t = T(2);
    was = st.reels_go;
    if (was != 0x64) {
        ++st.reels_go;
        put(t, 0x80, 0x18, 0x6F + st.beat4);
        if (was >= 5 && touches(t))
            return burst(1);
        t = T(3);
        put(t, 0x70, 0x18, 0x6F + st.beat4);
        if (was >= 3 && touches(t))
            return burst(1);
        return STAY;
    }
    if (t->x < 0xEC) {
        t->x += 2;
        t->picture = 0x6F + st.beat4;
        return STAY;
    }
    was = t->y;
    if (was >= 0x50)
        return burst(1);
    t->y += 2;
    if (was < 0x38 || !touches(t))
        return STAY;
    return st.items_left ? burst(1) : go_to(2, 300);
}

/* --- 2: the copying machine. */
static uint8_t press(void)
{
    uint8_t column, row;

    if (st.press) {                     /* it goes up, and rests at the top */
        if (st.press_row == LIFT_TOP) {
            st.press_wait = refresh() | 0x10;
            st.press = 0;
        } else
            --st.press_row;
        return STAY;
    }
    if (!(--st.press_wait & 0x80))
        return STAY;
    column = (MONTY->x >> 3) + 2;
    row = MONTY->y >> 3;
    if (column >= PRESS_COLUMN && column < PRESS_COLUMN + 5 && (row == st.press_row || row + 1 == st.press_row))
        return burst(2);
    if (cells[((uint16_t)(st.press_row + 1) << 5) + PRESS_COLUMN])
        st.press = 1;
    else
        ++st.press_row;
    return STAY;
}

/* The master turns, then a cassette comes along the belt, and the piles of copies grow. */
static uint8_t copying(void)
{
    thing_t *t;

    if (st.reel != 0x3C) {
        if (++st.reel < 0x0A)
            return STAY;
        if (st.reel == 0x0A)
            sound(S_START);
        T(1)->picture = 0x6F + st.beat4;
        if (touches(T(1)))
            return burst(2);
        T(2)->picture = 0x6F + st.beat4;
        if (touches(T(2)))
            return burst(2);
        st.tape_on = 0;
        return STAY;
    }
    t = T(3);
    if (!st.tape_on) {
        put(t, 0x9A, 0x80, 0x20);
        st.tape_on = 1;
    }
    if (t->y != 0x70) {
        --t->y;
        return STAY;
    }
    if (t->x < 0xDC) {
        t->x += 2;
        return STAY;
    }
    st.reel = 1;
    t->picture = NOTHING;
    if (T(4)->picture == NOTHING) {
        put(T(4), 0xDC, 0x70, 0x21);
        put(T(5), 0xDC, 0x60, NOTHING);
    } else if (T(4)->picture != 0x24)
        ++T(4)->picture;
    else if (T(5)->picture == NOTHING)
        T(5)->picture = 0x21;
    else if (T(5)->picture != 0x24)
        ++T(5)->picture;
    else
        st.drop = 1;
    return STAY;
}

static uint8_t machine(void)
{
    uint8_t n;
    thing_t *t;

    if (press())
        return BURST;
    if (MONTY->x >= 0x5E && MONTY->x < 0xA8 && MONTY->y >= 0x70)
        return burst(2);
    if (st.entering) {
        st.reel = st.tape_on = st.drop = 0;
        st.drop_row = LIFT_TOP;
        put(T(2), 0xB8, 0x39, 0x6F);
    }
    if (st.drop) {
        if (cells[((uint16_t)(st.drop_row + 1) << 5) + DROP_COLUMN])
            return burst(2);
        ++st.drop_row;
    }
    if (!st.reel && MONTY->x == 0x2E && MONTY->y == 0x38) {
        put(T(1), 0x38, 0x38, 0x6F);
        st.reel = 1;
        st.item = NOTHING;
    }
    if (st.reel && copying())
        return BURST;
    if (T(5)->picture == 0x24) {
        if (touches(T(5)) || touches(T(4)))
            return go_to(3, 400);
    } else if ((T(5)->picture != NOTHING && touches(T(5))) || (T(4)->picture != NOTHING && touches(T(4))))
        return burst(2);
    t = T(6);
    for (n = 2; n; --n)                 /* twice as fast */
        patrol(t, 0x18, 0x28, 0, 0x49);
    if (touches(t))
        return burst(2);
    if (t->x >= 0x52)
        t->turned ^= 0x80;
    t = T(7);
    patrol(t, 0x80, 0x70, 0, 0x40);
    if (t->x >= 0xCC)
        t->turned ^= 0x80;
    return touches(t) ? burst(2) : STAY;
}

/* --- 3: the motorway, in three levels. */
static uint8_t level_ends(void)
{
    if (MONTY->x < 0x04) {
        if (MONTY->y >= 0x09) {
            MONTY->x = 0xEA;
            MONTY->y = MONTY->y < 0x41 ? 0x08 : 0x40;
        }
    } else if (MONTY->x >= 0xEC) {
        if (MONTY->y >= 0x09 && MONTY->y < 0x41) {
            MONTY->x = 0x06;
            MONTY->y = 0x78;
        } else if (MONTY->y < 0x09) {
            MONTY->x = 0x06;
            MONTY->y = 0x40;
        } else
            return go_to(4, 500);
    }
    return STAY;
}

/* The bus stops him under a sign, and takes him along to its end of the road. */
static void bus(void)
{
    uint8_t x = MONTY->x;

    if (!(st.bus_wait & 0x80) && !(--st.bus_wait & 0x80))
        return;
    if (st.mode != M_RIDE) {
        if (st.mode || MONTY->y != 0x08)
            return;
        if (!((x >= 0x38 && x < 0x58) || (x >= 0x90 && x < 0xB0) || x >= 0xC8))
            return;
        st.mode = M_RIDE;
        st.timer = 0;
        put(T(1), 0x00, 0x08, 0x15);
        put(T(2), 0x10, 0x08, 0x16);
        put(T(3), 0x20, 0x08, 0x17);
    }
    ++T(1)->x;
    ++T(2)->x;
    if (++T(3)->x == 0xE8) {
        T(1)->picture = T(2)->picture = T(3)->picture = NOTHING;
        st.bus_wait = 0x7F;
        st.mode = M_WALK;
    }
}

/* The two that come along the middle level from its ends. */
static void from_left(thing_t *t)
{
    if (!(st.right_wait & 0x80)) {
        if (!(--st.right_wait & 0x80))
            return;
        t->x = 0x00;
        t->y = 0x40;
        t->turned = 0x80;
    }
    t->x += 4;
    if (t->x >= 0xE8) {
        t->picture = NOTHING;
        st.right_wait = refresh() | 0x14;
        return;
    }
    t->picture = 0x34 + st.beat;
    hurts(t);
}

static void from_right(thing_t *t)
{
    if (!(st.left_wait & 0x80)) {
        if (!(--st.left_wait & 0x80))
            return;
        t->x = 0xE8;
        t->y = 0x40;
        t->turned = 0;
    }
    if (!--t->x) {
        t->picture = NOTHING;
        st.left_wait = refresh() | 0x28;
        return;
    }
    t->picture = 0x18 + st.beat;
    hurts(t);
}

/* The parked car at the lowest level opens, and shuts on him. */
static uint8_t parked(thing_t *t)
{
    uint8_t half;

    if (st.door_wait) {
        --st.door_wait;
        return STAY;
    }
    if (!st.door) {
        if (MONTY->y >= 0x60 && MONTY->x >= 0x8C && MONTY->x < 0x9C)
            st.door = 1;
        return STAY;
    }
    if (MONTY->x >= 0x92 && MONTY->x < 0x98 && !st.inside) {
        st.inside = 4;
        st.mode = M_HIDDEN;
        st.timer = 0;
        t->y = MONTY->y;
    }
    if (t->y != 0x78)
        ++t->y;
    half = st.door >> 1;
    ++st.door;
    if (half < 4) {
        t->picture = 0x4F + half;
        return STAY;
    }
    t->picture = 0x55 - half;
    if (st.door != 0x0E)
        return STAY;
    if (st.inside) {
        next_room = 3;
        return RUN_OVER;
    }
    st.door = 0;
    st.door_wait = refresh() | 0x1E;
    return STAY;
}

static uint8_t motorway(void)
{
    if (st.entering) {
        put(T(6), 0x91, 0x78, 0x4F);
        st.bus_wait = 0x40;
        st.right_wait = st.left_wait = st.door_wait = st.door = st.inside = 0;
    }
    if (level_ends())
        return GO;
    bus();
    from_left(T(4));
    from_right(T(5));
    return parked(T(6));
}

/* --- 4: the magazine. The pile is copied, and the last copy is the one to catch. */
static uint8_t copies(void)
{
    uint8_t *from = &T(1)->picture, *arm = &T(2)->picture, *to = &T(3)->picture;

    if (st.copies_go) {
        if (!--st.copies_go)
            return burst(4);
        if (!touches(T(3)))
            return STAY;
        return st.items_left ? burst(4) : go_to(5, 600);
    }
    if (st.copies_wait) {
        --st.copies_wait;
        return STAY;
    }
    if (*arm == 0x0A)
        *from = *from == 0x21 ? NOTHING : *from - 1;
    if (++*arm == 0x0E) {
        if (*to == NOTHING)
            *to = 0x24;
        ++*to;
    }
    if (*arm == 0x12) {
        *arm = 0x0A;
        st.copies_wait = 0x28;
        if (*from == NOTHING)
            st.copies_go = 0x64;
    }
    return STAY;
}

static uint8_t magazine(void)
{
    if (st.entering) {
        st.copies_go = 0;
        st.copies_wait = 0x64;
        put(T(1), 0x98, 0x20, 0x24);
        put(T(2), 0xA8, 0x20, 0x0A);
        put(T(3), 0xB8, 0x30, NOTHING);
    }
    put(T(4), 0x88, 0x20, 0x29 + st.beat);
    roll(T(5), 0x30, 0x28, 0, 0x43);
    hurts(T(5));
    patrol(T(6), 0x82, 0x78, 0x80, 0x3D);
    hurts(T(6));
    patrol(T(7), 0xE0, 0x30, 0x80, 0x4C);
    hurts(T(7));
    return copies();
}

/* --- 5: the street. The magazines go one by one to the newsagent. */
static void car_new(car_t *c)
{
    uint8_t r;

    c->wait = (refresh() & 0x1F) | 1;
    c->picture = car_picture[refresh() & 7];
    r = refresh() & 7;
    c->speed = r >> 1 | (r & 1 ? 0x80 : 0);
}

static uint8_t traffic(void)
{
    car_t *c;
    thing_t *t;
    uint8_t n, lane, by;

    if (st.entering)
        for (n = CARS, c = st.cars; n; --n, ++c)
            car_new(c);
    for (n = CARS, c = st.cars, t = T(1); n; --n, ++c, ++t) {
        if (c->wait) {
            if (!--c->wait) {
                lane = (c->speed & 3) << 3;
                if (c->speed & 0x80) {
                    t->turned = 0;
                    t->x = 0xEE;
                    t->y = 0x60 - lane;
                } else {
                    t->turned = 0x80;
                    t->x = 0x00;
                    t->y = 0x28 + lane;
                }
            }
            t->picture = NOTHING;
            continue;
        }
        if (touches(t))
            return burst(5);
        by = (c->speed & 7) + 1;
        if (c->speed & 0x80 ? t->x < by : t->x + by >= 0xEF) {
            car_new(c);
            put(t, 0, 0, NOTHING);
            continue;
        }
        if (c->speed & 0x80)
            t->x -= by;
        else
            t->x += by;
        t->picture = c->picture + st.beat;
    }
    return STAY;
}

static uint8_t street(void)
{
    thing_t *t;

    if (traffic())
        return BURST;
    if (st.entering) {
        st.carrying = 0;
        put(T(6), 0x10, 0x70, 0x28);
        put(T(7), 0xD0, 0x26, NOTHING);
        return STAY;
    }
    st.item = st.carrying ? 0x25 : NOTHING;
    if (!st.carrying) {
        t = T(6);
        if (touches(t)) {
            st.carrying = 1;
            t->picture = t->picture == 0x25 ? NOTHING : t->picture - 1;
            sound(S_TAKE);
        }
        return STAY;
    }
    t = T(7);
    if (!touches(t))
        return STAY;
    st.carrying = 0;
    if (t->picture == NOTHING) {
        t->picture = 0x25;
        return STAY;
    }
    if (++t->picture != 0x28)
        return STAY;
    st.score += 1000;
    return WON;
}

uint8_t room_rules(void)
{
    switch (st.room) {
    case 0:
        return office();
    case 1:
        return factory();
    case 2:
        return machine();
    case 3:
        return motorway();
    case 4:
        return magazine();
    default:
        return street();
    }
}
