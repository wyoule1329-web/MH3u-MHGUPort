"""R15. Select Crimson's MH3U throat draw from the active animation."""

import json

import kinematics as kin
import numpy as np
import revision14 as r14
from crimson import ACTOR, CQ, OUT, archive, pk, readarc, rt, sha, up, writezip
from scan import clips, lm

BASE14 = "aebf83b140d63f66fb8a74b62416838a86cd19c783ef5626d70fd68bbce00062"
R15 = OUT / "Crimson-Qurupeco-R15"
UPDATE = R15 / "Crimson-Qurupeco-Sac-R14-to-R15.zip"
FULL = R15 / "Both-Qurupecos-G1-R15-V3-patch.zip"
UNDO = R15 / "Restore-R14-Sac.zip"
SITE = 0x14444C
SELECT = 0x1444C0
THRESHOLD = 2.0


def load14():
    with archive(r14.FULL, BASE14) as z:
        before = {k: z.read(k) for k in z.namelist()}
    info = json.loads((r14.R14 / "build.json").read_text())
    assert info["revision"] == 14 and info["sha256"] == BASE14
    assert len(before) == 85 and all(
        sha(b) == info["files"][k]["sha256"] for k, b in before.items()
    )
    return before, info


def windows(rows):
    # Read joint 131's actual scale track after retiming. Use two times
    # resting size as the switch point to ignore small rebound movements.
    # The end frame is exclusive. A single clip can inflate more than once.
    for bank, (_, data) in enumerate(lm(rows)):
        for slot, off in enumerate(clips(data, "<")):
            if not off:
                continue
            frames, _, tr = kin.local(data, off, "<")
            if (131, 2) not in tr:
                continue
            scale = tr[131, 2][:, :3]
            assert len(scale) == frames and np.isfinite(scale).all()
            hot = scale[:, 0] >= THRESHOLD
            assert np.array_equal(hot, scale[:, 1] >= THRESHOLD)
            assert np.array_equal(hot, scale[:, 2] >= THRESHOLD)
            jumps = np.flatnonzero(np.diff(np.r_[False, hot, False]))
            for start, end in jumps.reshape(-1, 2):
                yield (256 * bank + slot, int(start), int(end))


def module(raw, intervals):
    off, va, size = up("<3I", raw, 16)
    assert (off, va, size) == (256, 0, 0x184000)
    assert raw[160:192] == bytes.fromhex(sha(raw[off : off + size]))
    assert raw[off + SITE : off + SITE + 12] == rt.asm(
        SITE, "ldr r0,[r4,#0x110];bic r0,r0,#0x3c0;bic r0,r0,#0x26"
    )
    assert intervals == sorted(intervals) and len(intervals) == 18
    # R8's parts pass has validated the actor, quest and record.
    # The quest ID is still live in r0. On the other hunt, execute
    # the displaced load and return directly to the existing part logic.
    # Use the same active motion and float clock as the attack dispatcher.
    # All interval boundaries are nonnegative IEEE floats, so an unsigned
    # bit comparison also rejects negative clocks, infinities and NaNs.
    code = rt.asm(
        SELECT,
        f"""
        movw r1,#{CQ}
        cmp r0,r1
        ldr r0,[r4,#0x110]
        bne #{SITE + 4}
        bic r0,r0,#0x3c0
        bic r0,r0,#0x36
        ldr r1,[r5,#0x370]
        cmp r1,#0
        ble rest
        movw r1,#0x4b4
        ldrh r1,[r4,r1]
        ldr r2,[r4,#0x500]
        adr r3,windows
    next:
        ldr ip,[r3],#12
        cmp ip,r1
        bhi rest
        blo next
        ldr ip,[r3,#-8]
        cmp r2,ip
        blo rest
        ldr ip,[r3,#-4]
        cmp r2,ip
        bhs next
        orr r0,r0,#32
        b #{SITE + 12}
    rest:
        orr r0,r0,#16
        b #{SITE + 12}
    windows:
    """,
    )
    table = b"".join(pk("<Iff", *row) for row in intervals) + pk("<3I", 0x10000, 0, 0)
    payload = code + table
    assert SELECT + len(payload) <= 0x144800 and not any(
        raw[off + SELECT : off + SELECT + len(payload)]
    )
    out = bytearray(raw)
    out[off + SITE : off + SITE + 4] = rt.asm(SITE, f"b #{SELECT}")
    out[off + SELECT : off + SELECT + len(payload)] = payload
    out[160:192] = bytes.fromhex(sha(out[off : off + size]))
    return bytes(out)


def assemble():
    before, info = load14()
    intervals = list(windows(readarc(before[ACTOR])[1]))
    change = {rt.NS: module(before[rt.NS], intervals)}
    for path, parts in [
        (UPDATE, change),
        (FULL, before | change),
        (UNDO, {rt.NS: before[rt.NS]}),
    ]:
        writezip(path, parts)
        print(path.name, path.stat().st_size, sha(path.read_bytes()))
    code = change[rt.NS]
    info["files"][rt.NS].update(size=len(code), sha256=sha(code))
    info.update(
        revision=15,
        previous=BASE14,
        delta=sha(UPDATE.read_bytes()),
        sha256=sha(FULL.read_bytes()),
        rollback=sha(UNDO.read_bytes()),
        r15={
            "quest": CQ,
            "scale_joint": 131,
            "threshold": THRESHOLD,
            "red_intervals": intervals,
            "changed": [rt.NS],
        },
    )
    (R15 / "build.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    assemble()
