/* Small Wroggi. All 16 Coastal Volcano quests use the small host.
 * See Phase2/fix.py for the new routing and live tally table. */
#include "prewater_em.h"

const struct pw_notes ems034_13_notes PW_DATA(notes) = {
    .name = 290, .id = 0x1d22, .type = 4, .stars = 1, .entry = 256,
    .unused = 0xffff, .flags = 2
};

const struct pw_tally ems034_13_tallies[] PW_DATA(tallies) = {
    { 11276, 0x1022, 0x1d22 },
    { 11197, 0x1022, 0x1d22 },
    { 11263, 0x1022, 0x1d22 },
    { 11264, 0x1022, 0x1d22 },
    { 11265, 0x1022, 0x1d22 },
    { 11266, 0x1022, 0x1d22 },
    { 11267, 0x1022, 0x1d22 },
    { 11268, 0x1022, 0x1d22 },
    { 11269, 0x1022, 0x1d22 },
    { 11270, 0x1022, 0x1d22 },
    { 11271, 0x1022, 0x1d22 },
    { 11272, 0x1022, 0x1d22 },
    { 11273, 0x1022, 0x1d22 },
    { 11274, 0x1022, 0x1d22 },
    { 11275, 0x1022, 0x1d22 },
    { 11293, 0x1022, 0x1d22 },
    { 0, 0, 0 },
};

PW_ARM(0x182a60,
    "b pw_wroggi_spawn_cv\n"
    "cmp r0,r3\n"
    "movweq r3,#0x1022\n"
    "cmpeq r2,r3\n"
    "beq pw_select_13\n"
    "b pw_check_subspecies\n"
);

PW_ARM(0x182a80,
    "b pw_wroggi_name_cv\n"
    "cmp r0,r2\n"
    "movweq r2,#0x1022\n"
    "cmpeq r1,r2\n"
    "beq pw_wroggi_name\n"
    "b pw_check_subspecies_name\n"
);

/* Route the small host in the tour, Steel hunt and all 14 other Coastal Volcano quests. */
PW_ARM(0x176d00,
    "movw r3, #0x1022\n"
    "cmp r2, r3\n"
    "bne pw_check_subspecies\n"
    "movw r3, #0x2bbd\n"
    "cmp r0, r3\n"
    "beq pw_select_13\n"
    "movw r3, #0x2c1d\n"
    "cmp r0, r3\n"
    "beq pw_select_13\n"
    "movw r3, #0x2bff\n"
    "sub r3, r0, r3\n"
    "cmp r3, #0xd\n"
    "bls pw_select_13\n"
    "b pw_check_subspecies\n"
);

/* Apply the same quest scope when resolving its name. */
PW_ARM(0x176d50,
    "movw r2, #0x1022\n"
    "cmp r1, r2\n"
    "bne pw_check_subspecies_name\n"
    "movw r2, #0x2bbd\n"
    "cmp r0, r2\n"
    "beq pw_wroggi_name\n"
    "movw r2, #0x2c1d\n"
    "cmp r0, r2\n"
    "beq pw_wroggi_name\n"
    "movw r2, #0x2bff\n"
    "sub r2, r0, r2\n"
    "cmp r2, #0xd\n"
    "bls pw_wroggi_name\n"
    "b pw_check_subspecies_name\n"
);

/* Point the record lookup at the expanded live tally table at 0x176c00. */
PW_ARM(0x17d800,
    "movw r3, #0x93f0\n"
    "movt r3, #0xffff\n"
    "add r3, pc, r3\n"
);
