/* The loads, the title and the ending. */
#include <string.h>
#include <arch/zxn.h>
#include <intrinsic.h>

#include "file/file.h"
#include "game.h"
#include "cast.h"

#define REG_DISPLAY 0x69        /* display control 1. z88dk has no name for it */
#define I_WORDS 248             /* view.h */
#define I_LAMPS 200             /* the 7 lamps on the tree, 3 steps each */

/* --- the loads --------------------------------------------------------------- */

/* The card gave no data after the start-up: nothing can go on. */
static void failed(void)
{
    ZXN_NEXTREG(REG_FALLBACK_COLOR, 0xE0);
    for (;;)
        ;
}

/* unmask.asm: `from` has 8 pixels in each byte. Where one is set, the byte of the mask turns
 * over. */
void unmask(uint8_t *to, const uint8_t *from, uint16_t bytes) __z88dk_callee __preserves_regs(iyl,iyh);

/* The original's picture, one bit for each pixel, is in PAGE_PLAIN. The mask comes from the
 * card, to `page` on. Both go on for `rows` rows of 32 bytes. */
static void picture_load(uint8_t page, uint16_t rows, uint16_t at)
{
    uint16_t n;

    for (; rows; rows -= n) {
        n = rows < 32 ? rows : 32;
        ZXN_WRITE_MMU3(page++);
        if (sp_nex_data_read(WIN3, n << 8) != n << 8)
            failed();
        ZXN_WRITE_MMU7(PAGE_PLAIN);
        unmask(WIN3, WIN7 + at, n << 5);
        at += n << 5;
    }
}

/* A picture that the original makes of characters. */
static void plain_room(uint16_t map, uint16_t letters, uint8_t rows)
{
    uint8_t r, c, y, line[32], bits[8], *to = WIN7;

    ZXN_WRITE_MMU7(PAGE_PLAIN);
    for (r = rows; r; --r, to += 224) {
        orig_copy(line, map, 32);
        map += 32;
        for (c = 0; c != 32; ++c, ++to) {
            memset(bits, 0, 8);
            if (line[c])
                orig_copy(bits, letters + ((uint16_t)(line[c] - 1) << 3), 8);
            for (y = 0; y != 8; ++y)
                to[(uint16_t)y << 5] = bits[y];
        }
    }
}

/* The title: 768 attributes, then 8 bytes for each cell with bit 7 in its attribute. */
static void plain_title(void)
{
    uint8_t r, c, y, line[32], bits[8], *to = WIN7;
    uint16_t map = 0xA564, from = 0xA864;

    ZXN_WRITE_MMU7(PAGE_PLAIN);
    for (r = 24; r; --r, to += 224) {
        orig_copy(line, map, 32);
        map += 32;
        for (c = 0; c != 32; ++c, ++to) {
            memset(bits, 0, 8);
            if (line[c] & 0x80) {
                orig_copy(bits, from, 8);
                from += 8;
            }
            for (y = 0; y != 8; ++y)
                to[(uint16_t)y << 5] = bits[y];
        }
    }
}

/* The panel is the lowest third of a screen, in the order of the screen. Its first 16 rows
 * do not show. */
static void plain_panel(void)
{
    uint8_t y;

    ZXN_WRITE_MMU7(PAGE_PLAIN);
    for (y = 0; y != 48; ++y)
        orig_copy(WIN7 + ((uint16_t)y << 5), 0xB540 + ((uint16_t)(y & 7) << 8) + ((uint16_t)(y >> 3) << 5), 32);
}

/* The patterns: 16 bytes for the left half, then 16 for the right. */
static void plain_cast(void)
{
    static const struct {
        uint8_t first, count;
    } runs[CAST_RUN_COUNT] = CAST_RUNS;
    static const uint8_t characters[C_DRAWN - C_ITEM][4] = {        /* two above two */
        { 0xEC, 0, 0, 0 }, { 0xED, 0, 0, 0 }, { 0xEE, 0, 0, 0 }, { 0xEF, 0, 0, 0 }, { 0x55, 0x55, 0, 0 },
        { 0xF4, 0xF5, 0xF7, 0xF8 }, { 0xF6, 0, 0xF9, 0 }, { 0xF4, 0xF5, 0xF4, 0xF5 }, { 0xF6, 0, 0xF6, 0 }
    };
    uint8_t n, k, y, bits[32], *to = WIN7;

    ZXN_WRITE_MMU7(PAGE_PLAIN);
    for (n = 0; n != CAST_RUN_COUNT; ++n)
        for (k = 0; k != runs[n].count; ++k) {
            orig_copy(bits, 0xC000 + ((uint16_t)(runs[n].first + k) << 5), 32);
            for (y = 0; y != 16; ++y) {
                *to++ = bits[y];
                *to++ = bits[y + 16];
            }
        }
    for (n = 0; n != C_DRAWN - C_ITEM; ++n, to += 16)
        for (k = 0; k != 4; ++k) {
            memset(bits, 0, 8);
            if (characters[n][k])
                orig_copy(bits, 0xD7F8 + ((uint16_t)characters[n][k] << 3), 8);
            for (y = 0; y != 8; ++y)
                to[(y << 1) + (k & 1)] = bits[y];
            if (k == 1)
                to += 16;
        }
}

static void layer_show(uint8_t page, uint8_t picture)
{
    const uint8_t *p = WIN7 + ((uint16_t)picture << 9);
    uint16_t n;

    ZXN_WRITE_MMU7(PAGE_PALETTES);
    intrinsic_di();
    ZXN_NEXTREG(REG_PALETTE_CONTROL, 0x10);
    ZXN_NEXTREG(REG_PALETTE_INDEX, 0);
    for (n = 512; n; --n)
        ZXN_NEXTREGA(REG_PALETTE_VALUE_16, *p++);
    show.layer = page >> 1;
    show.palette = 0;
    ZXN_NEXTREGA(REG_LAYER_2_RAM_PAGE, page >> 1);
}

