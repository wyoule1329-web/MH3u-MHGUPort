/* Small Wroggi. The hunt and the Coastal Volcano tour both use the small host.
 * See SandyFix/core.py for the extra tour dispatch and name branches. */
#include "prewater_em.h"

const struct pw_notes ems034_13_notes PW_DATA(notes) = {
    .name = 290, .id = 0x1d22, .type = 4, .stars = 1, .entry = 256,
    .unused = 0xffff, .flags = 2
};

const struct pw_tally ems034_13_tallies[] PW_DATA(tallies) = {
    { 11276, 0x1022, 0x1d22 },
    { 11197, 0x1022, 0x1d22 },
};

PW_ARM(0x182a60,
    "movw r3,#11197\n"
    "cmp r0,r3\n"
    "movweq r3,#0x1022\n"
    "cmpeq r2,r3\n"
    "beq pw_select_13\n"
    "b pw_check_subspecies\n"
);

PW_ARM(0x182a80,
    "movw r2,#11197\n"
    "cmp r0,r2\n"
    "movweq r2,#0x1022\n"
    "cmpeq r1,r2\n"
    "beq pw_wroggi_name\n"
    "b pw_check_subspecies_name\n"
);
