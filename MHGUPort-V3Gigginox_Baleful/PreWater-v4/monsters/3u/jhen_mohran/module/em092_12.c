/* Jhen Mohran. V3 siege dispatch from jhen_g4/hooks.py and expansion.py. */
#include "prewater_em.h"

/* Quest board, Hunter’s Notes, hunt counter and result portrait. */
const uint16_t em092_12_quest PW_DATA(unlock) = 11160;
const uint32_t em092_12_board[3] PW_DATA(board) = { 11160, 11431, 254 };
const struct pw_notes em092_12_notes PW_DATA(notes) = {
    .name = 298, .id = 0xc5c, .type = 13, .stars = 7, .entry = 264,
    .unused = 0xffff, .flags = 3
};
const struct pw_tally em092_12_tally PW_DATA(tallies) = { 11160, 92, 0xc5c };
const uint16_t em092_12_portrait[4] PW_DATA(portrait) = { 11160, 170 | (219 << 8), 216, 0 };

/* Select the day or night variant on the two G4 quests. V3 moved the Lao
 * entry to make room for the last quest board record. */
PW_ARM(0x178890,
    "ldrh r1,[r0,#4]\n"
    "cmp r1,#92\n"
    "bne pw_ashen_relocated\n"
    "push {r4,lr}\n"
    "mov r4,r0\n"
    "bl pw_current_quest\n"
    "movw r1,#11160\n"
    "sub r2,r0,r1\n"
    "cmp r2,#1\n"
    "mov r0,r4\n"
    "pop {r4,lr}\n"
    "bhi pw_ashen_entry\n"
    "movw r1,#0xc5c\n"
    "add r1,r1,r2,lsl #8\n"
    "strh r1,[r0,#4]\n"
    "mov r0,#0\n"
    "bx lr\n"
);

/* Keep the Dah’ren combat class while selecting a distinct deck layout. */
PW_ARM(0x177be0,
    "movw r2,#11160\n"
    "cmp r0,r2\n"
    "addne r2,r2,#1\n"
    "cmpne r0,r2\n"
    "movweq r0,#11150\n"
    "b pw_host_lookup\n"
);

PW_ARM(0x1696cc, "bl pw_deck");
PW_ARM(0x178650,
    "push {r0,r1,r2,r3,r4,lr}\n"
    "bl pw_current_quest\n"
    "movw r1,#11160\n"
    "sub r0,r0,r1\n"
    "cmp r0,#1\n"
    "pop {r0,r1,r2,r3,r4,lr}\n"
    "movlo r2,#1\n"
    "moveq r2,#2\n"
    "b pw_deck_lookup\n"
);

/* Resolve quest and record names independently of the retained host. */
PW_ARM(0x1784c0,
    "ldrh r1,[r0,#4]\n"
    "movw r3,#0xc5c\n"
    "cmp r1,r3\n"
    "movweq r2,#298\n"
    "beq pw_name_return\n"
    "add r3,r3,#256\n"
    "cmp r1,r3\n"
    "movweq r2,#299\n"
    "beq pw_name_return\n"
    "cmp r1,#92\n"
    "bne pw_other_names\n"
    "push {r0,r1,r4,lr}\n"
    "ldr r0,[r0,#28]\n"
    "bl pw_caller\n"
    "cmp r0,#0x5b\n"
    "cmpne r0,#0x55\n"
    "pop {r0,r1,r4,lr}\n"
    "beq pw_other_names\n"
    "push {r0,lr}\n"
    "bl pw_current_quest\n"
    "movw r2,#11160\n"
    "sub r2,r0,r2\n"
    "cmp r2,#1\n"
    "pop {r0,lr}\n"
    "bhi pw_other_names\n"
    "movw r3,#298\n"
    "add r2,r2,r3\n"
    "b pw_name_return\n"
);
