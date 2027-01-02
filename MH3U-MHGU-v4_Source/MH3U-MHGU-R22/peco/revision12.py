"""R12 changes the guest in Thunder Without Rain without editing either bird."""

from crimson import (
    CUMULATIVE,
    DEST,
    CQ,
    Q,
    NX,
    OUT,
    rt,
    island,
    archive,
    original,
    readarc,
    quest,
    ext,
    gu,
    up,
    pk,
    arc,
    sha,
    writezip,
    json,
    SHARED,
)

BASE11 = "1062f86e1d363358b694c98790db47d6d1b149cc4f6ae349672f1fc2c3c60d59"
R12 = OUT / "Crimson-Qurupeco-R12"
DELTA = R12 / "Crimson-Qurupeco-Nargacuga-R11-to-R12.zip"
DIRECT = R12 / "Crimson-Qurupeco-G1-R10-to-R12.zip"
PATCH = R12 / "Both-Qurupecos-G1-R12-V3-patch.zip"
ROLLBACK = R12 / "Restore-R11-Rathian.zip"
QUEST = NX + quest(CQ)
HEADER = NX + ext(CQ)
LINK = NX + f"loc/quest/questLink/questLink_{CQ:07}.qdl"
CHANGES = {rt.NS, QUEST, HEADER, LINK}
NARGA = 37
AREA = 6
ZONES = tuple(sorted((*island.AREAS, AREA)))
GUEST_MASK = sum(1 << i for i in ZONES)
DONOR = 11470


def load11():
    with archive(CUMULATIVE, BASE11) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    info = json.loads((DEST / "build.json").read_text())
    assert info["sha256"] == BASE11 and len(parts) == 85
    assert all(sha(d) == info["files"][k]["sha256"] for k, d in parts.items())
    return parts, info


def swap(parts):
    rows = readarc(parts[QUEST])[1]
    assert (
        rows[1][0] == island.GUEST
        and rows[10][2] == parts[LINK]
        and rows[-1][2] == parts[HEADER]
    )
    # The native three-target hunt has the regular Nargacuga as boss 2.
    # Copy its complete spawn record, including the heading and coordinates.
    donor = readarc(gu(quest(DONOR)))[1]
    name, kind, spawn = next(x for x in donor if x[0].endswith("b_m06em037_00"))
    assert (
        kind == rows[1][1]
        and up("<II", spawn, 4) == (1, 0)
        and up("<I", spawn, 12) == (AREA,)
    )
    rows[1] = (name, kind, spawn)
    link = bytearray(parts[LINK])
    assert link[28:48] == pk("<I16s", kind, b"b_m06em001_00")
    link[28:48] = pk("<I16s", kind, name.split(chr(92))[-1].encode())
    rows[10] = (*rows[10][:2], bytes(link))
    # Retain R11 G1 multipliers, single objective and Crimson-only portrait.
    data = bytearray(parts[HEADER])
    guest = gu(ext(DONOR))[113:126]
    assert guest[:5] == pk("<HBBB", NARGA, 0, 0, 1) and guest[9:] == data[122:126]
    data[113:126] = guest[:5] + data[118:122] + guest[9:]
    assert [i for i, (a, b) in enumerate(zip(data, parts[HEADER])) if a != b] == [113]
    rows[-1] = (*rows[-1][:2], bytes(data))
    return {QUEST: arc(rows), LINK: bytes(link), HEADER: bytes(data)}


def guests(raw):
    ns = bytearray(raw)

    def patch(pc, before, after):
        p = 256 + pc
        assert len(before) == len(after) and ns[p : p + len(before)] == before, hex(pc)
        ns[p : p + len(after)] = after

    def op(pc, a, b):
        patch(pc, rt.asm(pc, a), rt.asm(pc, b))

    # Filter the two guests by quest before updating shared state. The local
    # r7 value of 1 selects the existing guest branch. It is never written
    # into the actor. The other species still enter the original host checks.
    start = 0x144240
    code = rt.asm(
        start,
        f"""
        cmp r7,#1
        cmpne r7,#{NARGA}
        bne #0x144020
        bl #0x108c0
        cmp r7,#1
        movweq r1,#{Q}
        movwne r1,#{CQ}
        mov r7,#1
        b #0x144038""",
    )
    assert start + len(code) < 0x144400
    patch(start, bytes(len(code)), code)
    op(0x14401C, "cmp r7,#1", f"b #{start}")
    # Only widen the source-room check. Crimson still sings in its own
    # five areas. The regular hunt keeps both original Sandy Plains masks.
    op(0x174770, f"movweq r0,#{island.MASK}", f"movweq r0,#{GUEST_MASK}")
    pos, _, size = up("<III", ns, 16)
    assert pos == 256 and len(ns) == len(raw)
    ns[160:192] = bytes.fromhex(sha(ns[pos : pos + size]))
    return bytes(ns)


def assemble():
    prev, info = load11()
    base = original()
    change = swap(prev) | {rt.NS: guests(prev[rt.NS])}
    assert change.keys() == CHANGES and all(prev[k] != v for k, v in change.items())
    parts = prev | change
    direct = {k: v for k, v in parts.items() if base.get(k) != v}
    assert len(direct) == 44 and direct.keys() & base.keys() == SHARED
    back = {k: prev[k] for k in change}
    assert parts | back == prev and base | direct == parts
    for f, p in [(DELTA, change), (DIRECT, direct), (PATCH, parts), (ROLLBACK, back)]:
        writezip(f, p)
        print(f.name, f.stat().st_size, sha(f.read_bytes()))
    for k, v in change.items():
        info["files"][k].update(sha256=sha(v), size=len(v))
    info.update(
        revision=12,
        previous=BASE11,
        guest="Nargacuga",
        guest_area=AREA,
        guest_species=NARGA,
        previous_r10=info["previous"],
        delta=sha(DELTA.read_bytes()),
        direct=sha(DIRECT.read_bytes()),
        sha256=sha(PATCH.read_bytes()),
        rollback=sha(ROLLBACK.read_bytes()),
    )
    (R12 / "build.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    assemble()
