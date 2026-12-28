/* What is always there: the interrupt, the clock, the keys and the original's bytes. */
#include <arch/zxn.h>
#include <intrinsic.h>
#include <z80.h>

#include "dma/dma.h"
#include "irq/irq.h"
#include "sound/tune.h"
#include "game.h"

show_t show;
volatile uint8_t ready, late, ticks, slow_cpu;
const uint8_t *tune_data;

static uint8_t slow, part;      /* at 60 Hz, 5 frames in 6 count */
static uint8_t half;            /* the sprites are half way */
static uint8_t vectors[63];

static const uint8_t *send_from;
static uint8_t send_slot;

/* SPRITES sprites of 5 bytes, from sprite 0.
 * z80_outp(0x303B, 0); for (n = 0; n != SPRITES * 5; ++n) z80_outp(0x57, send_from[n]); */
static void sprites_send(void) __naked __preserves_regs(d,e,iyl,iyh)
{
__asm
    ld bc,0x303b
    xor a
    out (c),a
    ld hl,(_send_from)
    ld bc,41 * 5 * 256 + 0x57
    otir
    ret
__endasm;
}

/* z80_outp(0x303B, send_slot); for (n = 0; n != 256; ++n) z80_outp(0x5B, send_from[n]); */
static void pattern_send(void) __naked __preserves_regs(d,e,iyl,iyh)
{
__asm
    ld a,(_send_slot)
    ld bc,0x303b
    out (c),a
    ld hl,(_send_from)
    ld bc,0x005b
    otir
    ret
__endasm;
}

static void pattern_from(uint8_t slot, uint8_t cast)
{
    ZXN_WRITE_MMU3(PAGE_CAST + (cast >> 5));
    send_from = WIN3 + ((uint16_t)(cast & 31) << 8);
    send_slot = slot;
    pattern_send();
}

static void picture(void)
{
    uint8_t n;
    const upload_t *u;
    const uint8_t *g;

    if (half) {
        half = 0;
        send_from = (const uint8_t *)show.full;
        sprites_send();
        return;
    }
    if (!ready) {
        if (late != 255)
            ++late;
        return;
    }
    for (n = show.uploads, u = show.upload; n; --n, ++u)
        pattern_from(u->slot, u->cast);
    show.uploads = 0;
    send_from = (const uint8_t *)show.half;
    sprites_send();
    ZXN_NEXTREGA(REG_LAYER_2_RAM_PAGE, show.layer);
    /* bit 2 shows the second palette of Layer 2, and bits 6 to 4 choose the one to write */
    ZXN_NEXTREGA(REG_PALETTE_CONTROL, show.palette ? 0x54 : 0x10);
    if (show.glow_count) {
        ZXN_NEXTREGA(REG_PALETTE_INDEX, show.glow_first);
        for (n = show.glow_count, g = show.glow; n; --n)
            ZXN_NEXTREGA(REG_PALETTE_VALUE_8, *g++);
        show.glow_count = 0;
    }
    half = 1;
    ready = 0;
}

static void frame(void)
{
    uint8_t window;

    if (slow) {
        part += 5;
        if (part < 6)
            return;
        part -= 6;
    }
    ZXN_NEXTREG(REG_TURBO_MODE, 0x03);
    ++ticks;
    window = ZXN_READ_MMU3();
    picture();
    if (ticks & 1) {
        ZXN_WRITE_MMU3(DATA_MAIN + 4);
        tune_tick();
    }
    ZXN_WRITE_MMU3(window);
    if (slow_cpu)
        ZXN_NEXTREG(REG_TURBO_MODE, 0x00);
}

void machine_start(void)
{
    tune_data = WIN3;
    slow = sp_video_is_60hz();
    ay(7, 0xB8);
    ay(8, 0);
    ay(9, 0);
    ay(10, 0);
    sp_irq_im2_on((void *)(((uint16_t)vectors + 31) & 0xFFE0), frame);
}

void ay(uint8_t reg, uint8_t value)
{
    z80_outp(0xFFFD, reg);
    z80_outp(0xBFFD, value);
}

void wait_taken(void)
{
    while (ready)
        intrinsic_halt();
}

void wait_ticks(uint8_t n)
{
    uint8_t from = ticks;

    while ((uint8_t)(ticks - from) < n)
        intrinsic_halt();
}

void sprites_off(void)
{
    uint8_t n;

    intrinsic_di();
    z80_outp(0x303B, 0);
    for (n = 128; n; --n) {
        z80_outp(0x57, 0);
        z80_outp(0x57, 0);
        z80_outp(0x57, 0);
        z80_outp(0x57, 0x40);
        z80_outp(0x57, 0);
    }
    intrinsic_ei();
}

void pattern_put(uint8_t slot, uint8_t cast)
{
    uint8_t old = ZXN_READ_MMU3();

    intrinsic_di();
    pattern_from(slot, cast);
    intrinsic_ei();
    ZXN_WRITE_MMU3(old);
}

void copy_page(uint8_t to, uint8_t from)
{
    ZXN_WRITE_MMU2(from);
    ZXN_WRITE_MMU3(to);
    sp_dma_copy(WIN2, WIN3, 8192);
}

/* --- keys ------------------------------------------------------------------- */

static uint8_t row_read(uint8_t row)    /* a half row, 1 for a key that is down */
{
    return ~z80_inp((uint16_t)row << 8 | 0xFE) & 0x1F;
}

uint8_t keys_any(void)
{
    return row_read(0x00) | (z80_inp(0x001F) & 0x1F);
}

/* Z X O K SPACE, then a Kempston joystick, then a Sinclair joystick: the first with something
 * counts. Two that go against each other are nothing at all, not even a jump. */
uint8_t controls(void)
{
    uint8_t k = 0, a;

    if (row_read(0x7F) & 0x01) k |= K_JUMP;
    a = row_read(0xFE);
    if (a & 0x02) k |= K_LEFT;
    if (a & 0x04) k |= K_RIGHT;
    if (row_read(0xDF) & 0x02) k |= K_UP;
    if (row_read(0xBF) & 0x04) k |= K_DOWN;
    if (!k)
        k = z80_inp(0x001F) & 0x1F;
    if (!k) {
        a = row_read(0xEF);
        if (a & 0x01) k |= K_JUMP;
        if (a & 0x10) k |= K_LEFT;
        if (a & 0x08) k |= K_RIGHT;
        if (a & 0x02) k |= K_UP;
        if (a & 0x04) k |= K_DOWN;
    }
    if ((k & (K_LEFT | K_RIGHT)) == (K_LEFT | K_RIGHT) || (k & (K_UP | K_DOWN)) == (K_UP | K_DOWN))
        return 0;
    return k;
}

/* --- what the rules ask for ------------------------------------------------- */

uint8_t refresh(void) __naked __preserves_regs(b,c,d,e,h,iyl,iyh)
{
__asm
    ld a,r
    and 0x7f
    ld l,a
    ret
__endasm;
}

uint8_t orig_get(uint16_t at)
{
    at -= ORIG_FIRST;
    return sp_peek(at, DATA_MAIN);
}

void orig_copy(uint8_t *to, uint16_t at, uint16_t n)
{
    uint8_t old = ZXN_READ_MMU3();

    at -= ORIG_FIRST;
    while (n) {
        ZXN_WRITE_MMU3(DATA_MAIN + (uint8_t)(at >> 13));
        do
            *to++ = WIN3[at & 0x1FFF];
        while (--n && ++at & 0x1FFF);
    }
    ZXN_WRITE_MMU3(old);
}
