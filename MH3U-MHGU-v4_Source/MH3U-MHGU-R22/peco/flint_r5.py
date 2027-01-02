"""Connect grounded combat rolls to MH3U's travelling flint combo."""

from revision4 import *
from dispatch_r3 import call
import choices
import numpy as np

PROGRAMS = drive.PROGRAMS.copy()
PROGRAMS[5] = ("Double flint strike", [(226, []), (224, [12]), (224, [12]), (225, [])])
PROGRAMS[6] = ("Retreating flint strike", [(227, [11])])
PROGRAMS[11] = (
    "Triple flint strike",
    [(226, []), (224, [12]), (224, [12]), (224, [12]), (225, [])],
)
# Leave the looping portion of 224 after the full fire window (28..37).
CUTOFF = {224: 40}
LUNGE = 0x25B
TURN = 0x170600


def bindings():
    return drive.bindings() | {224: LUNGE}


def path():
    # Cafe em003 at 0x2332754 evaluates a linear speed curve from
    # 0x101e5d24 with 0x2546834. The range scale from 0x2546878 is
    # clamped to 0.8..4.0. Use 1x, the 300-unit approach, for GU.
    pairs = np.array(up(">14f", rodata(), 0x101E5D24 - 0x1010A000)).reshape(-1, 2)
    assert pairs.tolist() == [
        [0, 0],
        [1, 18],
        [8, 9],
        [18, 7],
        [32, 2],
        [40, 0],
        [-1, 0],
    ]
    speed = np.interp(np.arange(97), *pairs[:-1].T)
    return np.r_[0.0, np.cumsum((speed[1:] + speed[:-1]) * 0.5)]


def lunge(d):
    # Use directory alignment padding for an extra entry. Every previous
    # clip retains its exact header and data, including unmodified 224.
    indices = clips(d, "<")
    count = len(indices)
    assert 0x200 + count == LUNGE
    end = 8 + 4 * count
    assert min(h for h in indices if h) >= end + 4 and not any(d[end : end + 4])
    old = indices[drive.bindings()[224] & 255]
    hdr = bytearray(d[old : old + 60])
    first, n, f, l = up("<4I", hdr)
    assert (f, l) == (97, 38)
    tracks = [src.motion.rawtrack(d, first + 36 * j) for j in range(n)]
    root = tracks[0][0]
    assert root[:4] == bytes((1, 4, 0, 255))
    z = path()
    xyz = np.column_stack([np.zeros(f), np.zeros(f), z, np.ones(f)])
    root[1] = 1
    tracks[0] = src.retime.encode(root, xyz, 0xFFFFFFFF)
    root[1] = 4
    put("<I", hdr, 12, 0xFFFFFFFF)
    put("<f", hdr, 24, z[-1])
    out = bytearray(d)
    out += bytes(-len(out) % 16)
    pos = len(out)
    put("<H", out, 6, count + 1)
    put("<I", out, end, pos)
    out += hdr + bytes(4)
    src.motion.packbank(out, pos, out, tracks)
    assert out[end + 4 : len(d)] == d[end + 4 :]
    return bytes(out)


# GU uses both calls to subroutines (14 xx) and inline actions (00 07 xx).
# Mixed rolls, especially the G patterns, were skipped by the R3 translator.
ROLL = re.compile(rb"\x02\x00((?:\x02\x01.+?)+?)\x02\xff", re.S)
BANKS = (3, 4, 9, 15, 16, 19, 20, 21, 22)
GROUND = {
    1,
    7,
    14,
    24,
    42,
    58,
    62,
    104,
    105,
    109,
    110,
    111,
    112,
    113,
    114,
    116,
    120,
    121,
    123,
    124,
}
DIRECT = {109, 110, 115}


