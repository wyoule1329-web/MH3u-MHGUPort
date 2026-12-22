/* Jade Barroth. This registry entry carries six Tundra board IDs in their shipped order.
 * The first is the Jade hunt. The other five belong to the Tundra package. Row 0x1bb1b4. */
#include "prewater_em.h"

const struct port_monster em044_01_registration PW_DATA(registry) = {
    .em_id = EM044_01_ID, .index = EM044_01_INDEX,
    .donor_index = EM044_01_DONOR, .standin_id = 44,
    .name_entry = EM044_01_NAME, .notes_entry = EM044_01_NOTES,
    .quests = { EM044_01_QUESTS }, .quest_append = 1,
    .stage = EM044_01_STAGE, .stage_mask = EM044_01_STAGE_MASK,
    .owner = -1, .lease = 1, .size = { EM044_01_SIZE }
};
