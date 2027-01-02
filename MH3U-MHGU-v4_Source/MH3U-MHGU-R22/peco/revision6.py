"""Qurupeco R6. Ground cues, call and flinch motions, G1 size and flint alignment."""

from revision5 import *

R6 = OUT / "Qurupeco-R6"
BASE5 = "604496e862b30fabaf6c1aaf98cb8e718eb5c02855dcd3a295fbfc7c87a08418"
DELTA6 = R6 / "Qurupeco-G1-R5-to-R6.zip"
PATCH6 = R6 / "Qurupeco-G1-R6-V3-patch.zip"
PERCENT = 125
DATA = NX + ext(Q)
QUEST = NX + quest(Q)


def load5():
    with archive(PATCH5, BASE5) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    meta = json.loads((R5 / "build.json").read_text())
    assert len(parts) == 44 and all(
        sha(d) == meta["files"][k]["sha256"] for k, d in parts.items()
    )
    return parts, meta


def sequences():
    seg = src.retime.segment
    # The native song fallback omitted the entire middle phrase. Match
    # the private program's intake, call and release, including sac joints.
    # 0/101 also has a stationary host display with five ground cues.
    edits = {
        (0, 101): [
            seg(200, 0, 0, 45, 50, 105, 125, 126, 164),
            seg(202, 111, 0, 141, 45, 181, 94, 217, 152, 260, 220),
            seg(201, 244, 0, 300, 70),
        ],
        (2, 1): [
            seg(200, 0, 0, 172, 172),
            seg(202, 165, 0, 385, 220),
            seg(201, 382, 0, 452, 70),
        ],
        # Three dips at the paired effect cues. Loop 100..230 repeats
        # the final two with the same approach pose at each endpoint.
        (0, 113): [
            seg(
                222,
                0,
                0,
                24,
                16,
                44,
                26,
                57,
                31,
                77,
                36,
                90,
                42,
                110,
                52,
                144,
                64,
                158,
                68,
                177,
                76,
                210,
                87,
                218,
                88,
            ),
            seg(222, 193, 35, 220, 42, 230, 47),
        ],
        # 0x73 can start at 0 or 60. Use two low scoops followed by a
        # visible lift and another dip, then settle back into loop tick 6.
        (0, 115): [
            seg(47, 0, 0, 6, 0, 30, 65, 47, 94, 63, 114, 84, 153, 103, 180),
            seg(222, 94, 87, 121, 98, 140, 109, 154, 114),
            seg(47, 136, 16, 162, 55, 177, 68, 186, 109, 210, 180),
            seg(200, 197, 0, 278, 100, 315, 172),
            seg(201, 301, 0, 351, 70),
            seg(47, 340, 0, 385, 67, 401, 108, 420, 138, 447, 180),
            seg(221, 438, 0, 469, 30, 491, 56, 525, 93, 566, 120),
        ],
        # Pop out of the sand at 39 and snap back down at 119.
        (2, 40): [
            seg(222, 0, 96, 10, 87, 21, 98, 38, 112),
            seg(9, 29, 0, 55, 10, 86, 25, 119, 56, 154, 84),
        ],
        # Single native reactions terminate with no separate get-up.
        # In particular 3/103 shared 130 with the lethal pitfall slot.
        (3, 28): [seg(108, 0, 0, 59, 47, 90, 77, 202, 170)],
        (3, 102): [seg(100, 0, 0, 168, 180)],
        (3, 103): [seg(101, 0, 0, 152, 210)],
    }
    for i in (17, 18):
        # Preserve the running or standing opener and the timed final
        # bite. Use the end of the peck for short pulls at the dirt cues.
        # Only lift the bill part way during the embedded struggle.
        n = 495 if i == 17 else 487
        opener, _, _, snap = src.retime.plan((2, i), n, 0xFFFFFFFF)
        down = 170 if i == 17 else 153
        release = 369 if i == 17 else 360
        pulls = [
            down - 23,
            89,
            down,
            98,
            down + 22,
            106,
            216,
            98,
            233,
            105,
            251,
            98,
            271,
            107,
            291,
            98,
            307,
            105,
            323,
            98,
            336,
            106,
            350,
            98,
            release,
            105,
            release + 17,
            116,
        ]
        edits[2, i] = [opener, seg(222, *pulls), snap]
    return edits


