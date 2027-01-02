"""R21 reorders only the R20 High Rank hunts, preserving the save-indexed list."""

import json
from struct import iter_unpack

from base import NX, OUT, P, arc, archive, arcpack, ext, quest, read, sha, writezip
from hr_data import HUNTS, QUESTS
from hr_module import STRIDE, TABLE
from hr_quests import GATES
from runtime import NS, asm

DEST = OUT / "MH3U-High-Rank-R21"
PREV = OUT / "MH3U-High-Rank-R20"
INPUT = PREV / "MH3U-R20-Complete-V3-Patch.zip"
DIGEST = "c1212106f22072ebb7bbbeee4eea97147d29e094b90b3c0c88a0aa69bff39925"
UPDATE = DEST / "MH3U-R20-to-R21-Quest-Order.zip"
FULL = DEST / "MH3U-R21-Complete-V3-Patch.zip"
UNDO = DEST / "Restore-R20-Quest-Order.zip"

# (new star, last displayed quest of the related group, R20 quests).
# Some related quests are inserted by Definitive itself. Their displayed
# position, rather than their position in quest_group, is what matters.
GROUPS = (
    (7, 728, (851, 753)),  # Great Maccao
    (7, 737, (751, 752)),  # Yian Kut-Ku and Blue Yian Kut-Ku
    (7, 717, (852,)),  # Barroth
    (7, 716, (754,)),  # Royal Ludroth
    (8, 805, (853, 854)),  # Khezu
    (8, 832, (1087,)),  # Uragaan
    (9, 901, (1086,)),  # Barioth
    (9, 904, (1088,)),  # Lagiacrus
    (9, 649, (855,)),  # Dah'ren Mohran
    (4, 10450, (10461, 10462)),
    (4, 10452, (10561, 10463)),  # Great Maccao and Great Jaggi
    (4, 10430, (10464,)),
    (5, 10549, (10563, 10564)),  # Khezu and Red Khezu, before multi-target quests
    (5, 10520, (10687,)),
    (5, 10544, (10562,)),
    (6, 10670, (10686,)),
    (6, 10626, (10786,)),
    (7, 10677, (10688,)),
)
STARS = {q: star for star, _, group in GROUPS for q in group}
MOVED = {q: star for q, star in STARS.items() if q // 100 % 100 != star}
assert STARS.keys() == QUESTS.keys() and sum(len(g) for _, _, g in GROUPS) == 24
assert len(MOVED) == 10


def gate(q):
    return GATES[STARS[q] + (100 if q >= 10000 else 0)]


OLD = 0x183400
NEW = 0x183340
END = 0x183EC8
COUNT = 222
AWARD = 0x146500


def seating(rows):
    assert len(rows) == COUNT
    known = {q: anchor for q, anchor, _ in rows}
    assert len(known) == len(rows) and not known.keys() & STARS.keys()
    result = list(rows)
    for _, lead, group in GROUPS:
        if lead in known:
            # The existing insertion sort is stable for rows with the same anchor.
            # Insert after this particular row, keeping unrelated mixed hunts later.
            at = next(i for i, row in enumerate(result) if row[0] == lead) + 1
            anchor = known[lead]
        else:
            at = next(
                (i for i, row in enumerate(result) if row[1] == lead), len(result)
            )
            anchor = lead
        # 254 uses the local quest record check in MH3uV3 (SandyFix).
        result[at:at] = [(q, anchor, 254) for q in group]
    assert [row for row in result if row[0] not in STARS] == rows
    assert len(result) == 246 and len(result) <= 255
    return result


def module(raw):
    assert (
        sha(raw) == "054391d72e119c076ea11debb9e5ac2c43524ad24dc7590eea9523818fe18e50"
    )
    off, va, size = read("<III", raw, 16)
    assert (off, va, size) == (256, 0, 0x184000)
    out = bytearray(raw)

    def patch(pc, old, new):
        assert len(old) == len(new) and out[off + pc : off + pc + len(old)] == old, hex(
            pc
        )
        out[off + pc : off + pc + len(old)] = new

    def op(pc, old, new):
        patch(pc, asm(pc, old), asm(pc, new))

    # Use the zero space on both sides of the original table. Two pointer
    # literals serve the anchor scan and the record lookup respectively.
    source = raw[off + OLD : off + OLD + 12 * COUNT]
    rows = seating(list(iter_unpack("<III", source)))
    data = b"".join(P("<III", *row) for row in rows)
    assert NEW + len(data) == END
    patch(NEW, bytes(OLD - NEW) + source + bytes(END - OLD - len(source)), data)
    for site, literal in [(0x1539A8, 0x153FF0), (0x153CC8, 0x154048)]:
        patch(literal, P("<I", OLD - site - 8), P("<I", NEW - site - 8))
    op(0x1538F4, f"mov r1,#{COUNT}", f"mov r1,#{len(rows)}")

    # Quest IDs and clear-bit positions stay fixed. Only the two unlock
    # references of each pair can change in the existing dispatch records.
    for i, h in enumerate(HUNTS):
        for j, q in enumerate(h.ids):
            patch(
                TABLE + STRIDE * i + 12 + j * 4,
                P("<I", GATES[q // 100]),
                P("<I", gate(q)),
            )

    # Existing quest_award_star hook: the interrupted instruction is
    # rsb r9,r2,r1,lsr #5. Override the saved subtrahend only for moved IDs.
    # r0 points to the saved registers, [r0] is id // 100 and [r0+16] is id % 100.
    code = ["ldr r1,[r0]", "ldr r2,[r0,#16]", "mov r3,#100", "mla r2,r1,r3,r2"]
    for q, star in sorted(MOVED.items()):
        code.extend(
            [
                f"movw r3,#{q}",
                "cmp r2,r3",
                f"moveq r1,#{q // 100 - star}",
                "beq #0x182a4c",
            ]
        )
    code.append("b #0x173930")
    extension = asm(AWARD, ";".join(code))
    assert AWARD + len(extension) <= 0x146A00
    patch(AWARD, bytes(len(extension)), extension)
    op(0x1878, "bl #0x173930", f"bl #{AWARD}")
    out[160:192] = bytes.fromhex(sha(out[off : off + size]))
    return bytes(out)


def changes(before):
    changed = {NS: module(before[NS])}
    for q, star in MOVED.items():
        p = NX + ext(q)
        a = NX + quest(q)
        old = before[p]
        assert old[18:20] == bytes([q // 100 % 100, 3])
        header = old[:18] + bytes([star]) + old[19:]
        rows = arcpack.read(before[a])[1]
        assert [d for k, t, d in rows if k.endswith(f"questData_{q:07}")] == [old]
        changed[p] = header
        changed[a] = arc(
            [
                (k, t, header if k.endswith(f"questData_{q:07}") else d)
                for k, t, d in rows
            ]
        )
    assert len(changed) == 21 and all(v != before[k] for k, v in changed.items())
    return changed


def checker(info, prior):
    original = (PREV / "Check-R20.html").read_text()
    head, rest = original.split("const spec = ", 1)
    spec, n = json.JSONDecoder().raw_decode(rest)
    spec["expected"] = {k: v["sha256"] for k, v in info["files"].items()}
    spec["earlier"] = {k: sha(v) for k, v in prior.items()}
    head = head.replace("R20", "R21")
    tail = (
        rest[n:]
        .replace("complete R20", "complete R21")
        .replace("matching R19", "matching R20")
    )
    tail = tail.replace(
        "look for Noisy Neighbor at Village 7★ or Hub 4★ once unlocked",
        "look for Noisy Neighbor just after the Kut-Ku quests at Village 7★ or Hub 4★",
    )
    (DEST / "Check-R21.html").write_text(
        head + "const spec = " + json.dumps(spec, separators=(",", ":")) + tail
    )


def build():
    with archive(INPUT, DIGEST) as z:
        before = {k: z.read(k) for k in z.namelist()}
    info = json.loads((PREV / "build.json").read_text())
    assert info["revision"] == 20 and info["sha256"] == DIGEST and len(before) == 577
    assert all(sha(d) == info["files"][k]["sha256"] for k, d in before.items())
    delta = changes(before)
    full = before | delta
    undo = {k: before[k] for k in delta}
    for path, parts in [(UPDATE, delta), (UNDO, undo), (FULL, full)]:
        writezip(path, parts)
        print(
            path.name,
            len(parts),
            path.stat().st_size,
            sha(path.read_bytes()),
            flush=True,
        )
    info.update(
        revision=21,
        previous=DIGEST,
        sha256=sha(FULL.read_bytes()),
        delta=sha(UPDATE.read_bytes()),
        rollback=sha(UNDO.read_bytes()),
    )
    for k, d in delta.items():
        info["files"][k].update(sha256=sha(d), size=len(d))
    for row in info["quests"]:
        q = row["id"]
        row.update(
            star=STARS[q],
            previous_star=q // 100 % 100,
            gate=gate(q),
            after=next((lead, *g)[g.index(q)] for _, lead, g in GROUPS if q in g),
        )
    (DEST / "build.json").write_text(
        json.dumps(info, indent=2, ensure_ascii=False) + "\n"
    )
    checker(info, undo)


if __name__ == "__main__":
    build()
