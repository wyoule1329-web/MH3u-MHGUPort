"""Verify the complete repair package, its R16 delta and the original rollback."""

import json
import sys
from pathlib import Path

import check
import numpy as np
import revision17 as r
import test_crimson as hunts
import test_r10 as routes
import test_r14 as skin
import test_r15 as sac
import test_r16 as stage
from crimson import rt
from revision10 import MAP
from scan import NX, files, readarc, sha, up


def packages():
    before, _ = r.load16()
    info = json.loads((r.R17 / "build.json").read_text())
    full = stage.unzip(r.FULL, info["sha256"])
    delta = stage.unzip(r.UPDATE, info["delta"])
    undo = stage.unzip(r.UNDO, info["rollback"])
    assert info["revision"] == 17 and set(delta) == set(undo) == {
        r.ACTOR,
        r.QUEST,
        r.DATA,
    }
    assert before | delta == full and full | undo == before
    assert len(full) == 97 and len(set(full) | files) == 5762
    assert {k for k in full if full[k] != before[k]} == set(delta)
    assert set(info["files"]) == set(full)
    for k, b in full.items():
        assert sha(b) == info["files"][k]["sha256"] and info["files"][k]["size"] == len(
            b
        )
        assert (k in files) == info["files"][k]["replace"]
    rooms = {NX + stage.sp.room(a) for a in range(12)}
    assert rooms == set(info["r16"]["changed"]) and all(
        full[k] == before[k] for k in rooms | {MAP, r.CRIMSON, rt.NS}
    )
    print(
        "PASS Full V3 patch, three-file update and byte-exact rollback. All 94 other R16 files match, including twelve rooms, shared map, module, gear and Crimson."
    )
    hdr = full[r.DATA]
    assert up("<HBB", hdr, 109) == (135, 0, 3)
    assert [
        i for i, (x, y) in enumerate(zip(before[r.DATA], hdr, strict=True)) if x != y
    ] == [109, 111]
    pre, post = [readarc(p[r.QUEST])[1] for p in (before, full)]
    assert len(pre) == len(post) == 19
    assert [i for i, row in enumerate(pre) if row != post[i]] == [18]
    assert post[18] == (*pre[18][:2], hdr) and up("<I", hdr, 12) == (11165,)
    assert up("<HBB", hdr, 122) == (100, 5, 3)
    assert post[10][2] == full[r.LINK] and hdr[214:219] == bytes([252, 0, 0, 0, 0])
    assert up("<HBB", full[NX + hunts.ext(11166)], 109) == (125, 5, 3)
    print(
        "PASS A Voice in the Sand, size 135% and variation table 0 in both headers. Rathian and Crimson retain their own size settings. Regular Qurupeco remains the only board icon."
    )
    return before, full


def actor(before, full):
    old, rows = [readarc(p[r.ACTOR])[1] for p in (before, full)]
    assert len(rows) == len(old) == 546
    assert [(k, t) for k, t, _ in rows] == [(k, t) for k, t, _ in old]
    assert [i for i in range(546) if old[i] != rows[i]] == [0, 2, 4]
    # Every R10 combat and motion record must also match the known working
    # regular quest from before the Crimson addition.
    original = hunts.original()
    old10 = readarc(original[r.ACTOR])[1]
    assert old10 == old
    assert before[r.QUEST] == original[r.QUEST] and before[r.DATA] == original[r.DATA]
    print(
        "PASS R10 through R16 had the same regular monster and quest. All 543 other actor resources still match R10, including every motion, attack, hitbox, area, break and loot record."
    )
    check.prepare()
    skin.neck(old, rows, regular=True)
    cut = skin.channel(r.pe[0][2]) >= 20
    atlas = skin.r.tex.decode(rows[0][2])[:, :, 3]
    assert np.array_equal(atlas >= 20, cut)
    lost = np.count_nonzero((skin.r.tex.decode(old[0][2])[:, :, 3] >= 20) != cut)
    assert lost == 3358
    print(
        f"PASS {lost:,} corrected edge pixels at the main texture level. Every tested mip matches the MH3U cutout threshold."
    )
    return original


def verify(path):
    before, full = packages()
    original = actor(before, full)
    hunts.routing(original, full)
    hunts.combat(
        full, path, narga=True, sparks=True, dynamic_sac=True, regular_fit=True
    )
    hunts.integrity(full, narga=True)
    sac.visibility(full[rt.NS], readarc(full[r.CRIMSON])[1], path)
    earlier, _ = routes.load9()
    rows = readarc(full[MAP])[1]
    print("Travel tests against the R9 baseline for the shared map")
    geo = routes.read_stage(readarc(earlier[MAP])[1], rows)
    engine = routes.Travel(full, routes.tests.load_main(path))
    engine.load_map(rows)
    ends = routes.approaches(engine, *geo)
    routes.cross_area4(engine, *geo[:3], ends)
    routes.deck_test(engine, *geo[:2])


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
