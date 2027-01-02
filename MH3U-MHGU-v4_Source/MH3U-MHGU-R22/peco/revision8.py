"""R8 for the regular Qurupeco quest. Keep R7's motion streams unmodified."""

from revision7 import *
import calls_r8 as calls
import habitat_r8 as habitat
import xf

BASE7 = "aaf97c78345b6047d6cebbdf71b73288e0e447b75e9b48259bbcf3bda77e47f5"
R8 = OUT / "Qurupeco-R8"
PATCH8 = R8 / "Qurupeco-G1-R8-V3-patch.zip"
DELTA8 = R8 / "Qurupeco-G1-R7-to-R8.zip"
LINK = NX + "loc/quest/questLink/questLink_0011165.qdl"


def load7():
    with archive(PATCH7, BASE7) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    meta = json.loads((R7 / "build.json").read_text())
    assert len(parts) == 44 and all(
        sha(b) == meta["files"][k]["sha256"] for k, b in parts.items()
    )
    return parts, meta


def guest(parts):
    # V3 11290 is the regular Rathian in m40, unlike the pink 11281.
    donor = readarc(mod(quest(11290)))[1]
    key, kind, spawn = donor[0]
    assert key.endswith("b_m05em001_90") and up("<I", spawn, 12) == (3,)
    rows = readarc(parts[QUEST])[1]
    assert rows[17][2] == parts[DATA] and rows[9][2] == parts[LINK]
    # Second guaranteed spawn, independent of the objective list. Keep
    # the neutral resource for the remaining three unused boss slots.
    link = bytearray(parts[LINK])
    assert link[32:48].startswith(b"b_m00em000_00")
    # Keep the donor name with its exact bytes. The analogous _65
    # resource is already used for a different start in quest 11265.
    link[32:48] = pk("<16s", key.split(chr(92))[-1].encode())
    parts[LINK] = bytes(link)
    rows[9] = (*rows[9][:2], parts[LINK])
    d = bytearray(parts[DATA])
    assert d[113:165] == bytes(52) and d[215] == 0
    # Use the existing V3 G1 flier's quest multipliers and the regular
    # Rathian size, variation and AI grade from her G2 Sandy Plains hunt.
    d[113:126] = mod(ext(11290))[100:113]
    d[118:122] = mod(ext(11288))[105:109]
    assert up("<HBBBBBBBHBB", d, 113) == (1, 0, 0, 1, 59, 85, 84, 0, 100, 5, 3)
    d[215] = mod(ext(11290))[214]
    assert d[215] == 1
    parts[DATA] = bytes(d)
    rows[17] = (*rows[17][:2], parts[DATA])
    rows.insert(1, (key, kind, spawn))
    parts[QUEST] = arc(rows)


def damage(rows):
    # Head flinch group 6 and wing groups 1 and 2 already have dedicated
    # body shapes. Match em_status00 for their base durability. Keep the
    # GU reactions for the snout, tail, legs and unbreakable parts.
    tune = bytearray(rows[531][2])
    for slot in (1, 2, 6):
        points = up(">H", pe[8][2], 144 + 2 * slot)[0]
        put("<H", tune, 60 + 10 * slot, points)
    rows[531] = (*rows[531][:2], bytes(tune))
    # DTP block 0: part, low / high break ranks, reward bit. The sign
    # bit requires every member of the same group (GU 99f98..9a338).
    dtp = bytearray(rows[532][2])
    assert dtp[8] == 1 and dtp[77:81] == bytes([6, 2, 2, 1])
    # Cafe 0x23372ac requires head rank three. Its flint checks at
    # 0x2333130 and 0x2333144 accept any positive rank on each side.
    dtp[78:80] = bytes([3, 3])
    dtp[8] = 3
    dtp[81:81] = bytes([1, 1, 1, 0x82, 2, 1, 1, 0x82])
    rows[532] = (*rows[532][:2], bytes(dtp))
    # Do not let the host's ear or threat displays break the flints.
    # State 0 supplies the spawn mask. Idle/ear transitions leave the
    # three pairs to the replicated per-part mask writer.
    k, t, d = rows[5]
    root = xf.parse(d)
    for g in root["mPartsVisibleGroupList"]["mpArray"][1:]:
        entry = g["mPartsVisibleInfo"]["mpArray"][0]
        g["mPartsVisibleInfo"]["mpArray"] = dict(entry, パーツ番号=5, 描画=0)
    b = xf.build(d, root)
    assert xf.parse(b) == root
    rows[5] = (k, t, b)


