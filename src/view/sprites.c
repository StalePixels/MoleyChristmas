/* Everything that moves or goes away, as hardware sprites. The lowest number is in front. */
#include <string.h>

#include "view.h"

/* The sprites, by number. */
#define S_THINGS 0              /* 8: the last thing is in front, Monty is behind them all */
#define S_ITEMS  8              /* 8 */
#define S_LIFTS  16             /* 12: two presses, 3 high and 2 wide */
#define S_BELT   28             /* 5 */
#define S_LIVES  33             /* 5 */
#define S_ITEM   38
#define S_NEEDLE 39             /* 2 */

/* Patterns with a place of their own. The others get one when a room first shows them. */
#define P_NEEDLE 0              /* 2 */
#define P_ITEM   2
#define P_BELT   3
#define P_FIRST  4

#define HIDDEN   0x40
#define VISIBLE  0xC0
#define MIRROR   0x08
#define NONE     0xFF

uint8_t burst, nobody;
static uint8_t cast_of[0xC0];           /* for each picture of the original, or NONE */
static uint8_t slot_of[128], slots;     /* for each pattern, or NONE */
static uint8_t last_x[THINGS], last_y[THINGS], last_press, last_drop;
static uint8_t gauge_seen, item_seen, fresh;

static const struct {
    uint8_t first, count;
} runs[CAST_RUN_COUNT] = CAST_RUNS;

static void upload(uint8_t slot, uint8_t cast)
{
    upload_t *u;

    if (show.uploads == UPLOADS) {
        pattern_put(slot, cast);
        return;
    }
    u = &show.upload[show.uploads++];
    u->slot = slot;
    u->cast = cast;
}

static uint8_t slot(uint8_t cast)
{
    uint8_t s = slot_of[cast];

    if (s != NONE)
        return s;
    if (slots == 64) {
        memset(slot_of, NONE, sizeof slot_of);
        slots = P_FIRST;
    }
    s = slot_of[cast] = slots++;
    upload(s, cast);
    return s;
}

static void place(sprite_t *s, uint8_t x, uint8_t y, uint8_t flags, uint8_t pattern)
{
    uint16_t to = x + 32;

    s->x = (uint8_t)to;
    s->y = y + 32;
    s->flags = flags | (uint8_t)(to >> 8);
    s->pattern = pattern | VISIBLE;
    s->high = 0;
}

static void still(uint8_t n, uint8_t x, uint8_t y, uint8_t flags, uint8_t pattern)
{
    place(&show.full[n], x, y, flags, pattern);
    show.half[n] = show.full[n];
}

static void hide(uint8_t n)
{
    show.half[n].pattern = show.full[n].pattern = HIDDEN;
}

/* Half way from a to b, but a jump to another place has no middle. */
static uint8_t between(uint8_t a, uint8_t b)
{
    uint8_t d = a > b ? a - b : b - a;

    return d > 12 ? b : (uint8_t)(((uint16_t)a + b) >> 1);
}

static void things(void)
{
    const thing_t *t = st.things;
    uint8_t n, s, picture, p, flags;

    for (n = 0; n != THINGS; ++n, ++t) {
        s = S_THINGS + THINGS - 1 - n;
        picture = t->picture;
        if (!n && burst)
            picture = burst == 4 ? NOTHING : 0xB0 + burst - 1;
        if (nobody || cast_of[picture] == NONE) {
            hide(s);
            continue;
        }
        p = slot(cast_of[picture]);
        flags = t->turned & 0x80 ? 0 : MIRROR;
        if (fresh || show.full[s].pattern == HIDDEN) {
            last_x[n] = t->x;
            last_y[n] = t->y;
        }
        place(&show.half[s], between(last_x[n], t->x), between(last_y[n], t->y), flags, p);
        place(&show.full[s], t->x, t->y, flags, p);
        last_x[n] = t->x;
        last_y[n] = t->y;
    }
}

/* What there is to take goes through four sets of colours, one after the other. */
static void items(void)
{
    const item_t *i = st.items;
    uint8_t n;

    for (n = 0; n != ITEMS; ++n, ++i)
        if (i->on)
            still(S_ITEMS + n, i->x, i->y, (uint8_t)(((st.passes >> 1) + n) & 3) << 4,
                  slot(C_ITEM + cells[((uint16_t)i->y << 2) + (i->x >> 3)] - 0xEC));
        else
            hide(S_ITEMS + n);
}

/* One of the two halves of a press, with its lower edge at y. The rods go up to LIFT_TOP. */
static void lift_at(sprite_t *s, uint8_t x, uint8_t y)
{
    uint8_t part = C_END, rows, high = y - (LIFT_TOP << 3), n, side, cast;

    for (n = 3; n; --n) {
        rows = high < 16 ? high : 16;
        y -= 16;
        for (side = 0; side != 2; ++side, ++s) {
            if (!rows) {
                s->pattern = HIDDEN;
                continue;
            }
            if (rows == 16)
                cast = part + side;
            else if (part == C_END)
                cast = C_PARTS - 4 + (rows >> 1) + side;        /* 8 or 12 rows */
            else
                cast = C_PARTS + 2 + (rows >> 1) + side;        /* 4, 8 or 12 rows */
            place(s, x + (side << 4), y, 0, slot(cast));
        }
        part = C_ROD;
        high -= rows;
    }
}

