/* Hallowed Jhen Mohran. Night stage and shared portrait paths from jhen_g4/hooks.py. */
#include "prewater_em.h"

/* Quest board, Hunter’s Notes, hunt counter and result portrait. */
const uint16_t em092_13_quest PW_DATA(unlock) = 11161;
const uint32_t em092_13_board[3] PW_DATA(board) = { 11161, 11431, 510 };
const struct pw_notes em092_13_notes PW_DATA(notes) = {
    .name = 299, .id = 0xd5c, .type = 13, .stars = 7, .entry = 265,
    .unused = 0xffff, .flags = 3
};
const struct pw_tally em092_13_tally PW_DATA(tallies) = { 11161, 92, 0xd5c };
const uint16_t em092_13_portrait[4] PW_DATA(portrait) = { 11161, 170 | (219 << 8), 245, 0 };

/* Redirect the art archives for 11161 only. Keep daytime stage 33 intact. */
PW_ARM(0x17a45c, "b pw_night");
PW_ARM(0x1786a0,
    "cmp r6,#56\n"
    "cmpne r6,#58\n"
    "bne .L1786a0_done\n"
    "ldr r0,[r4,#12]\n"
    "cmp r0,#33\n"
    "bne .L1786a0_done\n"
    "bl pw_current_quest\n"
    "movw r1,#11161\n"
    "cmp r0,r1\n"
    "moveq r1,#43\n"
    "streq r1,[r4,#12]\n"
    ".L1786a0_done:\n"
    "mov r0,r5\n"
    "b pw_stage_return\n"
);

/* Use the hunt record on results screens. The active quest may already be reset. */
PW_ARM(0x178900,
    "uxth r1,r1\n"
    "movw r3,#0xc5c\n"
    "cmp r1,r3\n"
    "moveq r0,#216\n"
    "bxeq lr\n"
    "add r3,r3,#256\n"
    "cmp r1,r3\n"
    "moveq r0,#245\n"
    "bxeq lr\n"
    "cmp r1,#92\n"
    "bne pw_other_icons\n"
    "push {r0,r1,r4,lr}\n"
    "mov r0,lr\n"
    "bl pw_caller\n"
    "cmp r0,#0x38\n"
    "cmpne r0,#0x3c\n"
    "beq .L178900_result\n"
    "cmp r0,#0x65\n"
    "bne .L178900_other\n"
    "bl pw_current_quest\n"
    "b .L178900_match\n"
    ".L178900_result:\n"
    "bl pw_result_quest\n"
    ".L178900_match:\n"
    "movw r1,#11160\n"
    "sub r2,r0,r1\n"
    "cmp r2,#1\n"
    "bhi .L178900_other\n"
    "pop {r0,r1,r4,lr}\n"
    "movlo r0,#216\n"
    "moveq r0,#245\n"
    "bx lr\n"
    ".L178900_other:\n"
    "pop {r0,r1,r4,lr}\n"
    "b pw_other_icons\n"
);

/* Logical Hallowed icon 245 occupies atlas cell 197. Preserve stock cell 196. */
PW_ARM(0x1794a0,
    "ldr r1,[r0,#12]\n"
    "cmp r1,#197\n"
    "moveq r1,#196\n"
    "streq r1,[r0,#12]\n"
    "beq pw_draw_icon\n"
    "cmp r1,#245\n"
    "moveq r1,#197\n"
    "streq r1,[r0,#12]\n"
    "beq pw_draw_icon\n"
    "cmp r1,#216\n"
    "beq pw_draw_icon\n"
    "cmp r1,#219\n"
    "bne pw_other_draw\n"
    "push {r4,lr}\n"
    "mov r4,r0\n"
    "ldr r0,[r4,#28]\n"
    "bl pw_caller\n"
    "cmp r0,#0x38\n"
    "cmpne r0,#0x3c\n"
    "beq .L1794a0_size_result\n"
    "cmp r0,#0x65\n"
    "bne .L1794a0_original\n"
    "ldr r2,[r4,#0x48]\n"
    "cmp r2,#0\n"
    "beq .L1794a0_original\n"
    "ldr r3,[r2]\n"
    "cmp r3,#2\n"
    "ldreq r3,[r2,#4]\n"
    "cmpeq r3,#7\n"
    "bne .L1794a0_original\n"
    "bl pw_current_quest\n"
    "b .L1794a0_check_result\n"
    ".L1794a0_size_result:\n"
    "bl pw_result_quest\n"
    ".L1794a0_check_result:\n"
    "movw r1,#11160\n"
    "sub r0,r0,r1\n"
    "cmp r0,#1\n"
    "bhi .L1794a0_original\n"
    "movlo r1,#216\n"
    "moveq r1,#197\n"
    "str r1,[r4,#12]\n"
    "mov r0,r4\n"
    "pop {r4,lr}\n"
    "b pw_draw_icon\n"
    ".L1794a0_original:\n"
    "mov r0,r4\n"
    "pop {r4,lr}\n"
    "b pw_other_draw\n"
);
