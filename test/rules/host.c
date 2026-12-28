/* What src/rules/ asks for, on this computer. rules.py sets the inputs. */
#include "rules/rules.h"

uint8_t memory[65536];
uint8_t key, r_list[4096], heard[64];
uint32_t r_at, sounds;

uint8_t controls(void) { return key; }
uint8_t refresh(void) { return r_list[r_at++ & 4095]; }
uint8_t orig_get(uint16_t at) { return memory[at]; }
void orig_copy(uint8_t *to, uint16_t at, uint16_t n) { while (n--) *to++ = memory[at++]; }
void sound(uint8_t which) { heard[sounds++ & 63] = which; }
int state_size(void) { return sizeof(state_t); }