def patch_bank(d, b, plans):
    # Keep the NX headers and pointers of all other motions, including
    # R5's extra flint lunge. Only redirect local pose payloads.
    out = bytearray(d)
    for (bank, i), plan in plans.items():
        if bank != b:
            continue
        h = clips(d, "<")[i]
        p, count, n, loop = up("<4I", d, h)
        tr = src.retime.animate((b, i), n, loop, plan)
        jaw = tr[4, 0]
        jaw[:, 1:3] = 0
        jaw /= np.linalg.norm(jaw, axis=1, keepdims=True)
        for a in range(p, p + 36 * count, 36):
            key = d[a + 3], d[a + 1]
            if key[0] == 255:
                continue
            vals = tr.pop(key)
            head, bounds, payload = src.retime.encode(
                bytearray(d[a : a + 36]), vals, loop
            )
            put("<I", head, 32, src.motion.put(out, bounds) if bounds else 0)
            put(
                "<II",
                head,
                8,
                len(payload),
                src.motion.put(out, payload) if payload else 0,
            )
            out[a : a + 36] = head
        assert set(tr) == {(137, 0), (4, 2)}
    return bytes(out)


# 202 is a phase tag used only by 7/111. Bind that tag to the full
# composite and use its last tick. This avoids separately starting two
# looped clips before release and makes GU's head puff cues available.
PROGRAMS = fl.PROGRAMS.copy()
PROGRAMS[7] = ("Song", [(202, [])])
CUTOFF = fl.CUTOFF | {202: 452}


def bindings():
    return fl.bindings() | {202: 0x201}


def song_entry(programs, motions, cutoffs):
    return drive.entry(
        aliases="cmp r11,#0;cmpne r11,#3;moveq r11,#105",
        per_tick=f"bl #{fl.TURN};cmp r0,#1;beq handled",
        overrides=combat.BITES,
        programs=programs,
        motions=motions,
        cutoffs=cutoffs,
    )


def module6(ns):
    b = bytearray(ns)
    off, va, n = up("<3I", b, 16)
    assert (off, va) == (256, 0)
    old = song_entry(fl.PROGRAMS, fl.bindings(), fl.CUTOFF)
    new = song_entry(PROGRAMS, bindings(), CUTOFF)
    start = off + drive.PC
    assert len(new) + 32 == len(old) and b[start : start + len(old)] == old
    b[start : start + len(old)] = new.ljust(len(old), b"\0")
    prev = combat.helper()
    data = combat.helper(scaled=True)
    pos = off + combat.HELPER
    assert len(data) == len(prev) + 16 and pos + len(data) <= off + fl.TURN
    assert b[pos : pos + len(data)] == prev.ljust(len(data), b"\0")
    b[pos : pos + len(data)] = data
    b[160:192] = hashlib.sha256(b[off : off + n]).digest()
    return bytes(b)


def grow(parts):
    rows = readarc(parts[QUEST])[1]
    k, t, d = rows[17]
    assert k.replace(chr(92), "/") + ".ext" == ext(Q) and d == parts[DATA]
    assert up("<HBBBBBBBHBB", d, 100) == (8, 0, 0, 1, 68, 81, 84, 2, 100, 5, 3)
    parts[DATA] = d[:109] + pk("<H", PERCENT) + d[111:]
    rows[17] = (k, t, parts[DATA])
    parts[QUEST] = arc(rows)


def build6():
    parts, meta = load5()
    rows = readarc(parts[ACTOR])[1]
    plans = sequences()
    for b in sorted({b for b, i in plans}):
        k, t, d = rows[6 + b]
        rows[6 + b] = (k, t, patch_bank(d, b, plans))
    parts[ACTOR] = arc(rows)
    grow(parts)
    parts[runtime.NS] = module6(parts[runtime.NS])
    update = {k: parts[k] for k in (ACTOR, runtime.NS, QUEST, DATA)}
    for k, d in update.items():
        meta["files"][k].update(size=len(d), sha256=sha(d))
    for item in meta["motion_slots"]:
        key = tuple(item[:2])
        if key in plans:
            item[2] = [j for j, anchors in plans[key]]
    writezip(DELTA6, update)
    writezip(PATCH6, parts)
    meta.update(
        revision=6,
        programs=PROGRAMS,
        active_cutoffs=CUTOFF,
        source_bindings=bindings(),
        song_sequence=[200, 202, 201],
        previous=BASE5,
        delta=sha(DELTA6.read_bytes()),
        sha256=sha(PATCH6.read_bytes()),
        quest_size_percent=PERCENT,
        scaled_flash=True,
        retimed={f"{b}/{i}": plan for (b, i), plan in plans.items()},
    )
    (R6 / "build.json").write_text(json.dumps(meta, indent=2) + "\n")
    for fn, key in ((DELTA6, "delta"), (PATCH6, "sha256")):
        print(fn.name, fn.stat().st_size, meta[key])


if __name__ == "__main__":
    build6()
