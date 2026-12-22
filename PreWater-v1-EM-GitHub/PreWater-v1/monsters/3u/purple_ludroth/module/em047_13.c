/* Purple Ludroth. Select the poison ARC only for the matching Royal Ludroth host
 * in quest 11277. See Venom4/src/venom.py, module. */
#include "prewater_em.h"

const struct pw_notes em047_13_notes PW_DATA(notes) = {
    .name = 291, .id = 0xd2f, .type = 8, .stars = 4, .entry = 255,
    .unused = 0xffff, .flags = 3, .size = 1, .crown = 1
};

const struct pw_tally em047_13_tallies[] PW_DATA(tallies) = {
    { 11277, 0x2f, 0xd2f },
};

PW_ARM(0x17f220,
    "movw r3,#11277\n"
    "cmp r0,r3\n"
    "cmpeq r2,#47\n"
    "beq pw_select_13\n"
    "b pw_check_uroktor\n"
);
