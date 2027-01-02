"""Check the four published overlays, GU shader compatibility and shared routes."""

import json
import sys
from pathlib import Path

import check
import mrl
import numpy as np
import plains_r16 as sp
import revision16 as release
import test_r10 as travel
from plains_r16 import SDL, L, M, T, bindings, get, mainkey, mrl_anim, sdl, sdlkey
from scan import NX, archive, files, prior, readarc, sha, tex, tm, up


def unzip(path, digest):
    with archive(path, digest) as z:
        assert z.testzip() is None and len(set(z.namelist())) == len(z.namelist())
        return {k: z.read(k) for k in z.namelist()}


def packages():
    before, _ = release.load15()
    meta = json.loads((release.R16 / "build.json").read_text())
    patch = unzip(release.UPDATE, meta["delta"])
    full = unzip(release.FULL, meta["sha256"])
    undo = unzip(release.UNDO, meta["rollback"])
    mild = unzip(release.MILD, meta["r16"]["no_heat"])
    assert set(patch) == {NX + sp.room(a) for a in range(12)}
    assert set(mild) == {NX + sp.room(a) for a in (6, 7, 8)}
    assert not before.keys() & patch.keys()
    assert before | patch == full and len(full) == 97
    assert undo == {p: prior(p) for p in patch}
    assert set(meta["files"]) == set(full)
    assert set(full) & files == {k for k, f in meta["files"].items() if f["replace"]}
    assert len(set(full) | files) == 5762
    for k, v in full.items():
        assert sha(v) == meta["files"][k]["sha256"]
    print(
        "PASS four ZIPs, 12 map-only replacements, 85 unchanged R15 files, 97 cumulative files and exact V3 room rollback."
    )
    return full, patch, undo, mild, meta["r16"]["areas"]