def voices(d):
    # Preserve each old attack, including all R5 flint roll weights.
    # Add a 6% call to ground rolls without either existing song path.
    ver, g = emc.parse(d)
    audit = []
    for bank in fl.BANKS:

        def add(match):
            items = fl.options(match)
            if not any(b in (bytes((0, 7, j)) for j in fl.DIRECT) for _, b in items):
                return match[0]
            if any(b in (b"\x14u", b"\x14v", b"\x14w") for _, b in items):
                return match[0]
            available = [
                i
                for i, (_, b) in enumerate(items)
                if b not in (bytes((0, 7, j)) for j in fl.DIRECT)
            ]
            assert sum(items[i][0] - 1 for i in available) >= 6
            for _ in range(6):
                i = max(available, key=lambda i: items[i][0])
                p, cmd = items[i]
                items[i] = p - 1, cmd
            items.append((6, bytes([0, 7, 111])))
            assert sum(p for p, _ in items) == 100 and min(p for p, _ in items) > 0
            audit.append((bank, match.start()))
            return (
                b"\x02\0"
                + b"".join(bytes((2, 1, p)) + cmd for p, cmd in items)
                + b"\x02\xff"
            )

        g[0][bank] = fl.ROLL.sub(add, g[0][bank])
    result = emc.build(g, ver)
    assert emc.parse(result) == (ver, g) and len(audit) > 30
    return result, audit


def build8():
    parts, meta = load7()
    rows = readarc(parts[ACTOR])[1]
    damage(rows)
    # Cafe map 2 indexes 0x1003654f+2 for the injured retreat and
    # 0x10036552+2 for feeding. Both point at 9 (0x2337514, 0x23375d8).
    info = bytearray(rows[538][2])
    assert up("<3H", info, 442) == (0x3DC, 8, 512)
    put("<H", info, 444, 512)
    rows[538] = (*rows[538][:2], bytes(info))
    log = {}
    for i, handler, name in [
        (533, voices, "extra_song_rolls"),
        (539, habitat.select, "area_choices"),
        (540, habitat.patrol, "patrol"),
    ]:
        k, t, d = rows[i]
        b, log[name] = handler(d)
        rows[i] = (k, t, b)
    parts[ACTOR] = arc(rows)
    guest(parts)
    parts[runtime.NS] = calls.module(parts[runtime.NS])
    update = {k: parts[k] for k in (runtime.NS, ACTOR, QUEST, DATA, LINK)}
    for k, b in update.items():
        meta["files"][k].update(size=len(b), sha256=sha(b))
    writezip(DELTA8, update)
    writezip(PATCH8, parts)
    meta.update(
        revision=8,
        previous=BASE7,
        delta=sha(DELTA8.read_bytes()),
        sha256=sha(PATCH8.read_bytes()),
        r8=log
        | dict(
            guest="Rathian",
            guest_start=3,
            break_ranks={6: 3, 1: 1, 2: 1},
            call_ticks=[calls.SONG_RELEASE, calls.DISPLAY_RELEASE],
            buff_duration=calls.DURATION,
        ),
    )
    (R8 / "build.json").write_text(json.dumps(meta, indent=2) + "\n")
    for path, key in [(DELTA8, "delta"), (PATCH8, "sha256")]:
        print(path.name, path.stat().st_size, meta[key])


if __name__ == "__main__":
    build8()