void *front_load(void)
{
    uint8_t n;

    if (load_group(GROUP_MAIN) != SPO_OK || sp_nex_data_seek(-(uint32_t)ART_SIZE))
        failed();
    ZXN_WRITE_MMU3(PAGE_PALETTES);
    if (sp_nex_data_read(WIN3, 4096) != 4096)
        failed();
    plain_title();
    picture_load(PAGE_TITLE, 192, 0);
    ZXN_NEXTREG(REG_GLOBAL_TRANSPARENCY_COLOR, 0xE3);
    ZXN_NEXTREG(REG_FALLBACK_COLOR, 0);
    layer_show(PAGE_TITLE, SHOW_TITLE);
    ZXN_NEXTREG(REG_DISPLAY, 0x80);     /* Layer 2 on */
    plain_room(0x6D80, 0xF800, 24);
    picture_load(PAGE_END, 192, 0);
    for (n = 0; n != ROOMS; ++n) {
        plain_room(0x6000 + (uint16_t)n * 576, 0xD800, 18);
        picture_load(PAGE_ROOMS + 5 * n, 144, 0);
    }
    plain_panel();
    /* 16 rows of the panel go after the 144 of each room, and the rest has a page */
    ZXN_WRITE_MMU3(PAGE_ROOMS + 4);
    if (sp_nex_data_read(WIN3 + 4096, 4096) != 4096)
        failed();
    ZXN_WRITE_MMU7(PAGE_PLAIN);
    unmask(WIN3 + 4096, WIN7, 512);
    for (n = 1; n != ROOMS; ++n) {
        ZXN_WRITE_MMU7(PAGE_ROOMS + 5 * n + 4);
        memcpy(WIN7 + 4096, WIN3 + 4096, 4096);
    }
    picture_load(PAGE_PANEL, 32, 512);
    plain_cast();
    picture_load(PAGE_CAST, C_DRAWN, 0);
    if (load_palette(SET_CAST, RPC_SELECT_SPRITES_PALETTE_0) != SPO_OK)
        failed();
    return 0;
}

/* --- a text that goes by ------------------------------------------------------- */

static uint16_t text_first, text_at;
static uint8_t text_step;

/* A step of a pixel: 8 rows of `width` bytes go to the left, and the next column of the
 * letter comes in at the right. */
static void scroll(uint8_t page, uint8_t *at, uint8_t width)
{
    uint8_t y, bit, c;
    const uint8_t *from;

    if (!(text_step & 7)) {
        ++text_at;
        if (!orig_get(text_at))
            text_at = text_first;
    }
    c = orig_get(text_at);
    from = (const uint8_t *)0x3C00 + ((uint16_t)c << 3);
    bit = 0x80 >> (text_step & 7);
    ++text_step;
    ZXN_WRITE_MMU2(page);
    for (y = 0; y != 8; ++y, at += 256) {
        memmove(at, at + 1, width);
        at[width] = *from++ & bit ? (y == 7 ? I_WORDS + 6 : I_WORDS + y) : I_WORDS + 7;
    }
}

static void text_start(uint16_t first)
{
    text_first = first;
    text_at = first - 1;
    text_step = 0;
}

static void text_clear(uint8_t page, uint8_t *at)
{
    ZXN_WRITE_MMU2(page);
    memset(at, I_WORDS + 7, 2048);
}

/* --- the title --------------------------------------------------------------- */

void *front_title(void)
{
    wait_ticks(2);                      /* the interrupt has no more sprites to send */
    text_clear(PAGE_TITLE + 5, WIN2 + (24 << 8));
    layer_show(PAGE_TITLE, SHOW_TITLE);
    sprites_off();                      /* and the interrupt is on again */
    text_start(0xA111);
    while (!(controls() & K_JUMP)) {
        wait_ticks(1);
        scroll(PAGE_TITLE + 5, WIN2 + (24 << 8) + 8, 239);
    }
    return 0;
}

/* --- the ending -------------------------------------------------------------- */

void *front_end(void)
{
    static const uint8_t bright[8] = { 0xE0, 0xFC, 0x1C, 0x1F, 0xE7, 0xFF, 0xF0, 0x5F };
    uint8_t n, c, was = 1;

    wait_ticks(2);
    text_clear(PAGE_END + 2, WIN2);
    layer_show(PAGE_END, SHOW_END);
    sprites_off();
    text_start(0x8391);
    for (;;) {
        wait_ticks(1);
        scroll(PAGE_END + 2, WIN2, 255);
        if (!(text_step & 3)) {         /* the lamps, each in a colour of its own */
            intrinsic_di();
            ZXN_NEXTREG(REG_PALETTE_CONTROL, 0x10);
            ZXN_NEXTREG(REG_PALETTE_INDEX, I_LAMPS);
            for (n = 0; n != 7; ++n) {
                c = bright[refresh() & 7];
                ZXN_NEXTREGA(REG_PALETTE_VALUE_8, c & 0x6D);
                ZXN_NEXTREGA(REG_PALETTE_VALUE_8, c);
                ZXN_NEXTREGA(REG_PALETTE_VALUE_8, c | 0x92);
            }
            intrinsic_ei();
        }
        n = keys_any();
        if (!n)
            was = 0;
        else if (!was)
            return 0;
    }
}
