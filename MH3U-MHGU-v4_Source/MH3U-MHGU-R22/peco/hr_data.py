"""Village / Hub High Rank hunts based on the US MH3U QTDS records."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Hunt:
    base: int
    name: str
    village: int
    hub: int
    story: int
    port: int
    armor: tuple
    model: int
    slot: int
    parts: tuple

    @property
    def ids(self):
        return (self.village, self.hub)


# Source rows follow Helm, Body, Arm, Waist, Leg. The next row is the gunner piece.
HUNTS = (
    Hunt(
        11165,
        "Qurupeco",
        751,
        10461,
        11305,
        11305,
        (93, 96, 91, 95, 96),
        25,
        497,
        (483, 487, 489, 491, 493),
    ),
    Hunt(
        11166,
        "Crimson Qurupeco",
        752,
        10462,
        1605,
        11306,
        (95, 98, 93, 97, 98),
        177,
        499,
        (495, 497, 489, 491, 499),
    ),
    Hunt(
        11156,
        "Great Baggi",
        851,
        10561,
        1706,
        1706,
        (101, 105, 100, 104, 104),
        5,
        513,
        (462, 465, 459, 467),
    ),
    Hunt(
        11276,
        "Great Wroggi",
        753,
        10463,
        1616,
        1616,
        (103, 107, 102, 106, 106),
        171,
        515,
        (476, 479, 470, 480),
    ),
    Hunt(
        11277,
        "Purple Ludroth",
        754,
        10464,
        2601,
        11308,
        (99, 102, 97, 101, 102),
        189,
        517,
        (521, 523, 519, 505),
    ),
    Hunt(
        11158,
        "Jade Barroth",
        852,
        10562,
        1702,
        11403,
        (113, 117, 112, 116, 116),
        185,
        519,
        (537, 539, 541, 543, 545),
    ),
    Hunt(
        11162,
        "Gigginox",
        853,
        10563,
        1705,
        11404,
        (125, 129, 124, 128, 128),
        33,
        284,
        (616, 621, 619, 625, 627),
    ),
    Hunt(
        11163,
        "Baleful Gigginox",
        854,
        10564,
        1704,
        11405,
        (127, 131, 126, 130, 130),
        179,
        288,
        (629, 631, 619, 625),
    ),
    Hunt(
        11252,
        "Sand Barioth",
        1086,
        10686,
        1902,
        11503,
        (151, 157, 152, 154, 156),
        181,
        290,
        (689, 691, 693, 695, 697),
    ),
    Hunt(
        11293,
        "Steel Uragaan",
        1087,
        10687,
        1907,
        11506,
        (159, 165, 160, 162, 164),
        187,
        294,
        (736, 738, 740, 742),
    ),
    Hunt(
        11299,
        "Ivory Lagiacrus",
        1088,
        10786,
        2902,
        12501,
        (143, 149, 144, 146, 148),
        195,
        296,
        (651, 653, 655, 661),
    ),
    Hunt(
        11160,
        "Jhen Mohran",
        855,
        10688,
        1712,
        11510,
        (173, 179, 174, 176, 178),
        55,
        269,
        (795, 797, 799, 801, 802),
    ),
)
QUESTS = {q: h for h in HUNTS for q in h.ids}
