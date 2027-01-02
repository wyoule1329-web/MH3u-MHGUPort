/* Baleful Gigginox. Electric sac and rage profile selection from baleful/v01/runtime_bale.py. */
#include "prewater_em.h"

/* Quest board, Hunter’s Notes, hunt counter and result portrait. */
const uint16_t em003_13_quest PW_DATA(unlock) = 11163;
const uint32_t em003_13_board[3] PW_DATA(board) = { 11163, 11208, 510 };
const struct pw_notes em003_13_notes PW_DATA(notes) = {
    .name = 302, .id = 0xd03, .type = 11, .stars = 5, .entry = 267,
    .unused = 0xffff, .flags = 3, .size = 1, .crown = 1
};
const struct pw_tally em003_13_tally PW_DATA(tallies) = { 11163, 3, 0xd03 };
const uint16_t em003_13_portrait[4] PW_DATA(portrait) = { 11163, 6 | (6 << 8), 247, 0 };

/* Also match 11163 for the shared Tundra host, preserving the quest constant. */
PW_ARM(0x1729e8,
    "cmp r0,r2\n"
    "push {r2}\n"
    "addne r2,r2,#1\n"
    "cmpne r0,r2\n"
    "pop {r2}\n"
    "b pw_host_return\n"
);

/* The longer board displaced two instructions of the original Lao handler. */
PW_ARM(0x172940,
    "ldrh r1,[r0,#4]\n"
    "cmp r1,#12\n"
    "b pw_ashen_check\n"
);

/* Slot, hit window, unused second window, attack, two volumes, power and reactions. */
const uint8_t em003_13_lightning[2][12] PW_DATA(lightning) = {
    { 12, 160, 190, 255, 255, 65, 20, 20, 60, 60, 2, 2 },
    {  1, 144, 174, 255, 255, 65, 20, 20, 60, 60, 2, 2 }
};

/* The two laying moves use separate delayed blasts in quest 11163. */
PW_ARM(0x172354, "b pw_electric");
PW_ARM(0x172d40,
    "movw r1,#0x20c\n"
    "cmp r8,r1\n"
    "movwne r1,#0x401\n"
    "cmpne r8,r1\n"
    "bne .L172d40_usual\n"
    "bl pw_active_hunt\n"
    "movw r1,#11163\n"
    "cmp r0,r1\n"
    "bne .L172d40_usual\n"
    "adr r7,.L172d40_here\n"
    "ldr r0,.L172d40_here\n"
    "add r7,r7,r0\n"
    "cmp r8,#0x400\n"
    "addhi r7,r7,#12\n"
    "b pw_attack_window\n"
    ".L172d40_here:\n"
    ".word pw_lightning - .\n"
    ".L172d40_usual:\n"
    "lsr r0,r8,#8\n"
    "b pw_other_attack\n"
);

/* The Baleful hitzone table reverses the regular fire and water weaknesses. */
PW_ARM(0x180f84, "b pw_hit_profile");
PW_ARM(0x172d98,
    "bl pw_active_hunt\n"
    "movw r1,#11163\n"
    "cmp r0,r1\n"
    "adreq r8,.L172d98_ref\n"
    "ldreq r0,.L172d98_ref\n"
    "addeq r8,r8,r0\n"
    "mov r10,#3\n"
    "b pw_apply_hitzones\n"
    ".L172d98_ref:\n"
    ".word pw_baleful_zones - .\n"
);