def options(match):
    # 0x00 02 01 is itself a valid action. Only accept fully decoded
    # rows of the supported subset, with independent weight checks.
    records = []
    for x in match[1].split(b"\x02\x01")[1:]:
        assert len(x) >= 3
        records.append((x[0], x[1:]))
    assert sum(p for p, _ in records) == 100 and all(p > 0 for p, _ in records), records
    return records


def narrow(records, take):
    # Apportion by largest remainder, preserving every original branch.
    vals = [p * (100 - take) for p, _ in records]
    w = [max(1, p // 100) for p in vals]
    remain = 100 - take - sum(w)
    assert 0 <= remain <= len(w)
    for i in sorted(range(len(w)), key=lambda i: vals[i] - 100 * w[i], reverse=True)[
        :remain
    ]:
        w[i] += 1
    return [(p, b) for p, (_, b) in zip(w, records)]


def scripts(d):
    ver, groups = emc.parse(d)
    assert len(groups[1]) == 125
    audit = []
    for bank in BANKS:
        seq = 0

        def add(m):
            nonlocal seq
            items = options(m)
            calls = {b[1] for p, b in items if len(b) == 2 and b[0] == 20}
            if not calls & GROUND:
                return m[0]
            # Add a single inline action to each eligible ground roll.
            # Use a smaller share when it already calls a clap sequence.
            share = 12 if calls & {114, 116, 120, 121, 123, 124} else 20
            action = (109, 115, 110, 109, 115)[seq % 5]
            if 114 in calls:
                action = 109 if seq % 2 == 0 else 115
            seq += 1
            options2 = narrow(items, share) + [(share, bytes([0, 7, action]))]
            audit.append(
                dict(
                    bank=bank,
                    offset=m.start(),
                    action=action,
                    weight=share,
                    mixed=choices.PICK.fullmatch(m[0]) is None,
                )
            )
            return (
                b"\x02\0"
                + b"".join(bytes([2, 1, p]) + b for p, b in options2)
                + b"\x02\xff"
            )

        groups[0][bank] = ROLL.sub(add, groups[0][bank])
    result = emc.build(groups, ver)
    assert emc.parse(result) == (ver, groups)
    assert {a["bank"] for a in audit} == set(BANKS)
    return result, audit


def route():
    # Use the same 0x800 turn step as Cafe 0x2332690. Turn during
    # the preparatory clacks only, then commit to the attack direction.
    return runtime.asm(
        TURN,
        f"""
    ldrb r0,[r7,#6]
    cmp r0,#226
    bne #{combat.HELPER}
    cmp r9,#20
    bhs settled
    push {{r4,lr}}
    mov r0,r4
    mov r1,#0x800
    mov r2,#0
    {call(0x76CC4)}
    pop {{r4,lr}}
    settled:
    mov r0,#0
    bx lr
    """,
    )


def module(ns):
    def body(hook, **kwargs):
        return drive.entry(
            aliases="cmp r11,#0;cmpne r11,#3;moveq r11,#105",
            per_tick=f"bl #{hook};cmp r0,#1;beq handled",
            overrides=combat.BITES,
            **kwargs,
        )

    b = bytearray(ns)
    off, va, n = up("<3I", ns, 16)
    assert (off, va) == (256, 0)
    old = body(combat.HELPER)
    new = body(TURN, programs=PROGRAMS, motions=bindings(), cutoffs=CUTOFF)
    start = off + drive.PC
    assert b[start : start + len(old)] == old and not any(
        b[start + len(old) : start + len(new)]
    )
    b[start : start + max(len(old), len(new))] = new.ljust(
        max(len(old), len(new)), b"\0"
    )
    extra = route()
    assert (
        combat.HELPER + len(combat.helper()) <= TURN
        and TURN + len(extra) <= 0x170800 <= n
    )
    assert not any(b[off + TURN : off + TURN + len(extra)])
    b[off + TURN : off + TURN + len(extra)] = extra
    b[160:192] = hashlib.sha256(b[off : off + n]).digest()
    return bytes(b)
