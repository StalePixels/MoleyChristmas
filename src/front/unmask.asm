; The mask of a picture over the original's pixels.

SECTION BANK_12_L

PUBLIC _unmask

; void unmask(uint8_t *to, const uint8_t *from, uint16_t bytes) __z88dk_callee __preserves_regs(iyl,iyh)
; for (; bytes; --bytes, ++from)
;     for (bit = 0x80; bit; bit >>= 1, ++to)
;         if (*from & bit)
;             *to ^= 0xFF;
_unmask:
    pop af
    pop hl
    pop de
    pop bc
    push af
unmask_byte:
    ld a,(de)
    inc de
    push bc
    ld c,a
    REPT 8
    rl c
    sbc a,a
    xor (hl)
    ld (hl),a
    inc hl
    ENDR
    pop bc
    dec bc
    ld a,b
    or c
    jr nz,unmask_byte
    ret
