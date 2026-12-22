/* Rust Duramboros. The Sandy Plains quest checks both owner and hunt before
 * taking the shared variant path. See Subspecies/code9.py, reload9 and module9. */
#include "prewater_em.h"

const struct pw_notes em055_12_notes PW_DATA(notes) = {
    .name = 295, .id = 0xc37, .type = 10, .stars = 6, .entry = 261,
    .unused = 0xffff, .flags = 3, .size = 1, .crown = 1
};

const struct pw_tally em055_12_tallies[] PW_DATA(tallies) = {
    { 11251, 0x37, 0xc37 },
};

const struct pw_shell em055_12_shells[] PW_DATA(shells) = {
    { 55, EM055_12_SHELL01, 2 },
};

PW_ARM(0x182100,
    "movw r3,#11251\n"
    "cmp r0,r3\n"
    "cmpeq r2,#55\n"
    "beq pw_select_12\n"
);
