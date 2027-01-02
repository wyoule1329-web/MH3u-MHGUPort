"""Test both packed Qurupeco archives with and without the host ear controller."""

import json
import sys
from pathlib import Path

import check
import kinematics as kin
import numpy as np
import revision18 as r
import test_crimson as hunts
import test_r15 as sac
import verify_r3 as v
from crimson import rt
from ears_r18 import EarPose
from scan import clips, files, lm, readarc, sha, tm, up
from test_r3 import load_main
from test_r16 import unzip


def packages():
    before, _ = r.load17()
    info = json.loads((r.R18 / "build.json").read_text())
    full = unzip(r.FULL, info["sha256"])
    delta = unzip(r.UPDATE, info["delta"])
    undo = unzip(r.UNDO, info["rollback"])
    assert info["revision"] == 18 and info["previous"] == r.BASE17
    assert (
        set(delta)
        == set(undo)
        == set(r.ACTORS)
        == {k for k in full if before[k] != full[k]}
    )
    assert before | delta == full and full | undo == before
    assert len(full) == 97 and len(files | set(full)) == 5762
    assert set(info["files"]) == set(full)
    for k, b in full.items():
        record = info["files"][k]
        assert (
            len(b) == record["size"]
            and sha(b) == record["sha256"]
            and record["replace"] == (k in files)
        )
    assert up("<HB", full[r.r17.DATA], 109) == (135, 0)
    print(
        "PASS Complete patch, two-archive update and exact rollback. The other 95 files match R17, including fixed 135% regular size, both quests, maps, gear and module."
    )
    return before, full


def leaf_slots(m):
    used = set()
    for s in m["mesh_list"]:
        assert s["stride"] == 28
        start = s["streamOff"] + 28 * s["vertexStart"]
        vertices = np.frombuffer(m["vb"], "u1", 28 * s["numVertices"], start).reshape(
            -1, 28
        )
        used.update(vertices[:, 16:20].ravel().tolist())
    return set(range(m["bones"])) - used - {b["parent"] for b in m["bone_list"]}


def assert_relabel(pre, post):
    assert len(pre) == len(post)
    assert [(k, y) for k, y, _ in pre] == [(k, y) for k, y, _ in post]
    assert [j for j, (a, b) in enumerate(zip(pre, post, strict=True)) if a != b] == [
        4,
        6,
        7,
        8,
        9,
    ]
    old, new = [tm.parse(entries[4][2]) for entries in [pre, post]]
    assert old["bones"] == new["bones"] == 45
    off = old["offsets"]["bones"]
    permitted = {off + 24 * j for j in [33, 43, 40, 41]} | {
        off + 45 * 152 + j for j in [132, 133, 135, 136]
    }
    assert {
        i for i, (x, y) in enumerate(zip(pre[4][2], post[4][2], strict=True)) if x != y
    } == permitted
    for i, b in enumerate(new["bone_list"]):
        assert new["remap"][b["index"]] == i
    assert tuple(new["remap"][131:137]) == (44, 40, 41, 39, 33, 43)
    assert set(new["remap"][132:135]) <= leaf_slots(new)
    assert not set(old["remap"][132:134]) & leaf_slots(old)
    for g in (4, 5):
        vertices = v.vertices(old, g)
        assert all(np.isin(slot, vertices[:, 16:20]) for slot in [33, 43])
    assert old["vb"] == new["vb"] and old["ib"] == new["ib"]
    # Resolve each track back to its physical slot. Every descriptor, key,
    # event, loop and frame count must match the earlier release after that.
    count = ticks = 0
    for (_, a), (_, b) in zip(lm(pre), lm(post), strict=True):
        assert clips(a, "<") == clips(b, "<")
        restored = bytearray(b)
        for ptr in clips(a, "<"):
            if not ptr:
                continue
            offset, n, f = up("<3I", a, ptr)
            count += 1
            ticks += f
            changed = []
            for pos in range(offset + 3, offset + n * 36, 36):
                assert old["remap"][a[pos]] == new["remap"][b[pos]]
                if a[pos] != b[pos]:
                    changed.append((a[pos], a[pos - 2]))
                    restored[pos] = a[pos]
            assert sorted(changed) == [
                (j, k)
                for j in (132, 133, 135, 136)
                for k in ((0, 1, 2) if j < 134 else (0, 2))
            ]
        assert restored == a
    assert (count, ticks) == (223, 33273)
    print(
        f"PASS Eight model bytes and only track IDs changed. All {count} clips and {ticks:,} frames target their original physical joints. No host target influences any vertex or has children."
    )
    return old, new


