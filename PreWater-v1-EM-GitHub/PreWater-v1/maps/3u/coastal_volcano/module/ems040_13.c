/* Uroktor. Coastal Volcano normalizes its quest IDs at 0x17cc00. Only the ARC request
 * changes, leaving the live small-monster ID alone. See Venom4/src/coast.py and crater.py. */
#include "prewater_em.h"

PW_ARM(0x17c908,
    "ldr r1,[r4,#12]\n"
    "uxth r2,r1\n"
    "movw r3,#0x1028\n"
    "cmp r2,r3\n"
    "bne pw_request_done\n"
    "bl pw_volcano_quest\n"
    "movw r1,#11197\n"
    "cmp r0,r1\n"
    "bne pw_request_done\n"
    "ldr r1,[r4,#12]\n"
    "orr r1,r1,#0xd00\n"
    "str r1,[r4,#12]\n"
    "b pw_request_done\n"
);
