/* The full pictures on Layer 2, their colours, the digits of the panel, and words. */
#include <intrinsic.h>

#include "view.h"

uint8_t hidden;
static uint16_t score_seen, high_seen;

void palette_write(uint8_t which, uint8_t picture)
{
    const uint8_t *p = WIN7 + ((uint16_t)picture << 9);
    uint16_t n;

    ZXN_WRITE_MMU7(PAGE_PALETTES);
    intrinsic_di();
    ZXN_NEXTREGA(REG_PALETTE_CONTROL, (show.palette ? 0x04 : 0x00) | (which ? 0x50 : 0x10));
    ZXN_NEXTREG(REG_PALETTE_INDEX, 0);
    for (n = 512; n; --n)
        ZXN_NEXTREGA(REG_PALETTE_VALUE_16, *p++);
    intrinsic_ei();
}

void glow_set(uint8_t first, uint8_t count)
{
    show.glow_first = first;
    show.glow_count = count;
}

/* The colours of the room as they are, from `first` on. */
static uint8_t room_colour(uint8_t index)
{
    ZXN_WRITE_MMU7(PAGE_PALETTES);
    return WIN7[((uint16_t)st.room << 9) + ((uint16_t)index << 1)];
}

void room_show(void)
{
    uint8_t n, to = LAYER(hidden);

    for (n = 0; n != 5; ++n)
        copy_page(to + n, PAGE_ROOMS + 5 * st.room + n);
    copy_page(to + 5, PAGE_PANEL);
    palette_write(hidden, st.room);
    show.layer = to >> 1;
    show.palette = hidden;
    hidden ^= 1;
    score_seen = high_seen = 0xFFFF;
}

/* A row of 8 pixels for each row of a letter of the ROM. */
static void letter(uint8_t page, uint8_t column, uint8_t row, uint8_t code, uint8_t ink, uint8_t paper)
{
    const uint8_t *from = (const uint8_t *)0x3C00 + ((uint16_t)code << 3);
    uint8_t *to = WIN2 + ((uint16_t)(row & 3) << 11 | column << 3);
    uint8_t y, x, bits;

    ZXN_WRITE_MMU2(page + (row >> 2));
    for (y = 0; y != 8; ++y) {
        bits = *from++;
        for (x = 8; x; --x) {
            *to++ = bits & 0x80 ? ink : paper;
            bits <<= 1;
        }
        to += 248;
        ++ink;
    }
}

/* From the left, with no zeros in front, and spaces after it. */
static void number(uint8_t column, uint16_t value)
{
    static const uint16_t tens[4] = { 1000, 100, 10, 1 };
    uint8_t n, digit, on = 0, left = 4, page = LAYER(hidden ^ 1);

    for (n = 0; n != 4; ++n) {
        digit = '0';
        while (value >= tens[n]) {
            value -= tens[n];
            ++digit;
        }
        if (digit != '0' || n == 3)
            on = 1;
        if (on) {
            letter(page, column++, 19, digit, I_PANEL_TEXT, I_PANEL_BACK);
            --left;
        }
    }
    for (; left; --left)
        letter(page, column++, 19, ' ', I_PANEL_BACK, I_PANEL_BACK);
}

void digits_pass(void)
{
    if (st.score != score_seen) {
        score_seen = st.score;
        number(7, score_seen);
    }
    if (st.high != high_seen) {
        high_seen = st.high;
        number(18, high_seen);
    }
}

void words(uint8_t column, uint8_t row, uint16_t text, uint8_t count)
{
    uint8_t page = LAYER(hidden ^ 1);

    for (; count; --count)
        letter(page, column++, row, orig_get(text++), I_WORDS, I_WORDS_BACK);
}

/* Room 1: the machine that has the signal glows, and one that had it is lit. */
void room_glow(void)
{
    uint8_t n, k, at = 0, busy = 1, c;

    if (st.room != 1)
        return;
    for (n = 0; n != 6; ++n) {
        static const uint8_t passes[6] = { 0x68, 0x18, 0x58, 0x18, 0x58, 0x28 };
        uint8_t done = st.reels_go || st.signal[n] == passes[n];

        for (k = 0; k != 4; ++k) {
            c = room_colour(I_STAGE + (n << 2) + k);
            if (done)
                c |= 0x49;
            else if (busy)
                c = room_colour(I_STAGE + (n << 2) + ((k + (st.passes >> 1)) & 3)) | (st.passes & 4 ? 0x92 : 0x00);
            show.glow[at++] = c;
        }
        if (!done)
            busy = 0;
    }
    glow_set(I_STAGE, 24);
}
