/* Steel Uragaan. Only the Steel hunt selects the bomb families below. The quest
 * literal is loaded at the end of the Baggi guard. See Subspecies/code9.py and shots8.py. */
#include "prewater_em.h"

const struct pw_notes em045_12_notes PW_DATA(notes) = {
    .name = 293, .id = 0xc2d, .type = 10, .stars = 6, .entry = 259,
    .unused = 0xffff, .flags = 3, .size = 1, .crown = 1
};

const struct pw_tally em045_12_tallies[] PW_DATA(tallies) = {
    { 11293, 0x2d, 0xc2d },
};

const struct pw_shell em045_12_shells[] PW_DATA(shells) = {
    { 45, EM045_12_SHELL01, 14 },
    { 45, EM045_12_SHELL13, 1 },
    { 45, EM045_12_SHELL32, 84 },
};

PW_ARM(0x180704,
    "cmp r0,r3\n"
    "cmpeq r2,#45\n"
    "beq pw_select_12\n"
);

PW_ARM(0x18214c,
    "movw r3,#11293\n"
    "b pw_check_steel\n"
);
