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

/* Check the current owner, quest 11294, active record and motion serial.
 * Only 7/1 reaches the frame 73 to 90 release window. See Phase2b/module2b.py
 * and Phase2e/green2e.py for the incremental builds. */
PW_ARM(0x176e00,
    "movw r1, #0x2c1e\n"
    "cmp r0, r1\n"
    "movwne r1, #0x2c69\n"
    "bne pw_lucent_continue\n"
    "movw r6, #0x96a0\n"
    "movt r6, #0xd\n"
    "add r6, pc, r6\n"
    "cmp r7, #0\n"
    "beq .Lpw176f20\n"
    "ldr r1, [r7, #0x370]\n"
    "cmp r1, #0\n"
    "ble .Lpw176f20\n"
    "ldrb r1, [r7, #0x2c0]\n"
    "sub r1, r1, #1\n"
    "cmp r1, #1\n"
    "bhi .Lpw176f20\n"
    "ldr r0, [r6]\n"
    "cmp r0, r4\n"
    "ldreq r0, [r6, #4]\n"
    "cmpeq r0, r7\n"
    "beq .Lpw176e6c\n"
    "str r4, [r6]\n"
    "str r7, [r6, #4]\n"
    "mov r0, #0\n"
    "str r0, [r6, #8]\n"
    "str r0, [r6, #0xc]\n"
    "str r0, [r6, #0x10]\n"
    ".Lpw176e6c:\n"
    "movw r1, #0x73e0\n"
    "add r1, r1, r4\n"
    "ldrb r8, [r1]\n"
    "ldrb sb, [r1, #1]\n"
    "ldrh sl, [r1, #8]\n"
    "add sl, sl, #1\n"
    "cmp r8, #7\n"
    "bne pw_motion_done\n"
    "ldr r0, [r4, #0x500]\n"
    "cmp sb, #1\n"
    "beq .Lpw176edc\n"
    "b pw_motion_done\n"
    /* Retained Phase 2b instructions. The preceding branch skips these slam checks. */
    "cmpne sb, #9\n"
    "cmpne sb, #0x73\n"
    "cmpne sb, #0x74\n"
    "beq .Lpw176ebc\n"
    "cmp sb, #0x77\n"
    "blo pw_motion_done\n"
    "cmp sb, #0x7e\n"
    "bhi pw_motion_done\n"
    ".Lpw176ebc:\n"
    "ldrb r1, [r7, #0x1a1]\n"
    "cmp r1, #2\n"
    "bne pw_motion_done\n"
    "movw r2, #0\n"
    "movt r2, #0x4258\n"
    "movw r3, #0\n"
    "movt r3, #0x4288\n"
    "b .Lpw176eec\n"
    /* Standing flick. */
    ".Lpw176edc:\n"
    "movw r2, #0\n"
    "movt r2, #0x4292\n"
    "movw r3, #0\n"
    "movt r3, #0x42b4\n"
    ".Lpw176eec:\n"
    "cmp r0, r2\n"
    "blo pw_motion_done\n"
    "cmp r0, r3\n"
    "bhs pw_motion_done\n"
    "ldr r0, [r6, #8]\n"
    "cmp r0, sl\n"
    "ldrne r0, [r6, #0xc]\n"
    "cmpne r0, sl\n"
    "beq pw_motion_done\n"
    "str sl, [r6, #0xc]\n"
    "b pw_green_fan\n"
    "bl pw_lucent_launch\n"
    "b pw_motion_done\n"
    ".Lpw176f20:\n"
    "mov r1, #0\n"
    "str r1, [r6]\n"
    "str r1, [r6, #0x10]\n"
    "b pw_motion_done\n"
);

/* Remember a native request for this actor and private quill family. */
PW_ARM(0x176fc0,
    "movw r1, #0x2c1e\n"
    "cmp r0, r1\n"
    "bxne lr\n"
    "movw r1, #0x9af0\n"
    "movt r1, #0x34b0\n"
    "cmp r2, r1\n"
    "bxne lr\n"
    "movw r1, #0x94d4\n"
    "movt r1, #0xd\n"
    "add r1, pc, r1\n"
    "ldr r0, [r1]\n"
    "cmp r0, r4\n"
    "bxne lr\n"
    "movw r0, #0x73e8\n"
    "ldrh r0, [r4, r0]\n"
    "add r0, r0, #1\n"
    "str r0, [r1, #0x10]\n"
    "bx lr\n"
);