static void lift(uint8_t n, uint8_t column, uint8_t row, uint8_t *last)
{
    uint8_t to = (row + 1) << 3, from = fresh ? to : *last;

    lift_at(&show.half[n], column << 3, (uint8_t)(((uint16_t)from + to) >> 1));
    lift_at(&show.full[n], column << 3, to);
    *last = to;
}

/* The top of the belt goes to the right and its lower side back. It moves a pixel each pass. */
static void belt(uint8_t x, uint8_t y, uint8_t width)
{
    uint8_t n, k, *row;

    ZXN_WRITE_MMU7(PAGE_CAST + (C_TURN >> 5));
    row = WIN7 + ((uint16_t)(C_TURN & 31) << 8);
    k = row[15];
    memmove(row + 1, row, 15);
    row[0] = k;
    row += 32;
    k = row[0];
    memmove(row, row + 1, 15);
    row[15] = k;
    upload(P_BELT, C_TURN);
    for (n = 0; n != 5; ++n) {
        k = n << 4;
        if (k + 16 > width)
            k = width - 16;
        still(S_BELT + n, x + k, y, 0, P_BELT);
    }
}

static void panel(void)
{
    uint8_t n;

    for (n = 0; n != 5; ++n)
        if (!(st.lives & 0x80) && n < st.lives)
            still(S_LIVES + n, 8 + 24 * n, 168, 0, slot(0));
        else
            hide(S_LIVES + n);
    if (cast_of[st.item] == NONE)
        hide(S_ITEM);
    else {
        if (st.item != item_seen)
            upload(P_ITEM, cast_of[st.item]);
        still(S_ITEM, 152, 168, 0, P_ITEM);
    }
    item_seen = st.item;
    n = (st.energy & 0x80 ? 0 : st.energy >> 4) << 1;
    if (n != gauge_seen) {
        gauge_seen = n;
        upload(P_NEEDLE, cast_of[0x90 + n]);
        upload(P_NEEDLE + 1, cast_of[0x91 + n]);
    }
    still(S_NEEDLE, 208, 160, 0, P_NEEDLE);
    still(S_NEEDLE + 1, 224, 160, 0, P_NEEDLE + 1);
}

void sprites_pass(void)
{
    uint8_t n;

    things();
    items();
    if (st.room == 2) {
        lift(S_LIFTS, PRESS_COLUMN, st.press_row, &last_press);
        lift(S_LIFTS + 6, DROP_COLUMN, st.drop_row, &last_drop);
        belt(176, 128, 72);
    } else {
        for (n = S_LIFTS; n != S_BELT; ++n)
            hide(n);
        if (st.room == 1)
            belt(152, 40, 80);
        else
            for (n = S_BELT; n != S_LIVES; ++n)
                hide(n);
    }
    panel();
    fresh = 0;
}

void sprites_room(void)
{
    sprites_off();
    memset(slot_of, NONE, sizeof slot_of);
    slots = P_FIRST;
    gauge_seen = item_seen = NONE;
    fresh = 1;
}

/* The lower rows of a pattern, with nothing above them. */
static void part(uint8_t to, uint8_t from, uint8_t rows)
{
    uint8_t *p;
    uint16_t above = (uint16_t)(16 - rows) << 4;

    ZXN_WRITE_MMU2(PAGE_CAST + (from >> 5));
    ZXN_WRITE_MMU7(PAGE_CAST + (to >> 5));
    p = WIN7 + ((uint16_t)(to & 31) << 8);
    memcpy(p, WIN2 + ((uint16_t)(from & 31) << 8), 256);
    if (above)
        memset(p, CLEAR, above);
}

void sprites_start(void)
{
    uint8_t n, k, cast = 0;

    memset(cast_of, NONE, sizeof cast_of);
    for (n = 0; n != CAST_RUN_COUNT; ++n)
        for (k = 0; k != runs[n].count; ++k)
            cast_of[runs[n].first + k] = cast++;
    for (n = 0; n != 2; ++n) {
        part(C_PARTS + n, C_END + n, 8);
        part(C_PARTS + 2 + n, C_END + n, 12);
        part(C_PARTS + 4 + n, C_ROD + n, 4);
        part(C_PARTS + 6 + n, C_ROD + n, 8);
        part(C_PARTS + 8 + n, C_ROD + n, 12);
    }
    part(C_TURN, C_BELT, 16);
    memset(&show, 0, sizeof show);
    for (n = 0; n != SPRITES; ++n)
        hide(n);
    show.layer = PAGE_TITLE >> 1;
    ZXN_NEXTREG(REG_SPRITE_TRANSPARENCY_INDEX, CLEAR);
    /* sprites on, the lowest number in front, over Layer 2 */
    ZXN_NEXTREG(REG_SPRITE_LAYER_SYSTEM, 0x41);
}