def drive(model, f, tracks, edits):
    updated = tracks.copy()
    for i, q in edits.items():
        key = (model["bone_list"][i]["index"], 0)
        assert key in tracks
        updated[key] = np.broadcast_to(q, (f, 4)).copy()
    return kin.fk(model, f, updated)


def pose(rows, slot, tick, arm, timer):
    model = tm.parse(rows[4][2])
    data = lm(rows)[slot >> 8][1]
    _, _, tr = kin.local(data, clips(data, "<")[slot & 255], "<")
    edits = {} if timer is None else arm.apply(model, timer)
    return drive(model, 1, {k: x[[tick]] for k, x in tr.items()}, edits)[0]


def controller(arm, pre, post, old, new):
    # Exercise every integer value of the ear timer, including both endpoints.
    sample = np.tile([0.5, 0.5, 0.5, 0.5], (45, 1))
    for timer in range(61):
        source = arm.apply(old, timer, sample)
        target = arm.apply(new, timer, sample)
        assert tuple(source) == (33, 43, 39) and tuple(target) == (40, 41, 39)
        assert np.array_equal(list(source.values()), list(target.values()))
    print(
        "PASS MHGU 1.4 ear callback, 61 timer settings. Writes to IDs 132–134 land on three unused helpers. The throat and inflation controller are independent."
    )
    channels = set(range(45)) - set(r.INERT)
    cnt = 0
    for _, data in lm(post):
        for ptr in clips(data, "<"):
            if not ptr:
                continue
            f, _, tr = kin.local(data, ptr, "<")
            natural = kin.fk(new, f, tr)
            for timer in (0, 30, 60):
                host = drive(new, f, tr, arm.apply(new, timer))
                assert np.array_equal(
                    natural[:, sorted(channels)], host[:, sorted(channels)]
                )
                cnt += f
    assert cnt == 33273 * 3
    print(
        f"PASS Unchanged world transforms for all 42 protected joints across {cnt:,} frame and ear combinations."
    )
    for label, slot, tick in [
        ("grounded death", 0x311, -1),
        ("aerial death", 0x30C, -1),
        ("pitfall death", 0x314, -1),
        ("rest", 1, 0),
        ("head turn", 5, 52),
        ("inflation", 0x201, 240),
    ]:
        ref = pose(pre, slot, tick, arm, None)
        assert np.array_equal(ref, pose(post, slot, tick, arm, None))
        target = v.skin(old, ref[None], 4)
        assert np.array_equal(target, v.skin(old, ref[None], 5))
        offsets = []
        for model, rows in [(old, pre), (new, post)]:
            all_poses = np.array(
                [pose(rows, slot, tick, arm, timer) for timer in (0, 30, 60)]
            )
            points = v.skin(model, all_poses, 4)
            assert np.array_equal(points, v.skin(model, all_poses, 5))
            offsets.append(np.linalg.norm(points - target, axis=2).max())
        assert offsets[0] > 1 and offsets[1] < 1e-8, offsets
        print(
            f"PASS {label}, largest throat displacement caused by host rotations at timers 0/30/60, model units R17 {offsets[0]:.2f} → R18 {offsets[1]:.2f}."
        )


def verify(path):
    before, full = packages()
    arm = EarPose(load_main(path))
    check.prepare()
    for key in r.ACTORS:
        print(key)
        pre, post = [readarc(z[key])[1] for z in [before, full]]
        old, new = assert_relabel(pre, post)
        controller(arm, pre, post, old, new)
    hunts.routing(hunts.original(), full)
    hunts.combat(
        full, path, narga=True, sparks=True, dynamic_sac=True, regular_fit=True
    )
    hunts.integrity(full, narga=True)
    sac.visibility(full[rt.NS], readarc(full[r.r17.CRIMSON])[1], path)


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
