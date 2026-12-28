/* The calls into this page, in the form that sp_far8_ptr takes. */
#include "game.h"

void *rules_do(void *what)
{
    uint8_t r = 0;

    switch ((uint8_t)(uint16_t)what) {
    case DO_LOAD:
        rules_load();
        break;
    case DO_NEW:
        rules_new();
        break;
    case DO_PASS:
        r = rules_pass();
        break;
    case DO_GO_ON:
        r = rules_go_on();
        break;
    }
    return (void *)(uint16_t)r;
}