def validate_draws(g, area=None):
    v = np.frombuffer(g["vb"], "u1").reshape(-1, 24)
    i = np.frombuffer(g["ib"], "<u2").reshape(-1, 4)
    assert (i[:, 3] == 65535).all()
    assert np.isfinite(v[:, :12].copy().view("<f4")).all()
    nv = ni = 0
    for j, m in enumerate(g["mesh_list"]):
        # R15 Area 4 has gaps in the draw list. Verify the ranges the
        # descriptors actually reference and retain that list verbatim.
        if area == 4:
            assert m["vertexStart"] >= nv and m["indexStart"] >= ni
            nv, ni = m["vertexStart"], m["indexStart"]
        assert m["stride"] == 24 and m["vertexStart"] == nv and m["indexStart"] == ni
        assert nv + m["numVertices"] <= len(v) and ni + m["numIndices"] < i.size
        assert m["meshIndex"] == j + 1 and m["material"] < len(g["material_names"])
        cnt = m["numIndices"] + 1
        local = i[ni // 4 : (ni + cnt) // 4, :3]
        assert (
            nv
            == m["minV"]
            <= local.min()
            <= local.max()
            <= m["maxV"]
            == nv + m["numVertices"] - 1
        )
        nv += m["numVertices"]
        ni += cnt
    assert nv == len(v) and ni == i.size


def check_mesh(a, old, new, src):
    k = mainkey(a)
    g0 = tm.parse(get(old, k, M))
    g = tm.parse(get(new, k, M))
    validate_draws(g, a)
    assert g["ib"].startswith(g0["ib"])
    assert g["mesh_list"][: len(g0["mesh_list"])] == g0["mesh_list"]
    assert g["material_names"][: len(g0["material_names"])] == g0["material_names"]
    if a == 6:
        v = np.frombuffer(g["vb"], "u1").reshape(-1, 24)
        ref = np.frombuffer(g0["vb"], "u1").reshape(-1, 24).copy()
        assert len(v) == len(ref)
        tag = "XfBAW_0__m00_19"
        (sel,) = [
            m for m in g["mesh_list"] if g["material_names"][m["material"]] == tag
        ]
        begin = sel["vertexStart"]
        (part,) = sp.cafe_parts(get(src, sp.cafekey(a), M), {tag})
        ref[begin : begin + 301, 23] = part[4][:, 3]
        assert np.array_equal(ref, v)
    else:
        assert g["vb"].startswith(g0["vb"])
    assert len(g["mesh_list"]) - len(g0["mesh_list"]) == {0: 3, 7: 9, 8: 1}.get(a, 0)
    return g


def check_tracks(a, old, new, g, src):
    k = mainkey(a)
    lookup = {(n, p): d for n, p, d, _ in sp.cafe_materials(src, a)}
    lib = get(new, k, L)
    prev = mrl.read(get(old, k, L))["mats"]
    materials = mrl.read(lib)["mats"]
    assert len(materials) == len(g["material_names"])
    count = old_count = falling = 0
    for i, addr, x, p, b in bindings(lib):
        n = g["material_names"][i]
        assert x[1] == sp.crc(n) and get(new, p, T)
        m = materials[i]
        if i < len(prev):
            assert (
                m["block"] == prev[i]["block"]
                and m["words"][:12] == prev[i]["words"][:12]
            )
            if prev[i]["anim"]:
                assert b == prev[i]["anim"]
                old_count += 1
                continue
        if not b:
            continue
        assert x[14] % 16 == 0 and x[14] + len(b) <= len(lib)
        params = {name: mrl.rec_name(34, v) for name, t, v in m["params"] if t == 0}
        assert (
            params["FUVAlbedoMap"] == "FUVPrimary"
            and params["FUVTransformPrimary"] == "FUVTransformOffset"
        )
        assert not (x[7] & 0x1000000 and x[7] & 0xFF00)
        (entry,) = mrl_anim.parse(b)
        (track,) = entry["tracks"]
        assert entry["flags"] == 0x40007 and entry["cbs"] == [sp.UV_CB]
        assert (track["kind"], track["cb"], track["var"]) == (22, sp.UV_CB, sp.UV_VAR)
        data = lookup[n, p]
        period = up(">I", data, 8)[0]
        keys = np.asarray(track["keys"])
        assert period == entry["frames"] == keys[-1, 0] and keys[0, 0] == 0
        assert np.isfinite(keys).all() and (np.diff(keys[:, 0]) > 0).all()
        assert (np.ptp(keys[:, 1:], axis=0) > 0).any()
        assert np.allclose(np.remainder(keys[-1, 1:] - keys[0, 1:], 1), 0)
        # Independently sample both formats, including cycle boundaries.
        t = np.linspace(0, period, 121)

        def sample(ks, j, t=t):
            return np.interp(t, ks[:, 0], ks[:, j])

        if data[36] == 0x61:
            cafe = np.asarray(
                [up(">I5f", data, 44 + j * 24) for j in range((len(data) - 44) // 24)]
            )
            for j, sign in enumerate((1, -1, 1, 1, -1), 1):
                assert np.allclose(sample(keys, j), sign * sample(cafe, j))
        else:
            assert data[36] == 0x41
            for j, sign in enumerate((1, -1), 1):
                word, lo, hi = up(">Iff", data, 44 + 80 * (j - 1))
                phase = np.remainder(t / (word & 0xFFFFFFF), 1.0)
                error = sample(keys, j) - sign * (lo + (hi - lo) * phase)
                assert np.max(abs(error - np.rint(error))) < 1e-5
        meshes = [d for d in g["mesh_list"] if d["material"] == i]
        assert meshes
        for mesh in meshes:
            arr = np.frombuffer(
                g["vb"], "u1", mesh["numVertices"] * 24, mesh["vertexStart"] * 24
            ).reshape(-1, 24)
            uv = arr[:, 16:20].copy().view("<f2").astype(float)
            assert np.isfinite(uv).all() and arr[:, 23].max() > 0
            if a == 10 and ("sunaoti" in p or "taki00" in p):
                y = arr[:, :12].copy().view("<f4")[:, 1]
                axis = int("sunaoti" in p)
                assert (
                    np.corrcoef(uv[:, axis], y)[0, 1]
                    * (keys[1, axis + 1] - keys[0, axis + 1])
                    > 0
                )
                falling += 1
        count += 1
    return count, old_count, falling


def check_filters(a, old, new, mild):
    key = sdlkey(a, "f")
    sl = sdl.parse(get(new, key, SDL))
    orig = sdl.parse(get(old, key, SDL))
    props = [tr for _, n, _, tr in sdl.objects(sl) if n == "HazeFilter"]
    if a not in (6, 7, 8):
        assert not props and sl == orig
        return
    assert sdl.build(sl) == get(new, key, SDL)
    (before,) = [tr for _, n, _, tr in sdl.objects(orig) if n == "HazeFilter"]
    for k, val in {
        "Draw": 1,
        "Move": 1,
        "mHazeSpeed": (0.01, 0.01, 0, 0),
        "mHazeScale": (0.002, 0.002, 0, 0),
        "mHazeBias": 0.02,
        "mHazeMapScale": (1, 1, 0, 0),
    }.items():
        e = props[0][k]
        assert np.allclose(sdl.values(sl, e), val)
        e["values"] = before[k]["values"]
    assert sl == orig
    assert [
        (k, t, get(old, k, t) if k == key and t == SDL else b) for k, t, b in new
    ] == mild


def birds(rows):
    sl = sdl.parse(get(rows, sdlkey(1, "a00"), SDL))
    ((_, _, _, tr),) = sdl.objects(sl)
    assert sdl.build(sl) == get(rows, sdlkey(1, "a00"), SDL)
    (k,) = sdl.values(sl, tr["mpModel"])
    g = tm.parse(get(rows, k, M))
    validate_draws(g)
    assert len(g["vb"]) == 31 * 24 and len(g["ib"]) == 84 * 8
    p = np.frombuffer(g["vb"], "u1").reshape(-1, 24)[:, :12].copy().view("<f4")
    v = np.array(sdl.values(sl, tr["mPos"]))[:, :3]
    times = np.asarray(tr["mPos"]["times"]) & 0xFFFFFF
    assert np.all(times == [0, 1066, 2400]) and sl["frames"] == 2400
    assert sdl.values(sl, tr["Draw"]) == [0, 1, 0]
    path = np.stack([np.interp(np.arange(2401), times, axis) for axis in v.T], axis=1)
    xyz = path[:, None, :] + p
    assert (
        xyz[:, :, 1].min() > 3000 and np.linalg.norm(xyz[[0, -1]], axis=2).min() > 32000
    )
    assert np.linalg.norm(xyz[1066], axis=1).max() < 7000
    ((_, _, x, texture, _),) = bindings(get(rows, k, L))
    assert x[1] == sp.crc(g["material_names"][0]) and x[3] == 0x23BAF188
    img = tex.decode(get(rows, texture, T))
    assert (
        img.shape == (64, 128, 4)
        and img[:, :, 3].min() == 0
        and img[:, :, 3].max() == 255
    )
    print(
        "PASS Area 1 bird pair, 31 original vertices, 42 double-sided triangles, isolated alpha cell and 2,401 flight samples."
    )


def verify(path):
    check.prepare()
    parts, patch, old, mild, records = packages()
    totals = np.zeros(3, int)
    textures = 0
    for a, r in enumerate(records):
        name = NX + sp.room(a)
        src = sp.source(a)
        _, prev = readarc(old[name])
        version, rows = readarc(patch[name])
        assert version == 17 and len({(k, t) for k, t, d in rows}) == len(rows)
        allowed = {(mainkey(a), L)}
        if a in (0, 6, 7, 8):
            allowed.add((mainkey(a), M))
        if a in (6, 7, 8):
            allowed.add((sdlkey(a, "f"), SDL))
        if a == 1:
            allowed |= {(r["flight"]["model"], t) for t in (L, M)} | {
                (sdlkey(1, "a00"), SDL)
            }
            birds(rows)
        changes = {(k, t) for k, t, v in prev if get(rows, k, t) != v}
        assert changes == allowed
        assert len(rows) == len(prev) + {0: 1, 1: 1, 7: 2, 8: 1}.get(a, 0)
        for k, t, v in rows:
            if t == T:
                textures += 1
                h = tex.parse(v)
                assert tex.decode(v).shape == (h["height"], h["width"], 4)
        g = check_mesh(a, prev, rows, src)
        stats = check_tracks(a, prev, rows, g, src)
        assert stats[0] == len(r["tracks"])
        totals += stats
        check_filters(a, prev, rows, readarc(mild[name])[1] if name in mild else None)
    assert tuple(totals[:2]) == (59, 7)
    print(
        f"PASS {textures} decoded room textures, 13 mist draws, unchanged terrain and source opacity on 301 Area 8 sand vertices."
    )
    print(
        f"PASS 59 looping material tracks sampled at 121 times each, 7 existing loops unchanged, {totals[2]} downward Area 11 sand draws."
    )
    print(
        "PASS source heat settings only in 8, 9 and 10. The optional overlay changes only those three filter schedules."
    )
    earlier, _ = travel.load9()
    rows = readarc(parts[travel.MAP])[1]
    stage = travel.read_stage(readarc(earlier[travel.MAP])[1], rows)
    engine = travel.Travel(parts, travel.tests.load_main(path))
    engine.load_map(rows)
    ends = travel.approaches(engine, *stage)
    travel.cross_area4(engine, *stage[:3], ends)
    travel.deck_test(engine, *stage[:2])


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
