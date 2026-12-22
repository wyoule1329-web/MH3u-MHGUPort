/* Green Nargacuga. Quills use two private shell families. The final four instructions
 * are also the shared variant-12 path. See Subspecies/runtime6.py and Subspecies/code9.py. */
#include "prewater_em.h"

const struct pw_notes em037_12_notes PW_DATA(notes) = {
    .name = 294, .id = 0xc25, .type = 11, .stars = 5, .entry = 260,
    .unused = 0xffff, .flags = 3, .size = 1, .crown = 1
};

const struct pw_tally em037_12_tallies[] PW_DATA(tallies) = {
    { 11294, 0x25, 0xc25 },
};

const struct pw_shell em037_12_shells[] PW_DATA(shells) = {
    { 37, EM037_12_SHELL00, 24 },
    { 37, EM037_12_SHELL01, 2 },
};

PW_ARM(0x180710,
    "movw r3,#11294\n"
    "cmp r0,r3\n"
    "cmpeq r2,#37\n"
    "movwne r3,#11276\n"
    "bne pw_check_wroggi\n"
    "bic r1,r1,#0xf00\n"
    "orr r1,r1,#0xc00\n"
    "str r1,[r4,#12]\n"
    "b pw_request_done\n"
);
