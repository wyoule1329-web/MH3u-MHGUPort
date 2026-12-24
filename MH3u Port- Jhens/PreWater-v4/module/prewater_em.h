/* Fixed-layout records of PreWater v4. The existing executable owns the
 * dispatchers and relocates the port_monster.name pointers on load. */
#pragma once
#include <stddef.h>
#include <stdint.h>
#include "port.h"
#include "prewater_ids.h"

#define PW_DATA(tag) __attribute__((used, section(".pw." #tag)))
#define PW_ARM(at, body) __asm__ (".pushsection .pw.arm." #at ",\"ax\",%progbits\n" \
    ".arm\n" body "\n.popsection\n")

/* See tools/prewater_src/PreviewFix/records.py and Venom4/src/journal.py. */
struct pw_tally {
    uint16_t quest, host, notes_id;
};

struct pw_notes {
    uint32_t name;
    uint16_t id;
    uint8_t type, stars;
    uint16_t entry, unused;
    uint8_t flags, size, crown, reserved;
};

struct pw_shell {
    uint32_t host, original, variant, kinds;
};

_Static_assert(sizeof(struct port_monster) == 208 && offsetof(struct port_monster, em_id) == 4,
               "PreWater v4 requires the Definitive 6.0.1 ARM registry");
_Static_assert(sizeof(struct pw_tally) == 6 && sizeof(struct pw_notes) == 16 &&
               sizeof(struct pw_shell) == 16, "unexpected record layout");
