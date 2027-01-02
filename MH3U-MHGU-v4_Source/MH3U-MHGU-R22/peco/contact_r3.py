"""Rebuild Qurupeco's contact tables, retaining existing references."""

from scan import *

Z = (0, 0, 0)


def capsule(a, b, r, x=Z, y=Z):
    return pk("<3H6xf3f4x3f4x", a, b, 2, r, *x, *y)


def tail():
    # Two independently articulated fan halves. Bridge across their distal
    # edges. Stagger the two surfaces along local Y to cover the fastest
    # frames of the sweep even when the next update skips two ticks.
    return b"".join(
        [
            capsule(140, 141, 74),
            capsule(141, 142, 88, Z, (0, 0, -48)),
            capsule(142, 143, 117, (0, 60, 0), (-8, 60, 85)),
            capsule(142, 144, 117, (0, 60, 0), (8, 60, 85)),
            capsule(143, 144, 109, (-9, -60, 65), (9, -60, 65)),
        ]
    )


def cafe_volume(i):
    d = pe[16][2]
    n, p = up(">II", d, 16 + 8 * i)
    buf = bytearray()
    for j in range(n - 1):
        a, b, shape, *rest = up(">6H7f", d, p + 40 * j)
        r, *v = rest[3:]
        buf += pk("<3H6xf3f4x3f4x", a, b if shape == 2 else 0, shape, r, *v)
    assert up(">H", d, p + (n - 1) * 40)[0] == 65535
    return bytes(buf)


# New shape indices are kept above the 30 existing populated groups.
EXTRA = {30: 2, 31: 3, 32: 6, 33: 9}


def volumes(d):
    n = up("<I", d, 8)[0]
    assert n == 31
    groups = []
    for j in range(n):
        c, p = up("<II", d, 16 + 8 * j)
        groups.append(d[p : p + 48 * c])
    assert not groups.pop()
    groups[4] = groups[14] = tail()
    for j, src in EXTRA.items():
        assert j == len(groups)
        groups.append(cafe_volume(src))
    groups.append(b"")
    out = bytearray(d[:16]) + bytes(8 * len(groups))
    put("<I", out, 8, len(groups))
    for i, g in enumerate(groups):
        assert len(g) % 48 == 0 and len(g) <= 5 * 48
        put("<II", out, 16 + 8 * i, len(g) // 48, len(out))
        out += g
    return bytes(out)


# Source damage events. Keep GU's physical reaction flags and status layout.
# The action callback supplies the trigger tick of each new entry.
PROFILE = {
    1: (1, 0),
    2: (19, 5),
    3: (19, 4),
    4: (19, 30),
    5: (1, 0),
    6: (24, 16),
    7: (24, 16),
    8: (24, 16),
    9: (24, 16),
    10: (19, 31),
    11: (1, 32),
    12: (1, 32),
    14: (19, 14),
    15: (19, 33),
}
HIT = {src: 54 + i for i, src in enumerate(PROFILE)}


def timing(src):
    return up(">3H", pe[15][2], 16 + 32 * src)


def attacks(d):
    assert len(d) == 16 + 55 * 32 and up("<H", d, len(d) - 32)[0] == 65535
    out = bytearray(d[:-32])
    # Also cover the regular dispatcher's tail swing. Keep a separate
    # attack slot for the scripted path so the two can never stack.
    assert timing(3) == (46, 22, 40)
    put("<3H", out, 16 + 17 * 32, *timing(3))
    for src, (template, shape) in PROFILE.items():
        assert len(out) == 16 + 32 * HIT[src]
        row = bytearray(d[16 + 32 * template : 48 + 32 * template])
        start, duration, power = timing(src)
        put("<3H", row, 0, 0, duration, power)
        row[25] = shape
        out += row
    out += d[-32:]
    put("<I", out, 8, (len(out) - 16) // 32)
    return bytes(out)
