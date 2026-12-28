/* Great Wroggi. Handle both Baggi host forms and the small companion on 11276.
 * The final variant write is shared with Purple Ludroth. See Venom4/src/venom.py. */
#include "prewater_em.h"

const struct pw_notes em085_13_notes PW_DATA(notes) = {
    .name = 289, .id = 0xd55, .type = 4, .stars = 3, .entry = 254,
    .unused = 0xffff, .flags = 3, .size = 1, .crown = 1
};

const struct pw_tally em085_13_tallies[] PW_DATA(tallies) = {
    { 11276, 0x255, 0xd55 },
    { 11276, 0x55, 0xd55 },
};

PW_ARM(0x17f234,
    "movw r3,#0x1022\n"
    "cmp r2,r3\n"
    "cmpne r2,#85\n"
    "movw r3,#0x255\n"
    "cmpne r2,r3\n"
    "bne pw_check_uroktor\n"
    "bic r1,r1,#0xf00\n"
    "orr r1,r1,#0xd00\n"
    "str r1,[r4,#12]\n"
    "b pw_request_done\n"
);
