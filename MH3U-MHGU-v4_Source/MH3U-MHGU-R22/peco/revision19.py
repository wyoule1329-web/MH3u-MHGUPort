"""R19. Separate the two em008 variants across consecutive G1 hunts."""

import json
import re
import struct
from collections import defaultdict

import revision18 as r18
import runtime as rt
from crimson_gear import CID, CQ
from loot import resid
from scan import HOST, ID, OUT, Q, arc, archive, pk, readarc, sha, up, writezip

BASE18 = "c9f3dccd79affcffe15132e6f106aa46371ac2097fad67829d067b7df59910f0"
R19 = OUT / "Qurupeco-R19"
UPDATE = R19 / "Qurupeco-R18-to-R19-Hunt-Fix.zip"
FULL = R19 / "Qurupeco-R19-Complete-V3-Patch.zip"
UNDO = R19 / "Restore-R18-Hunts.zip"
ACTORS = r18.ACTORS
PATH = re.compile(rb"(?:effect|enemy|sound|shell)\\[0-9A-Za-z_+\\./-]+")
# Both models and all three texture planes, matching material and visibility
# resource, effect list and the shell files referring to it, the shell index,
# elemental contact table, tuning, travel data and G-rank carves.
PRIVATE = (
    0,
    1,
    2,
    3,
    4,
    5,
    392,
    481,
    482,
    513,
    524,
    525,
    526,
    531,
    536,
    537,
    538,
    539,
    540,
    545,
)
ACTIVE, REQUEST, FIND, TABLE = 0x145800, 0x145860, 0x1458E0, 0x145A00
# The battle, party, part, spark, name, icon and loot selectors must agree
# with the archive request. The V3 paired-hunt helper also serves the tally.
PLAY = (
    0x144030,
    0x14424C,
    0x14442C,
    0x16F9DC,
    0x1705A4,
    0x173284,
    0x173A00,
    0x173A5C,
    0x1744C0,
    0x174764,
    0x1747A4,
)


def load18():
    info = json.loads((r18.R18 / "build.json").read_text())
    assert info["revision"] == 18 and info["sha256"] == BASE18
    with archive(r18.FULL, BASE18) as z:
        before = {k: z.read(k) for k in z.namelist()}
    assert len(before) == 97 and set(before) == set(info["files"])
    assert all(sha(v) == info["files"][k]["sha256"] for k, v in before.items())
    return before, info


def key(row):
    return resid(row[0]), row[1]


def members(data):
    magic, ver, n = up("<4sHH", data)
    assert magic == b"ARCS" and ver == 17 and len(data) == 12 + n * 8
    result = list(struct.iter_unpack("<II", data[12:]))
    assert len(set(result)) == len(result)
    return result


def shell_index(old, rows, regular):
    # The Crimson list inherited the regular fire-effect key in slot 174.
    # Resolve each entry to the actual row in this variant first. Preserve
    # the original order and append dependencies for the stamina projectile.
    data = old[525][2]
    original = members(data)
    assert len(original) == 503 and original[174] == key(regular[365])
    slots = {key(row): i for i, row in enumerate(old)}
    assert set(original) - slots.keys() == (
        set() if len(old) == 546 else {original[174]}
    )
    selected = [slots.get(x, 365) for x in original]
    assert selected[174] == 365
    by_path = defaultdict(set)
    for i, (name, _, _) in enumerate(rows):
        by_path[name].add(i)
    used = set(selected)
    for i in selected:
        for path in PATH.findall(rows[i][2]):
            name = path.decode()
            assert name in by_path
            for j in sorted(by_path[name]):
                if j not in used:
                    used.add(j)
                    selected.append(j)
    additions = used - set(selected[:503])
    assert additions == set(range(386, 392)) | ({546} if len(old) > 546 else set())
    return (
        data[:6]
        + pk("<H", len(selected))
        + data[8:12]
        + b"".join(pk("<II", *key(rows[j])) for j in selected)
    )


def isolate(rows, number, regular):
    renamed = {
        rows[i][0]: rows[i][0].replace("em008_00", f"em008_{number}") for i in PRIVATE
    }
    assert all(len(a) == len(b) < 64 and a != b for a, b in renamed.items())
    result = []
    for j, (name, kind, raw) in enumerate(rows):
        assert (j in PRIVATE) == (name in renamed)
        updated = PATH.sub(
            lambda m: renamed.get(m.group().decode(), m.group().decode()).encode(), raw
        )
        assert len(updated) == len(raw) and (updated == raw or j in (3, 482, 513, 524))
        result.append((renamed.get(name, name), kind, updated))
    result[525] = (*result[525][:2], shell_index(rows, result, regular))
    return result


