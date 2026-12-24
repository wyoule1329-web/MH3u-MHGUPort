/* Ashen Lao-Shan Lung. Quest 11253 uses the Lao host, a separate
 * archive variant and a distinct key for records and portraits. */
#include "prewater_em.h"

const struct pw_notes em012_01_notes[] PW_DATA(notes) = {
    { .name = 297, .id = 0x0c0c, .type = 13, .stars = 8, .entry = 263,
      .unused = 0xffff, .flags = 3 },
    { .id = 0xffff, .type = 0xff, .stars = 0xff }
};

const struct pw_tally em012_01_tallies[] PW_DATA(tallies) = {
    { 11253, 12, 0x0c0c },
    { 0, 0, 0 }
};

/* The board and unlock tables each grow by one row. The archive also
 * contains 11400, but that ID has no corresponding dispatch here. */
const uint32_t em012_01_seating[] PW_DATA(board) = { 11253, 11319, 254 };
const uint16_t em012_01_id PW_DATA(unlock) = 11253;

PW_ARM(0x1538f4, "mov r1, #216");
PW_ARM(0x17a004, "mov r3, #37");
PW_ARM(0x181f98, "b pw_ashen_slot");
PW_ARM(0x183e20,
    "cmp r1, #53\n"
    "moveq r1, #99\n"
    "beq pw_slot_done\n"
    "b pw_other_slots\n"
);

/* The shared completion probe consumes a zero-terminated list in r5.
 * Keep the list contiguous with the code. PC at the ADD points to it. */
PW_ARM(0x12cc, "bl pw_ashen_gate");
PW_ARM(0x183280,
    "ldr r1, [r0, #8]\n"
    "movw r2, #11253\n"
    "cmp r1, r2\n"
    "bne pw_other_quests\n"
    "push {r4, r5, r6, lr}\n"
    "ldr r4, [r0, #4]\n"
    "add r5, pc, #0\n"
    "b pw_completion_probe\n"
);
const uint16_t em012_01_probe[] PW_DATA(probe) = {
    11343, 11302, 11344, 11308, 11311, 11345, 11313, 11346, 11310,
    11347, 11348, 11349, 11304, 11312, 11309, 11350, 11351, 11305,
    11314, 11352, 11306, 11353, 11354, 11355, 11356, 11357, 11307,
    11358, 11303, 11359, 11360, 11361, 11363, 11365, 11325, 11328,
    11333, 11334, 11335, 11332, 11339, 11330, 11331, 11329, 11340,
    11327, 11336, 11338, 11337, 11367, 11366, 11316, 11318, 11317, 0
};

/* Resolve only Lao on this quest to em012_01. */
PW_ARM(0x28c, "bl pw_ashen_spawn");
PW_ARM(0x183e50,
    "ldrh r1, [r0, #4]\n"
    "cmp r1, #12\n"
    "bne pw_default_actor\n"
    "push {r4, lr}\n"
    "mov r4, r0\n"
    "bl pw_current_quest\n"
    "movw r1, #11253\n"
    "cmp r0, r1\n"
    "mov r0, r4\n"
    "pop {r4, lr}\n"
    "bne pw_default_actor\n"
    "movw r1, #0x10c\n"
    "strh r1, [r0, #4]\n"
    "mov r0, #0\n"
    "bx lr\n"
);

/* Expand Hunter's Notes and keep the display ID separate from the host. */
PW_ARM(0x17fa24, "mov r3, #44");
PW_ARM(0x17fa44, "cmp r3, #166");
PW_ARM(0x17fbbc, "cmp r1, #166");
PW_ARM(0x17fc00, "b pw_ashen_name");
PW_ARM(0x176440,
    "ldrh r1, [r0, #4]\n"
    "movw r3, #0xc0c\n"
    "cmp r1, r3\n"
    "movweq r2, #297\n"
    "beq pw_name_done\n"
    "b pw_other_names\n"
);
PW_ARM(0x17fe80, "b pw_ashen_host");
PW_ARM(0x176460,
    "ldrh r1, [r0, #4]\n"
    "movw r3, #0xc0c\n"
    "cmp r1, r3\n"
    "moveq r1, #12\n"
    "strheq r1, [r0, #4]\n"
    "b pw_other_hosts\n"
);

/* Compare the caller's code page with the Notes and result paths. */
PW_ARM(0x176480,
    "movw r2, #0x6fc4\n"
    "movt r2, #4\n"
    "ldr r2, [pc, r2]\n"
    "ldr r2, [r2]\n"
    "sub r0, r0, r2\n"
    "lsr r0, r0, #16\n"
    "bx lr\n"
);
PW_ARM(0x17fcac, "b pw_ashen_icon");
PW_ARM(0x176500,
    "uxth r1, r1\n"
    "movw r3, #0xc0c\n"
    "cmp r1, r3\n"
    "moveq r0, #242\n"
    "bxeq lr\n"
    "cmp r1, #12\n"
    "bne pw_other_icons\n"
    "push {r0, r1, r4, lr}\n"
    "mov r0, lr\n"
    "bl pw_ashen_caller\n"
    "cmp r0, #0x5b\n"
    "beq 1f\n"
    "cmp r0, #0x65\n"
    "bne 2f\n"
    "bl pw_current_quest\n"
    "movw r1, #11253\n"
    "cmp r0, r1\n"
    "bne 2f\n"
    "pop {r0, r1, r4, lr}\n"
    "mov r0, #242\n"
    "bx lr\n"
    "1: pop {r0, r1, r4, lr}\n"
    "mov r0, #122\n"
    "bx lr\n"
    "2: pop {r0, r1, r4, lr}\n"
    "b pw_other_icons\n"
);
PW_ARM(0x7ba4, "bl pw_ashen_draw");
PW_ARM(0x1765a0,
    "ldr r1, [r0, #12]\n"
    "cmp r1, #242\n"
    "beq pw_draw_icon\n"
    "cmp r1, #122\n"
    "bne pw_other_draw\n"
    "push {r4, lr}\n"
    "mov r4, r0\n"
    "ldr r0, [r4, #28]\n"
    "bl pw_ashen_caller\n"
    "cmp r0, #0x5b\n"
    "beq 1f\n"
    "cmp r0, #0x65\n"
    "bne 2f\n"
    "ldr r2, [r4, #72]\n"
    "cmp r2, #0\n"
    "beq 2f\n"
    "ldr r3, [r2]\n"
    "cmp r3, #2\n"
    "ldreq r3, [r2, #4]\n"
    "cmpeq r3, #7\n"
    "bne 2f\n"
    "bl pw_current_quest\n"
    "movw r1, #11253\n"
    "cmp r0, r1\n"
    "bne 2f\n"
    "mov r1, #242\n"
    "str r1, [r4, #12]\n"
    "1: mov r0, r4\n"
    "pop {r4, lr}\n"
    "b pw_draw_icon\n"
    "2: mov r0, r4\n"
    "pop {r4, lr}\n"
    "b pw_other_draw\n"
);
