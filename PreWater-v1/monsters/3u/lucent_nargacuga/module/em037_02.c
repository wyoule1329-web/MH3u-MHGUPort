/* Lucent Nargacuga. Archive 02 uses Notes key 0xd25. Only quest 11369 changes the
 * Nargacuga and Tower requests here. See Lucent-v5/src/runtime.py, extend. */
#include "prewater_em.h"

const struct pw_notes em037_02_notes PW_DATA(notes) = {
    .name = 288, .id = 0xd25, .type = 11, .stars = 7, .entry = 257,
    .unused = 0xffff, .flags = 3, .size = 1, .crown = 1
};

const struct pw_tally em037_02_tallies[] PW_DATA(tallies) = {
    { 11369, 0x25, 0xd25 },
};

PW_ARM(0x178834,
    "movw r1,#11369\n"
    "cmp r0,r1\n"
    "bne 2f\n"
    "ldr r0,[r4,#12]\n"
    "cmp r6,#48\n"
    "bne 1f\n"
    "uxth r1,r0\n"
    "cmp r1,#37\n"
    "orreq r0,r0,#0x200\n"
    "b 3f\n"
    "1: cmp r0,#34\n"
    "moveq r0,#39\n"
    "3: str r0,[r4,#12]\n"
    "2:\n"
);
