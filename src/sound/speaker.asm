; The speaker, at 3.5 MHz. Each routine is timed in T-states, so none has a form in C.

SECTION code_user

PUBLIC _speaker_tone
PUBLIC _speaker_hiss
PUBLIC _speaker_crash

; void speaker_tone(uint8_t wait, uint8_t n) __z88dk_callee __preserves_regs(iyl,iyh)
; n times off and on. Each half is 62 T-states for each step of wait, and 45 more.
_speaker_tone:
    pop hl
    pop bc                      ; c = wait, b = n
    push hl
    ld d,c
    sla b
    xor a
tone_half:
    push bc
    ld b,d
tone_step:
    out (0xfe),a
    ex (sp),hl
    ex (sp),hl
    djnz tone_step
    xor 0x10
    pop bc
    djnz tone_half
    ret

; void speaker_hiss(void) __preserves_regs(d,h,l,iyl,iyh)
; 100 steps of 65 T-states. R chooses one of the first 64 bytes of the ROM for each.
_speaker_hiss:
    ld b,0
    ld e,100
hiss_step:
    ld a,r
    and 0x3f
    ld c,a
    ld a,(bc)
    and 0x10
    out (0xfe),a
    nop
    dec e
    jr nz,hiss_step
    ret

; void speaker_crash(void) __preserves_regs(iyl,iyh)
; The ROM from its start, a byte for each step. A step is 111 + 13 * d T-states, and d goes
; from 1 to 35: 74 steps for the first, 64 for each of the others.
_speaker_crash:
    ld hl,0
    ld de,1 * 256 + 74
crash_step:
    ld b,d
crash_grow:
    djnz crash_grow
    ld b,4
crash_same:
    djnz crash_same
    ld a,(hl)
    inc hl
    and 0x10
    out (0xfe),a
    nop
    ld a,0
    dec e
    jr nz,crash_step
    ld e,64
    inc d
    ld a,d
    cp 36
    jr nz,crash_step
    ret
