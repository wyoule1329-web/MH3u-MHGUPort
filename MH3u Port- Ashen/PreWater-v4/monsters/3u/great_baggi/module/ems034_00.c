/* Small Baggi, reconstructed from PreWater v2's Tundra and quest archives.
 * The stage supplies these resources for the native Jaggi actor. Never install
 * them as a global ems034_00.arc or redirect Coastal Volcano's Wroggi.
 * tools/prewater_baggi.py consumes this section separately from subsdk1. */
#include <stdint.h>

struct resource {
    char path[64];
    uint32_t type;
};

struct encounter {
    uint16_t quest;
    uint8_t subquest;          /* Required kills, zero leaves the other objective alone. */
    uint8_t count;             /* Number in each selected spawn record. */
    uint8_t slots[10];         /* Area number -> bit mask of local emSetList rows. */
};

struct baggi_stage {
    uint16_t map, actor;
    struct resource resources[4];
    struct encounter encounters[9];
};

_Static_assert(sizeof(struct resource) == 68 && sizeof(struct encounter) == 14 &&
               sizeof(struct baggi_stage) == 404, "small Baggi profile layout changed");

#define MODEL "enemy\\ems034\\ems034_00\\mod\\ems034_00"
#define FIRST_TWO 0x03
#define FIRST_THREE 0x07
#define FIRST_FOUR 0x0f

const struct baggi_stage ems034_00_baggi __attribute__((used, section(".pw.baggi"))) = {
    .map = 38,
    .actor = 0x1022,
    .resources = {
        { MODEL "_BM", 0x241f5deb },  /* texture */
        { MODEL,       0x2749c8a8 },  /* material */
        { MODEL,       0x58a15856 },  /* model */
        { "enemy\\hagi\\hagi_s4_ems034_00", 0x33a84e14 }  /* carves */
    },
    .encounters = {
        { 11156, 3, 2, { [2]=FIRST_THREE, [3]=FIRST_THREE, [5]=FIRST_THREE, [6]=0x02, [9]=FIRST_TWO } },
        { 11157, 0, 2, { [3]=FIRST_THREE, [6]=FIRST_THREE, [9]=FIRST_TWO } },
        { 11158, 3, 2, { [2]=FIRST_TWO, [3]=FIRST_TWO, [7]=FIRST_TWO, [9]=FIRST_TWO } },
        { 11159, 0, 2, { [5]=FIRST_TWO, [9]=FIRST_TWO } },
        { 11198, 0, 2, { [1]=0x08, [3]=0x08, [5]=FIRST_FOUR, [6]=0x08, [7]=FIRST_FOUR, [9]=FIRST_TWO } },
        { 11295, 0, 2, { [5]=FIRST_TWO, [9]=FIRST_TWO } },
        { 11296, 0, 2, { [3]=FIRST_TWO, [5]=FIRST_TWO, [9]=FIRST_TWO } },
        { 11297, 3, 2, { [5]=FIRST_THREE, [9]=FIRST_TWO } },
        { 11298, 0, 2, { [6]=FIRST_TWO, [9]=FIRST_TWO } }
    }
};
