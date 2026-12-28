/* Gigginox. The two Tundra variants share the live quest resolver in baleful/v05/isolate.py. */
#include "prewater_em.h"

/* Quest board, Hunter’s Notes, hunt counter and result portrait. */
const uint16_t em003_12_quest PW_DATA(unlock) = 11162;
const uint32_t em003_12_board[3] PW_DATA(board) = { 11162, 11208, 254 };
const struct pw_notes em003_12_notes PW_DATA(notes) = {
    .name = 300, .id = 0xc03, .type = 11, .stars = 5, .entry = 266,
    .unused = 0xffff, .flags = 3, .size = 1, .crown = 1
};
const struct pw_tally em003_12_tally PW_DATA(tallies) = { 11162, 3, 0xc03 };
const uint16_t em003_12_portrait[4] PW_DATA(portrait) = { 11162, 6 | (6 << 8), 246, 0 };

/* Resolve the Tundra host first. The two sieges share the next lookup. */
PW_ARM(0x10908, "b pw_tundra_host");
PW_ARM(0x1766e0,
    "movw r2,#11162\n"
    "b pw_check_pair\n"
    "movweq r0,#11159\n"
    "b pw_siege_host\n"
);

/* Resolve a stale quest posting against the active hunt, only within this pair. */
PW_ARM(0x173280,
    "push {r3,lr}\n"
    "bl pw_current_quest\n"
    "movw r3,#11162\n"
    "sub r3,r0,r3\n"
    "cmp r3,#1\n"
    "pophi {r3,pc}\n"
    "ldr r3,[r1,r2]\n"
    "cmp r3,#0\n"
    "popeq {r3,pc}\n"
    "ldr r3,[r3,#0xe0]\n"
    "movw r2,#11162\n"
    "sub r2,r3,r2\n"
    "cmp r2,#1\n"
    "movls r0,r3\n"
    "movw r2,#0xad90\n"
    "movt r2,#0x188\n"
    "pop {r3,pc}\n"
);

/* Normalize all three possible incoming IDs. Defer unrelated requests to the sieges. */
PW_ARM(0x28c, "bl pw_tundra_request");
PW_ARM(0x1732e0,
    "ldrh r1,[r0,#4]\n"
    "cmp r1,#3\n"
    "movwne r2,#0xc03\n"
    "cmpne r1,r2\n"
    "movwne r2,#0xd03\n"
    "cmpne r1,r2\n"
    "bne pw_siege_request\n"
    "push {r4,lr}\n"
    "mov r4,r0\n"
    "bl pw_active_hunt\n"
    "movw r1,#11162\n"
    "sub r2,r0,r1\n"
    "cmp r2,#1\n"
    "mov r0,r4\n"
    "pop {r4,lr}\n"
    "bhi pw_siege_request\n"
    "movw r1,#0xc03\n"
    "add r1,r1,r2,lsl #8\n"
    "strh r1,[r0,#4]\n"
    "mov r0,#0\n"
    "bx lr\n"
);

/* Publish both skin visibility bits at once during rage and recovery.
 * Keep the visible mesh if the other material slot is still loading. See gigginox/v18. */
PW_ARM(0x180e6c, "bl pw_commit_body");
PW_ARM(0x180ee8, "bl pw_commit_body");
PW_ARM(0x171e00,
    "push {r2,ip}\n"
    "ldr r2,[r4,#0xfc]\n"
    "cmp r2,#6\n"
    "bne .L171e00_choose\n"
    "ldr ip,[r4,#0xf8]\n"
    "cmp ip,#0\n"
    "beq .L171e00_choose\n"
    "ldr r2,[ip]\n"
    "ldr ip,[ip,#4]\n"
    "cmp r2,#0\n"
    "orreq r1,r1,#1\n"
    "beq .L171e00_choose\n"
    "cmp ip,#0\n"
    "biceq r1,r1,#1\n"
    ".L171e00_choose:\n"
    "tst r1,#1\n"
    "bic r1,r1,#0x30000\n"
    "orrne r1,r1,#0x20000\n"
    "orreq r1,r1,#0x10000\n"
    "str r1,[r4,#0x110]\n"
    "pop {r2,ip}\n"
    "bx lr\n"
);
