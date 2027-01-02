"""Read back R13 and verify effect lifetime, wing alignment and the combat dispatcher."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import numpy as np
import check, efxpreview, flint_r5, verify_r3
import test_crimson, test_r12
from revision13 import (
    R13,
    UPDATE,
    FULL,
    UNDO,
    ACTOR,
    SPARK,
    CRACKLE,
    OLD_FX,
    archive,
    load12,
    sha,
    json,
    rt,
    fx,
    readarc,
    records,
    name,
)


def packages():
    old, _ = load12()
    info = json.loads((R13 / "build.json").read_text())

    def load(path, digest):
        with archive(path, info[digest]) as z:
            assert not z.testzip() and len(z.namelist()) == len(set(z.namelist()))
            return {k: z.read(k) for k in z.namelist()}

    full = load(FULL, "sha256")
    update = load(UPDATE, "delta")
    back = load(UNDO, "rollback")
    assert update.keys() == back.keys() == {ACTOR, rt.NS}
    assert old | update == full and full | back == old
    assert all(sha(d) == info["files"][k]["sha256"] for k, d in full.items())
    before = readarc(old[ACTOR])[1]
    rows = readarc(full[ACTOR])[1]
    assert [i for i, (a, b) in enumerate(zip(before, rows, strict=True)) if a != b] == [
        365,
        392,
    ]
    assert rows[392][2] == before[392][2].replace(OLD_FX.encode(), SPARK.encode())
    print(
        "PASS R12 with both changes matches R13. Undo restores R12. All motion, attack and hit data match R12."
    )
    return full, rows


def appearance(rows):
    check.prepare()
    assert rows[365][0] == SPARK
    data = rows[365][2]
    info, bad = fx.check_efl(data)
    assert not bad and info["n"] == 2 and set(fx.efl_paths(data)) == {CRACKLE}
    refs = [
        (j, n)
        for j in range(3)
        for n, r in records(rows[392][2], j)
        if name(r) == SPARK
    ]
    assert refs == [(2, 880)]
    g = {(k, t): d for k, t, d in rows}
    rec = efxpreview.pel_record(g, rows[392][0] + ":2:880")
    effect = efxpreview.Effect(g, SPARK, rec)
    assert rec["efl"] == SPARK and rec["joint"] == 65535
    for j, times in enumerate([(1, 2, 3), (2, 1, 4)]):
        assert effect.kept(j)
        for stop in (30, 3600):
            assert [(t, life) for t, life, seed in effect.particles(j, stop)] == [
                (0, times)
            ]
    with TemporaryDirectory() as work:
        for age in [*range(8), 30, 120, 300, 3600]:
            items, missing = effect.items(age, 3600, work)
            assert not missing and not effect.notes
            assert len(items) == (2 if age < 6 else 1 if age == 6 else 0)
            for obj in items:
                points = np.asarray(obj["verts"])
                assert (
                    np.isfinite(points).all()
                    and np.abs(points).max() < 85
                    and obj["tris"]
                )
                assert (np.max(np.asarray(obj["cols"])[:, 3]) > 0) == (age > 0)
    print(
        "PASS event 880 alone uses the two arc meshes. All materials resolve, particles fade out by frame 7, no holds or repeats even without a stop."
    )
    model = verify_r3.tm.parse(rows[4][2])
    for tag, tick, point in [(224, 29, (0, 80, 230)), (227, 47, (25, 120, 175))]:
        pose = verify_r3.pose(rows, *divmod(flint_r5.bindings()[tag], 256))
        left, right = [verify_r3.skin(model, pose, g).mean(1) for g in (6, 8)]
        gap = np.linalg.norm(left - right, axis=1)
        assert np.flatnonzero(gap < 90)[0] == tick
        mid = (left[tick] + right[tick]) / 2
        assert np.linalg.norm(mid - point) < 22
        print(
            "PASS first close wing pose",
            tag,
            "at tick",
            tick,
            "with midpoint within 22 local units of effect center",
        )


if __name__ == "__main__":
    path = Path(sys.argv[1])
    parts, rows = packages()
    appearance(rows)
    test_crimson.combat(parts, path, narga=True, sparks=True)
    test_r12.guest_test(parts[rt.NS], path)
    test_crimson.integrity(parts, narga=True)
