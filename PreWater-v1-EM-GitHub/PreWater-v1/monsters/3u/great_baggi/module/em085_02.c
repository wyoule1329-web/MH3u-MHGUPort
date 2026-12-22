/* Great Baggi. Restore variant 02 on the Tundra hunt after a Wroggi request.
 * See Subspecies/code9.py, module9, and the port_monster row at 0x1bb0e4. */
#include "prewater_em.h"

const struct port_monster em085_02_registration PW_DATA(registry) = {
    .em_id = EM085_02_ID, .index = EM085_02_INDEX,
    .donor_index = EM085_02_DONOR, .standin_id = 85,
    .name_entry = EM085_02_NAME, .notes_entry = EM085_02_NOTES,
    .quests = { EM085_02_QUESTS }, .quest_append = 1,
    .stage = EM085_02_STAGE, .stage_mask = EM085_02_STAGE_MASK,
    .owner = -1, .lease = 1, .size = { EM085_02_SIZE }
};

PW_ARM(0x182120,
    "movw r3,#11156\n"
    "cmp r0,r3\n"
    "bne pw_load_steel_quest\n"
    "movw r3,#0xd55\n"
    "cmp r2,r3\n"
    "cmpne r2,#85\n"
    "bne pw_load_steel_quest\n"
    "bic r1,r1,#0xf00\n"
    "orr r1,r1,#0x200\n"
    "str r1,[r4,#12]\n"
    "b pw_request_done\n"
);
