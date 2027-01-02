"""Keep the field, hunt results and broken-part records consistent."""

from base import *
import zlib

RESULT = "loc/arc/result.arc"
NATIVE = r"enemy\hagi\hagi_s4_em008_00"
NEW = r"enemy\hagi\p11_11165"
HAGI = 0x33A84E14


def resid(s):
    return zlib.crc32(s.encode()) ^ 0xFFFFFFFF


def results(actor):
    original = mod(RESULT)
    rows = arcpack.read(original)[1]
    assert (resid(NEW), HAGI) not in {(resid(k), t) for k, t, d in rows}
    data = next(d for k, t, d in arcpack.read(actor)[1] if k == NATIVE and t == HAGI)
    n = len(rows)
    assert n == 1065
    p = 12 + 80 * n
    assert min(read("<I", original, 12 + 80 * i + 76)[0] for i in range(n)) >= p + 80
    b = bytearray(original)
    assert b[p : p + 80] == bytes(80)
    put("<H", b, 6, n + 1)
    compressed = zlib.compress(data, 9)
    put(
        "<64s4I",
        b,
        p,
        NEW.encode(),
        HAGI,
        len(compressed),
        0x40000000 | len(data),
        len(b),
    )
    b.extend(compressed)
    assert arcpack.read(bytes(b))[1] == rows + [(NEW, HAGI, data)]
    return bytes(b)


def broken():
    data = next(
        d for k, t, d in arcpack.read(mod(RESULT))[1] if k == r"quest\bui\bui_s4"
    )
    assert len(data) == 43436
    old = next(
        data[p : p + 462]
        for p in range(8, len(data), 462)
        if read("<H", data, p)[0] == HOST
    )
    assert old[2:6] == bytes([10, 6, 20, 4])
    b = bytearray(468)
    put("<H", b, 4, HOST)
    p = 42
    for j, group in enumerate(
        [
            [
                (45, BEAK, 1),
                (20, FEATHER, 1),
                (12, SCALE, 2),
                (10, SAC, 1),
                (8, BEAK, 2),
                (5, FLINT, 1),
            ],
            [(55, FLINT, 1), (20, FLINT, 2), (15, SAC, 1), (10, FEATHER, 2)],
        ]
    ):
        b[6 + j], b[24 + j] = old[2 + 2 * j : 4 + 2 * j]
        assert b[24 + j] == len(group) and sum(c for c, _, _ in group) == 100
        for chance, item, count in group + [(255, 0, 0)]:
            put("<BBH", b, p, chance, count, item)
            p += 4
    return bytes(b)


def hooks(patch, op, code):
    # Last available record before the existing Palico material rules.
    op(0x174CD8, "mov r8,#17", "mov r8,#18")
    patch(0x174E4C, bytes(12), P("<III", Q, resid(NATIVE), resid(NEW)))
    patch(0x173E00, bytes(468), broken())
    op(0x180820, "b #0x178700", "b #0x174480")
    code(
        0x174480,
        f"""
 ldrh r1,[r0,#4]
 cmp r1,#{HOST}
 movwne r2,#{ID}
 cmpne r1,r2
 bne #0x178700
 ldr r2,[r0]
 cmp r2,#0
 beq #0x178700
 ldr r2,[r2,#0xa4]
 cmp r2,#0
 beq #0x178700
 ldrb r2,[r2,#44]
 cmp r2,#4
 bne #0x178700
 push {{r4,lr}}
 mov r4,r0
 bl #0x108c0
 movw r1,#{Q}
 cmp r0,r1
 mov r0,r4
 pop {{r4,lr}}
 bne #0x178700
 movw r2,#0x6e4
 sub r2,pc,r2
 str r2,[r0]
 mov r0,#1
 bx lr
 """,
        0x80,
    )
