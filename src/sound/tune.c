/* A player for the format of the original's tune. docs/map.md describes the format.
 *
 * Each of the three voices has its own row of pairs: a note and its length, or a command and
 * its value. The row of the first voice says when the tune ends. */
#include <string.h>

#include "sound/tune.h"

#define PITCHES 0x066D          /* 12 words, the lowest octave */
#define SHAPES  0x06BD          /* 16 pairs: how much, and for how long */
#define SONG    0x075B

enum { ATTACK, DECAY, HOLD };
enum { SLIDE_NONE, SLIDE_TO_NOTE, SLIDE_DOWN = 3 };

typedef struct {
    uint8_t ticks;              /* of the note that sounds */
    uint8_t part, slide;
    uint8_t noise;              /* the voice is noise, and its pitch is that of the note */
    uint8_t peak, attack, decay, sustain;
    uint8_t attack_time, decay_time, part_time;
    uint8_t volume;
    uint8_t delay_first, delay; /* before slides and vibrato */
    uint8_t beat, depth;        /* of the vibrato */
    uint16_t pitch, last;
    uint8_t slide_by, transpose;
    uint8_t to;                 /* each note slides to one that is this much higher */
    uint16_t at, again, again_outer;
    uint8_t times, times_outer;
} voice_t;

static voice_t voices[3];
static uint8_t playing, mixer;
static uint16_t song_end;

static uint16_t word(uint16_t at)
{
    return tune_data[at] | (uint16_t)tune_data[at + 1] << 8;
}

static uint16_t pitch_of(uint8_t note)
{
    uint8_t octave = 0;
    uint16_t p;

    for (; note >= 12; note -= 12)
        ++octave;
    p = word(PITCHES + (note << 1));
    for (; octave; --octave)
        p >>= 1;
    return p;
}

static void command(voice_t *v, uint8_t what, uint8_t with)
{
    uint8_t n;
    const uint8_t *shape;

    switch (what) {
    case 1:
        if (with & 0x80)
            v->peak = with & 15;
        else
            voices[0].peak = voices[1].peak = voices[2].peak = with & 15;
        break;
    case 2:
        shape = tune_data + SHAPES;
        n = (with >> 4) << 1;
        v->attack = shape[n] & 15;
        v->attack_time = shape[n + 1];
        n = (with & 15) << 1;
        v->decay = shape[n] & 15;
        n = shape[n + 1] - 1;
        v->decay_time = n ? n : 1;
        v->part_time = 1;
        break;
    case 3:
        v->noise = with;
        break;
    case 9:
        v->delay_first = with >> 1;
        break;
    case 10:
        v->sustain = with >> 4;
        break;
    case 11:
        v->depth = (uint8_t)~with >> 6;
        break;
    case 13:
        v->slide_by = (with << 1) + 3;
        break;
    case 15:
        v->slide = with & 7;
        break;
    case 16:                            /* the inner loop, and where it starts */
        if (!v->times)
            v->times = with;
        if (--v->times)
            v->at = v->again;
        break;
    case 17:
        v->again = v->at;
        break;
    case 18:                            /* the outer loop */
        if (!v->times_outer)
            v->times_outer = with;
        if (--v->times_outer)
            v->at = v->again_outer;
        break;
    case 19:
        v->again_outer = v->at;
        break;
    case 20:
        v->transpose = with;
        break;
    case 25:
        v->to = with;
        break;
    }
}

/* Goes on in the row to the next note. 0: the tune has ended. */
static uint8_t next(voice_t *v)
{
    uint8_t what, with;

    while (!v->ticks) {
        what = tune_data[v->at];
        with = tune_data[v->at + 1];
        if (what && what < 0x80)
            command(v, what, with);
        else {
            if (what && v->to)
                v->last = pitch_of((uint8_t)((what & 0x7F) + v->to));
            v->pitch = what ? pitch_of((uint8_t)((what & 0x7F) + v->transpose)) : 0;
            if (with == 0xFF)           /* the pitch that a slide goes to */
                v->last = v->pitch;
            else {
                v->ticks = with >> 1;
                v->volume = 0;
                v->delay = v->delay_first;
                v->part = ATTACK;
                v->part_time = 1;
            }
        }
        v->at += 2;
        if (v == voices && v->at >= song_end)
            return 0;
    }
    return 1;
}

static void shape(voice_t *v)
{
    uint8_t low;

    if (v->part == HOLD || --v->part_time)
        return;
    if (v->part == ATTACK) {
        v->part_time = v->attack_time;
        v->volume += v->attack;
        if (v->volume >= v->peak) {
            v->part = DECAY;
            v->volume = v->peak;
            v->part_time = 1;
        }
        return;
    }
    v->part_time = v->decay_time;
    low = v->peak < v->sustain ? v->peak : v->sustain;
    if (v->volume < v->decay || (uint8_t)(v->volume - v->decay) < low) {
        v->part = HOLD;
        v->volume = low;
    } else
        v->volume -= v->decay;
}

static void slide(voice_t *v)
{
    uint8_t by = v->slide_by;

    if (v->delay)
        return;
    if (v->slide == SLIDE_DOWN)
        v->pitch -= by;
    else if (v->slide != SLIDE_TO_NOTE)
        v->pitch += by;
    else if (v->pitch > v->last) {
        v->pitch -= by;
        if (v->pitch < v->last)
            v->pitch = v->last;
    } else if (v->pitch < v->last) {
        v->pitch += by;
        if (v->pitch >= v->last)
            v->pitch = v->last;
    }
}

static void sound_voice(uint8_t n)
{
    voice_t *v = &voices[n];
    uint16_t p;
    uint8_t tone = 1 << n, low;

    --v->ticks;
    if (v->delay)
        --v->delay;
    else
        ++v->beat;
    shape(v);
    if (v->slide)
        slide(v);
    p = v->pitch;
    if (!v->delay && v->beat & 1) {     /* the vibrato changes the low byte only */
        low = (uint8_t)p;
        low = v->beat & 2 ? low + v->depth : low - v->depth;
        p = (p & 0xFF00) | low;
    }
    mixer = (mixer & ~tone) | tone << 3;
    if (!v->pitch)
        v->volume = 0;
    if (v->noise) {
        if (v->pitch)
            mixer &= ~(tone << 3);
        mixer |= tone;
    }
    low = n << 1;
    ay(low, (uint8_t)p);
    ay(low + 1, p >> 8);
    ay(8 + n, v->volume);
    if (v->noise)
        ay(6, (uint8_t)(p >> 6));
    low = mixer | 0x80;
    ay(7, low == 0xA1 ? 0xAA : low);
}

static void start(void)
{
    uint16_t first = SONG + 4;

    memset(voices, 0, sizeof voices);
    song_end = first + word(SONG);
    voices[0].at = first;
    voices[1].at = song_end;
    voices[2].at = first + word(SONG + 2);
    playing = 1;
}

void tune_tick(void)
{
    uint8_t n;

    if (!playing) {
        start();
        return;
    }
    for (n = 0; n != 3; ++n)
        if (next(&voices[n]))
            sound_voice(n);
        else {
            playing = 0;
            ay(8, 0);
            ay(9, 0);
            ay(10, 0);
        }
}