def module(raw, table):
    # Adapt the V3 Baleful v5 paired-quest approach. Keep the original
    # Kut-Ku objective and let the existing result-carve handler go first.
    out = bytearray(raw)
    off, va, n = up("<III", raw, 16)
    assert (off, va, n) == (256, 0, 0x184000) and raw[160:192] == bytes.fromhex(
        sha(raw[off : off + n])
    )
    assert not any(raw[off + ACTIVE : off + TABLE + 16 * len(table)])

    def branch(site, original, target, opcode="bl"):
        p = off + site
        assert raw[p : p + 4] == rt.asm(site, f"{opcode} #{original}"), hex(site)
        out[p : p + 4] = rt.asm(site, f"{opcode} #{target}")

    def emit(addr, code, end):
        data = rt.asm(addr, code)
        assert addr + len(data) <= end
        out[off + addr : off + addr + len(data)] = data

    # 108c0 leaves the relocated main base and sQuest offset in r1 and r2.
    # A nonzero, unrelated posted ID keeps the original resolver's result.
    emit(
        ACTIVE,
        f"""
        push {{r3,lr}}
        bl #0x108c0
        movw r3,#{Q}
        sub r3,r0,r3
        cmp r3,#1
        pophi {{r3,pc}}
        ldr r3,[r1,r2]
        cmp r3,#0
        popeq {{r3,pc}}
        ldr r3,[r3,#0xe0]
        movw r2,#{Q}
        sub r2,r3,r2
        cmp r2,#1
        movls r0,r3
        movw r2,#0xad90
        movt r2,#0x188
        pop {{r3,pc}}
    """,
        REQUEST,
    )
    # Accept the native request and either cached private ID. Only the
    # low halfword belongs to the actor ID on this request.
    emit(
        REQUEST,
        f"""
        ldrh r1,[r0,#4]
        cmp r1,#{HOST}
        movwne r2,#{ID}
        cmpne r1,r2
        movwne r2,#{CID}
        cmpne r1,r2
        bne #0x1732e0
        push {{r4,lr}}
        mov r4,r0
        bl #{ACTIVE}
        movw r1,#{Q}
        sub r2,r0,r1
        cmp r2,#1
        mov r0,r4
        pop {{r4,lr}}
        bhi #0x1732e0
        movw r1,#{ID}
        add r1,r1,r2,lsl #8
        strh r1,[r0,#4]
        mov r0,#0
        bx lr
    """,
        FIND,
    )
    # 174c40 already checked file bounds and handled shared V3 carves.
    # Match full path hash AND type. No persistent handles or quest state.
    emit(
        FIND,
        f"""
        push {{r4-r8,lr}}
        mov r4,r0
        bl #{ACTIVE}
        movw r5,#{Q}
        sub r5,r0,r5
        cmp r5,#1
        bhi fallback
        mov r6,r1
        movw r1,#0xce0
        movt r1,#0x15a
        add r1,r6,r1
        ldr r2,[r4,#4]
        add r1,r1,r2,lsl #3
        ldr r2,[r1]
        ldr r3,[r1,#4]
        adr r7,offset
        ldr r8,[r7]
        add r7,r7,r8
        mov r8,#{len(table)}
    scan:
        ldm r7!,{{r0,r1}}
        cmp r0,r2
        cmpeq r1,r3
        beq matched
        add r7,r7,#8
        subs r8,r8,#1
        bne scan
    fallback:
        mov r0,r4
        pop {{r4-r8,lr}}
        b #0x173360
    matched:
        movw r1,#0x6a64
        movt r1,#0x212
        ldr r0,[r6,r1]
        cmp r0,#0
        beq fallback
        ldr r1,[r0]
        ldr r1,[r1,#0x38]
        ldr r2,[r7,r5,lsl #2]
        blx r1
        cmp r0,#0
        beq fallback
        str r0,[r4]
        mov r0,#1
        pop {{r4-r8,pc}}
    offset:
        .word 0x12344321
    """,
        TABLE,
    )
    p = out.index(pk("<I", 0x12344321), off + FIND, off + TABLE)
    out[p : p + 4] = pk("<I", off + TABLE - p)
    block = b"".join(pk("<4I", *line) for line in table)
    out[off + TABLE : off + TABLE + len(block)] = block
    branch(0x28C, 0x173980, REQUEST)
    branch(0x174D04, 0x173360, FIND, "b")
    for site in PLAY:
        branch(site, 0x108C0, ACTIVE)
    assert len(raw) == len(out)
    out[160:192] = bytes.fromhex(sha(out[off : off + n]))
    return bytes(out)


def build(before):
    regular, crimson = [readarc(before[k])[1] for k in ACTORS]
    assert (
        len(regular) == 546
        and len(crimson) == 547
        and all(regular[i][:2] == crimson[i][:2] for i in PRIVATE)
    )
    variants = [
        isolate(x, number, regular) for x, number in ((regular, 12), (crimson, 13))
    ]
    a, b = [{key(row): row[2] for row in variant} for variant in variants]
    assert all(a[k] == b[k] for k in a.keys() & b.keys())
    table = [
        (*key(regular[i]), key(variants[0][i])[0], key(variants[1][i])[0])
        for i in PRIVATE
    ]
    assert len({row[:2] for row in table}) == len(PRIVATE)
    return {
        **{name: arc(rows) for name, rows in zip(ACTORS, variants, strict=True)},
        rt.NS: module(before[rt.NS], table),
    }


def assemble():
    before, info = load18()
    edits = build(before)
    for dest, parts in [
        (FULL, before | edits),
        (UPDATE, edits),
        (UNDO, {k: before[k] for k in edits}),
    ]:
        writezip(dest, parts)
        print(dest.name, dest.stat().st_size, sha(dest.read_bytes()), flush=True)
    for path, data in edits.items():
        info["files"][path].update(size=len(data), sha256=sha(data))
    info.update(
        revision=19,
        previous=BASE18,
        sha256=sha(FULL.read_bytes()),
        delta=sha(UPDATE.read_bytes()),
        rollback=sha(UNDO.read_bytes()),
        r19={"changed": list(edits), "quests": [Q, CQ], "separate_rows": list(PRIVATE)},
    )
    (R19 / "build.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    assemble()
