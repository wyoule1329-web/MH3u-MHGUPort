"""Read the compressed R2 release independently of conversion intermediates."""

import numpy as np
from scipy.signal import find_peaks
from scipy.spatial.transform import Rotation
from revision import *
import kinematics as kin
import motion, check, mrl


def motion_header(d, h):
    # Compare everything except relocated pointers and number of tracks.
    p, n, f, l = up("<4I", d, h)
    e = up("<I", d, h + 52)[0]
    ev = bytearray(d[e : e + 320])
    assert len(ev) == 320
    for j in range(4):
        assert up("<II", ev, 64 + 72 * j) == (1, e + 288 + 8 * j)
        put("<I", ev, 68 + 72 * j, 288 + 8 * j)
    world = []
    for a in range(p, p + 36 * n, 36):
        if d[a + 3] != 255:
            continue
        head, bd, raw = motion.rawtrack(d, a)
        head[12:16] = head[32:36] = bytes(4)
        world.append((head, bd, raw))
    return d[h + 8 : h + 52], ev, world


def verify():
    meta = json.loads((R2 / "build.json").read_text())
    prior, _ = load()
    with archive(PATCH, meta["sha256"]) as z, archive(DELTA, meta["delta"]) as delta:
        assert z.testzip() is None and delta.testzip() is None
        parts = {k: z.read(k) for k in z.namelist()}
        assert set(prior) == set(parts) == set(meta["files"])
        assert {k for k in parts if prior[k] != parts[k]} == {ACTOR}
        assert delta.namelist() == [ACTOR] and delta.read(ACTOR) == parts[ACTOR]
        assert all(sha(v) == meta["files"][k]["sha256"] for k, v in parts.items())
    old = readarc(prior[ACTOR])[1]
    rows = readarc(parts[ACTOR])[1]
    assert len(rows) == len(old) == 540
    assert [r[:2] for r in rows] == [r[:2] for r in old]
    assert {i for i, r in enumerate(rows) if r != old[i]} == {4, 6, 7, 8, 9, 527}
    print(
        "PASS 43 unchanged patch files and one updated actor. All 540 archive entries retained."
    )
    g0 = emc.parse(old[527][2])[1]
    g1 = emc.parse(rows[527][2])[1]
    assert g1[1][42] == g0[1][7] == bytes.fromhex("000706ff")
    assert g0[1][42] == bytes.fromhex("2e00000007462e020007472effff")
    g0[1][42] = g1[1][42]
    assert g0 == g1 and len(meta["decisions"]) == 102
    print(
        "PASS 102 weighted decisions unchanged. Script 42 now uses the existing attack in script 7."
    )
    assert check.verify(parts, meta["motion_slots"]) == meta["checks"]
    m = tm.parse(one(rows, M))
    lib = mrl.read(one(rows, L))
    lookup = {mat["name"]: mat for mat in lib["mats"]}

    def samplers(i):
        return {
            name: v
            for name, ty, v in lookup[mrl.name_hash(m["material_names"][i])]["params"]
            if ty == 3
        }

    assert samplers(0) == {"tAlbedoMap": samplers(1)["tAlbedoMap"]}
    for broken in (False, True):
        hidden = check.visible(rows, broken)
        bill = [
            s
            for s in m["mesh_list"]
            if s["group"] in (1, 2) and s["group"] not in hidden
        ]
        assert (
            len(bill) == 1
            and bill[0]["group"] == 1 + int(broken)
            and bill[0]["material"] == 0
        )
    assert sum(a != b for a, b in zip(old[4][2], rows[4][2], strict=True)) == 2
    print(
        "PASS both beak meshes use only the original color sampler. Two model bytes changed. UVs, textures, break states and vertex weights identical."
    )
    changes = set()
    count = total = loops = 0
    top_gap = 0.0
    positions = {}
    for bank, (_, d) in enumerate(lm(rows)):
        ref = lm(ku)[bank][1]
        previous = lm(old)[bank][1]
        for slot, (h, hg, h1) in enumerate(
            zip(clips(d, "<"), clips(ref, "<"), clips(previous, "<"), strict=True)
        ):
            assert bool(h) == bool(hg) == bool(h1)
            if not h:
                continue
            key = (bank, slot)
            assert (
                motion_header(d, h)
                == motion_header(ref, hg)
                == motion_header(previous, h1)
            ), key
            f, loop, tr = kin.local(d, h, "<")
            assert all(np.isfinite(x).all() for x in tr.values())
            mats = kin.fk(m, f, tr)
            assert np.isfinite(mats).all()
            count += 1
            total += f
            assert np.ptp(mats[:, :, :3, 3], axis=0).max() > 0.01, key
            if loop < f:
                loops += 1
                gap = np.linalg.norm(
                    mats[-1, :, :3, 3] - mats[loop, :, :3, 3], axis=-1
                ).max()
                top_gap = max(top_gap, gap)
                assert gap < 0.01, (key, gap)
            if f"{bank}/{slot}" in meta["retimed"]:
                changes.add(key)
                if bank == 2:
                    positions[slot] = mats[:, :, :3, 3]
            else:
                _, _, old_tracks = kin.local(previous, h1, "<")
                assert old_tracks.keys() == tr.keys() and all(
                    np.array_equal(v, old_tracks[k]) for k, v in tr.items()
                )
            if bank != 2:
                continue
            if slot in (2, 4, 5, 6, 7, 9, 12, 17, 18, 23, 24):
                foot = mats[:, [m["remap"][18], m["remap"][23]], 1, 3]
                assert foot.min() > -1.0, (key, foot.min())
            head = mats[:, m["remap"][3]]
            tip = head[:, 1, 3] + 155 * head[:, 1, 2]
            lows = find_peaks(-tip, prominence=70, distance=8)[0].tolist()
            if slot in (4, 5, 17, 18):
                expected = {
                    4: [17, 56, 80, 100, 122],
                    5: [32, 55, 73, 93],
                    17: [31, 77, 104, 129],
                    18: [6, 46, 83, 108],
                }[slot]
                assert lows[: len(expected)] == expected, (slot, lows)
                print("PASS peck sequence", slot, "at ticks", *expected)
            if slot in (9, 23, 24):
                jaw = Rotation.from_quat(tr[4, 0]).as_euler("xyz", degrees=True)[:, 0]
                assert jaw.argmax() == (45 if slot == 9 else 55) and jaw.max() > 39
                assert (65 if slot == 9 else 78) in lows
                print(
                    "PASS bite",
                    slot,
                    "peak jaw opening at tick",
                    jaw.argmax(),
                    "beak low at",
                    lows[0],
                )
            if slot == 12:
                v = mats[:, m["remap"][142], :3, 3] - mats[:, 0, :3, 3]
                yaw = np.rad2deg(np.unwrap(np.arctan2(v[:, 0], v[:, 2])))
                assert np.ptp(yaw) > 150 and abs(yaw[30] - yaw[0]) > 75
                print(
                    "PASS tail swing spans",
                    round(np.ptp(yaw)),
                    "degrees at joint 142. Tail deflection at tick 30 is",
                    round(abs(yaw[30] - yaw[0])),
                    "degrees.",
                )
    assert len(changes) == len(meta["retimed"]) == 49 and count == 120
    a = positions[23][:, m["remap"][3]]
    b = positions[24][:, m["remap"][3]]
    # The GU lead-ins really are asymmetric. Validate each against its own
    # native heading while fully weighted, then test the reflected contacts.
    for slot in (23, 24):
        ref = lm(ku)[2][1]
        n, _, native = kin.local(ref, clips(ref, "<")[slot], "<")
        v = positions[slot][:, m["remap"][2]] - positions[slot][:, m["remap"][0]]
        difference = np.arctan2(v[:, 0], v[:, 2]) - retime.heading(
            kin.skeleton(False), n, native
        )
        deviation = np.abs(np.rad2deg(difference[9:61])).max()
        print(
            f"Turning bite {slot} maximum wind-up heading error {deviation:.4f} degrees"
        )
        assert deviation < 0.25
    for tick in (68, 78):
        assert np.max(np.abs(a[tick] * [-1, 1, 1] - b[tick])) < 0.01
    print("PASS mirrored bite positions at ticks 68 and 78")
    for start, end in [(2, 6), (6, 7), (34, 35), (35, 36)]:
        gap = np.linalg.norm(positions[start][-1] - positions[end][0], axis=1).max()
        assert gap < 0.01
        print(
            f"PASS 2/{start} to 2/{end} maximum joint displacement at clip seam {gap:.5f}"
        )
    print(
        "PASS",
        count,
        "populated slots,",
        total,
        "sampled ticks,",
        loops,
        "loops, maximum loop displacement",
        round(top_gap, 6),
    )
    print(
        "PASS matching GU frame counts, loop points, event records and root travel. 49 retimed slots and 71 unchanged."
    )
    print(
        "Offline tests only. Hit registration, lighting and the live action dispatcher require a game test."
    )


if __name__ == "__main__":
    verify()
