/* Ivory Lagiacrus. Row 0x1bb354 has no stage alias. The Notes slot is independent of its donor. */
#include "prewater_em.h"

const struct port_monster em046_01_registration PW_DATA(registry) = {
    .em_id = EM046_01_ID, .index = EM046_01_INDEX,
    .donor_index = EM046_01_DONOR, .standin_id = 46,
    .name_entry = EM046_01_NAME, .notes_entry = EM046_01_NOTES,
    .quests = { EM046_01_QUESTS }, .quest_append = 1,
    .stage = EM046_01_STAGE, .stage_mask = EM046_01_STAGE_MASK,
    .owner = -1, .lease = 1, .size = { EM046_01_SIZE }
};
