"""Verify the released module's part visibility against the animated model."""

import json
import sys
from itertools import product
from pathlib import Path

import kinematics as kin
import numpy as np
import revision15 as r
import test_crimson
import test_r8 as harness
import test_r12
import test_r13
import verify_r3
from crimson import ACTOR, CID, CQ, Q, rt
from scan import archive, clips, lm, readarc, sha, tex, tm
from test_routes import RAM


def packages():
    before, _ = r.load14()
    meta = json.loads((r.R15 / "build.json").read_text())

    def get(path, key):
        with archive(path, meta[key]) as z:
            assert not z.testzip() and len(set(z.namelist())) == len(z.namelist())
            return {p: z.read(p) for p in z.namelist()}

    full = get(r.FULL, "sha256")
    update = get(r.UPDATE, "delta")
    undo = get(r.UNDO, "rollback")
    assert set(update) == set(undo) == {rt.NS}
    assert before | update == full and full | undo == before
    assert len(full) == 85 and all(
        meta["files"][k]["sha256"] == sha(d) for k, d in full.items()
    )
    a, b = before[rt.NS], full[rt.NS]
    assert len(a) == len(b)
    for j in np.flatnonzero(np.frombuffer(a, "u1") != np.frombuffer(b, "u1")):
        assert (
            160 <= j < 192
            or r.SITE <= j - 256 < r.SITE + 4
            or r.SELECT <= j - 256 < 0x144800
        )
    print(
        "PASS One-file update. All 84 other entries unchanged. Rollback exactly restores R14."
    )
    return full


def setup(ns, path):
    ar = harness.Arena(ns, harness.tests.load_main(path))
    ar.w(RAM + 0xA0E0, CQ)
    return ar


def parts(ar, slot, tick):
    ar.w(ar.q + 0x4B4, slot)
    ar.f(ar.q + 0x500, tick)
    return ar.shows(ar.q)


def visibility(ns, rows, path):
    ar = setup(ns, path)
    m = tm.parse(rows[4][2])
    assert m["remap"][131] == 44
    a, b = [verify_r3.vertices(m, j) for j in [4, 5]]
    assert np.array_equal(
        np.delete(a, np.s_[20:24], axis=1), np.delete(b, np.s_[20:24], axis=1)
    )
    u, v = [r0[:, 20:24].copy().view("<f2") for r0 in [a, b]]
    assert u[:, 0].max() < 0.2 <= v[:, 0].min() and np.allclose(u[:, 1], v[:, 1])
    img = tex.decode(rows[0][2])
    assert img[920:960, 315:365, 0].mean() > 2 * img[920:960, 315:365, 1].mean()
    print(
        "PASS Same R14 throat geometry. Group 4 samples the neutral island and group 5 samples the red MH3U island."
    )
    ar.w(ar.q + 0x110, 0x1C19)
    n = red = clips_tested = hot = 0
    for bank, (_, data) in enumerate(lm(rows)):
        for j, off in enumerate(clips(data, "<")):
            if not off:
                continue
            f, _, tr = kin.local(data, off, "<")
            matrices = kin.fk(m, f, tr)
            joint = matrices[:, 44, :3, :3]
            scale = np.linalg.norm(joint, axis=1).mean(1)
            slot = 256 * bank + j
            clips_tested += 1
            hot += int(any(scale >= 2))
            for tick, s in enumerate(scale):
                result = parts(ar, slot, tick)
                required = 0x20 if s >= 2 else 0x10
                assert result == (0x1C09 | 0x142 | required), (
                    slot,
                    tick,
                    s,
                    hex(result),
                )
                n += 1
                red += int(required == 0x20)
    assert n == 33273 and clips_tested == 223 and hot == 17
    print(
        f"PASS ARM part callback over {clips_tested} clips and {n:,} frames against joint transforms. Red on {red:,} frames across {hot} clips. Always exactly one sac visible."
    )
    for h, l, right in product(range(4), range(2), range(2)):
        for slot, rank in [(6, h), (1, l), (2, right)]:
            ar.w(ar.q + 0x303BC + 12 * slot, rank)
        expect = (4 if h == 3 else 2) | (128 if l else 64) | (512 if right else 256)
        for em in [8, CID]:
            ar.w(ar.q + 0xB5F0, em)
            for slot, tick, inflated in [
                (0x201, 3.99, False),
                (0x201, 4, True),
                (0x201, 360, True),
                (0x201, 360, True),
                (0x201, 419.8, True),
                (0x201, 420, False),
                (0x236, 240, True),
                (0x237, 0, True),
                (0x237, 210, False),
                (0x237, 250, True),
                (0x237, 260, False),
                (0x201, 240, True),
                (1, 0, False),
                (0x201, 150, True),
                (0x201, 451, False),
                (0x201, float("nan"), False),
                (0x201, -1, False),
                (0x201, float("inf"), False),
                (65535, 0, False),
            ]:
                ar.w(ar.q + 0x110, 0xFFFFFFFF)
                result = parts(ar, slot, tick)
                assert result == (
                    (0xFFFFFFFF & ~0x3F6) | expect | (0x20 if inflated else 0x10)
                )
    ar.w(ar.q + 0x30370, 0)
    assert parts(ar, 0x201, 240) & 0x30 == 0x10
    ar.w(ar.q + 0x30370, 2900)
    assert parts(ar, 0x201, 240) & 0x30 == 0x20
    assert parts(ar, 1, 0) & 0x30 == 0x10
    print(
        "PASS Call, display, second inflation, fractional and skipped ticks, interruptions, death, invalid clocks and every break combination for native and extended actor IDs."
    )
    for q, em in [(Q, 8), (11106, 8), (CQ, 37), (CQ, 1)]:
        ar.w(RAM + 0xA0E0, q)
        ar.w(ar.q + 0xB5F0, em)
        ar.w(ar.q + 0x110, 0x1C19)
        assert parts(ar, 0x201, 240) & 0x30 == 0x10
    print("PASS No red override on regular Qurupeco, Kut-Ku, Nargacuga or Rathian.")


if __name__ == "__main__":
    path = Path(sys.argv[1])
    full = packages()
    rows = readarc(full[ACTOR])[1]
    visibility(full[rt.NS], rows, path)
    test_r13.appearance(rows)
    test_crimson.combat(full, path, narga=True, sparks=True, dynamic_sac=True)
    test_r12.guest_test(full[rt.NS], path)
    test_crimson.integrity(full, narga=True)
