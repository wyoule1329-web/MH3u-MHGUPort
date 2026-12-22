/* Sand Barioth. Both tornado families use private definitions on the Sandy Plains hunt.
 * See Subspecies/code9.py, reload9 and module9. */
#include "prewater_em.h"

const struct pw_notes em042_12_notes PW_DATA(notes) = {
    .name = 296, .id = 0xc2a, .type = 11, .stars = 5, .entry = 262,
    .unused = 0xffff, .flags = 3, .size = 1, .crown = 1
};

const struct pw_tally em042_12_tallies[] PW_DATA(tallies) = {
    { 11252, 0x2a, 0xc2a },
};

const struct pw_shell em042_12_shells[] PW_DATA(shells) = {
    { 42, EM042_12_SHELL00, 1 },
    { 42, EM042_12_SHELL01, 1 },
};

PW_ARM(0x182110,
    "movw r3,#11252\n"
    "cmp r0,r3\n"
    "cmpeq r2,#42\n"
    "beq pw_select_12\n"
);
