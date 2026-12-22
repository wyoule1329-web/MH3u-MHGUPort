/* Glacial Agnaktor. Row 0x1bb284 uses the Tundra alias and the existing GU class. */
#include "prewater_em.h"

const struct port_monster em049_01_registration PW_DATA(registry) = {
    .em_id = EM049_01_ID, .index = EM049_01_INDEX,
    .donor_index = EM049_01_DONOR, .standin_id = 49,
    .name_entry = EM049_01_NAME, .notes_entry = EM049_01_NOTES,
    .quests = { EM049_01_QUESTS }, .quest_append = 1,
    .stage = EM049_01_STAGE, .stage_mask = EM049_01_STAGE_MASK,
    .owner = -1, .lease = 1, .size = { EM049_01_SIZE }
};
