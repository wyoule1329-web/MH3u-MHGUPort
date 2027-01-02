"""Translate complete groups of weighted decisions, never copy foreign opcodes into GU."""

from scan import *
import re

PICK = re.compile(rb"\x02\x00((?:\x02\x01.\x14.){2,})\x02\xff", re.S)
# Script crosswalk. This is an adaptation to the actions available on the GU
# bird wyvern, not a claim of equivalent native handlers. Keep paired branches
# distinct where possible. Only known callable combat routines may be used.
MAP = {
    1: 7,
    2: 12,
    5: 57,
    8: 21,
    9: 28,
    10: 12,
    11: 17,
    12: 14,
    13: 33,
    15: 1,
    26: 30,
    29: 4,
    30: 5,
    31: 25,
    32: 31,
    34: 33,
    35: 21,
    36: 25,
    37: 21,
    38: 31,
    39: 25,
    41: 30,
    42: 4,
    43: 28,
    44: 17,
    45: 12,
    46: 14,
    47: 33,
    49: 7,
    50: 57,
    51: 12,
    56: 30,
    57: 28,
    62: 61,
    63: 17,
    64: 33,
    65: 4,
    66: 62,
    67: 61,
    69: 7,
    70: 4,
    71: 1,
    72: 28,
}


def source_scripts(k):
    d = pe[14][2]
    assert up(">2I", d, 4) == (0x20110601, 13)
    count, off = up(">2I", d, 16 + 16 * k)

    def take(j):
        n, p = up(">2I", d, off + 16 * j)
        assert p + n <= len(d)
        return d[p : p + n]

    return [take(j) for j in range(count)]


def combat():
    ver, groups = emc.parse(ku[527][2])
    assert ver == 0x20120804 and emc.build(groups, ver) == ku[527][2]
    src = source_scripts(0)
    assert len(source_scripts(1)) == 80
    picks = [[m[1] for m in PICK.finditer(s)] for s in src]
    assert [len(picks[i]) for i in (2, 3, 8, 9)] == [6, 14, 6, 10]
    live = {c for block in groups[0] for p in PICK.finditer(block) for c in p[1][4::5]}
    assert set(MAP.values()) <= live
    audit = []
    # Keep the GU distance, angle, exhaustion and progression gates intact.
    # Match 14- and 10-band selectors directly. The two short routines are
    # assigned to the first six complete rolls of their respective branches.
    for dest, source in [
        (3, 3),
        (4, 3),
        (19, 3),
        (21, 3),
        (22, 3),
        (16, 9),
        (20, 9),
        (15, 8),
        (9, 2),
    ]:
        s = groups[0][dest]
        rows = picks[source]
        matches = list(PICK.finditer(s))
        assert len(matches) >= len(rows)
        buf = bytearray()
        start = 0
        for j, (m, r) in enumerate(zip(matches, rows)):
            assert sum(r[2::5]) == 100 and sum(m[1][2::5]) == 100
            b = bytearray(r)
            b[4::5] = bytes(MAP[c] for c in r[4::5])
            assert all(c < len(groups[1]) and len(groups[1][c]) > 1 for c in b[4::5])
            buf += s[start : m.start(1)] + b
            start = m.end(1)
            audit.append(
                dict(
                    bank=dest,
                    source=source,
                    choice=j,
                    weights=list(r[2::5]),
                    calls=list(b[4::5]),
                )
            )
        groups[0][dest] = bytes(buf + s[start:])
    result = emc.build(groups, ver)
    assert emc.parse(result) == (ver, groups)
    return result, audit