/* Only a successful native request suppresses the fallback fan. */
PW_ARM(0x177020,
    "movw r2, #0x9490\n"
    "movt r2, #0xd\n"
    "add r2, pc, r2\n"
    "ldr r1, [r2, #0x10]\n"
    "cmp r1, #0\n"
    "beq pw_lucent_confirm_shot\n"
    "cmp r7, #0\n"
    "strne r1, [r2, #8]\n"
    "mov r1, #0\n"
    "str r1, [r2, #0x10]\n"
    "b pw_lucent_confirm_shot\n"
);

/* Three normal rays or five enraged. The emitter stamp is scoped to this call. */
PW_ARM(0x177800,
    "ldrb r1, [r7, #0x518]\n"
    "cmp r1, #1\n"
    "moveq r2, #3\n"
    "movne r2, #0\n"
    "str r4, [r6, #0x18]\n"
    "b pw_green_sample\n"
    "mov r0, #0\n"
    "str r0, [r6, #0x18]\n"
    "b pw_motion_done\n"
);

/* Snapshot the selected hunter or explicit point once, before spawning any ray.
 * State offsets 20 and 28 hold X and Z. No target uses the tail direction. */
PW_ARM(0x177900,
    "movw r3, #0x96f0\n"
    "movt r3, #3\n"
    "add r3, pc, r3\n"
    "push {r2, lr}\n"
    "movw r0, #0\n"
    "movt r0, #0x7fc0\n"
    "str r0, [r6, #0x14]\n"
    "ldrb r0, [r7, #0x230]\n"
    "cmp r0, #6\n"
    "addeq r0, r7, #0x1d0\n"
    "beq .Lpw177970\n"
    "cmp r0, #1\n"
    "bne .Lpw177980\n"
    "ldr r3, [r3]\n"
    "movw ip, #0x2eb4\n"
    "movt ip, #0xc\n"
    "add ip, r3, ip\n"
    "mov r0, r4\n"
    "ldrb r1, [r7, #0x232]\n"
    "ldrb r2, [r7, #0x234]\n"
    "blx ip\n"
    "cmp r0, #0x10000\n"
    "blo .Lpw177980\n"
    "cmn r0, #0x10000\n"
    "bhs .Lpw177980\n"
    "tst r0, #3\n"
    "bne .Lpw177980\n"
    "add r0, r0, #0x40\n"
    ".Lpw177970:\n"
    "ldr r1, [r0]\n"
    "ldr r3, [r0, #8]\n"
    "str r1, [r6, #0x14]\n"
    "str r3, [r6, #0x1c]\n"
    ".Lpw177980:\n"
    "pop {r2, lr}\n"
    "bl pw_lucent_launch\n"
    "mov r0, #0\n"
    "str r0, [r6, #0x14]\n"
    "str r0, [r6, #0x1c]\n"
    "b pw_green_close\n"
);

/* Use the selected position relative to tail joint 143 on a live Green shell.
 * Retain the shared tail-vector calculation for other owners and invalid samples. */
PW_ARM(0x177a00,
    "movw r2, #0x8ab0\n"
    "movt r2, #0xd\n"
    "add r2, pc, r2\n"
    "ldr r0, [r2, #0x18]\n"
    "cmp r0, r4\n"
    "bne .Lpw177a60\n"
    "vldr s0, [r2, #0x14]\n"
    "vldr s1, [r2, #0x1c]\n"
    "vldr s2, [sp]\n"
    "vldr s3, [sp, #8]\n"
    "vsub.f32 s0, s0, s2\n"
    "vsub.f32 s1, s1, s3\n"
    "vmul.f32 s4, s0, s0\n"
    "vmla.f32 s4, s1, s1\n"
    "vmov r0, s4\n"
    "movw r1, #0x5440\n"
    "movt r1, #0x4d09\n"
    "cmp r0, r1\n"
    "bhi .Lpw177a60\n"
    "movw r1, #0\n"
    "movt r1, #0x4480\n"
    "cmp r0, r1\n"
    "blo .Lpw177a60\n"
    "b pw_quill_angle\n"
    ".Lpw177a60:\n"
    "vldr s0, [sp]\n"
    "b pw_quill_tail\n"
);

/* Select Green before resuming the separate Lucent handler. */
PW_ARM(0x178c44,
    "b pw_green_action\n"
);
