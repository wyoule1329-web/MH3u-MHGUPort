"""Read back NX texture pointers, bind matrices, visual selection and every pose."""

from scan import *
import mrl, numpy as np, bird, xf, tempfile, models


def materials(rows):
    imgs = {k: tex.decode(b) for k, t, b in rows if t == T}
    libraries = {k: mrl.read(b) for k, t, b in rows if t == L}
    for key, t, b in rows:
        if t != M:
            continue
        if key.startswith("effect\\"):
            assert (key, t, b) in ku
            continue
        model = tm.parse(b)
        lib = libraries[key]
        assert lib["version"] == 34
        texs = lib["textures"]
        assert all(kind == T and name in imgs for kind, name in texs)
        mats = {q["name"]: q for q in lib["mats"]}
        textures = []
        for s in model["material_names"]:
            q = mats[mrl.name_hash(s)]
            samplers = {name: texs[i - 1][1] for name, k, i in q["params"] if k == 3}
            assert all(0 < i <= len(texs) for name, k, i in q["params"] if k == 3), (
                s,
                key,
                len(texs),
                [(a, i) for a, b, i in q["params"] if b == 3],
            )
            path = samplers["tAlbedoMap"]
            assert path.endswith("_BM") and ("_skin_" in s) == path.endswith(
                "_skin_BM"
            ), (s, path)
            cut = (q["words"][7] >> 8) & 255 if q["words"][7] & 0x1000000 else 0
            assert imgs[path][:, :, :3].any() and imgs[path][:, :, 3].max() >= cut
            textures.append((imgs[path], cut))
        yield key, model, textures


def prepare():
    # Read the supplied GU shader names instead of guessing texture indices.
    with tempfile.TemporaryDirectory() as d:
        f = P(d) / "AppShaderPackage.mfx"
        f.write_bytes(gu("system/app_shader/AppShaderPackage.mfx"))
        mrl.PKG[34] = (str(f), 16, 24)
        assert mrl.records(34)


def visible(rows, broken=False):
    groups = xf.parse(rows[5][2])["mPartsVisibleGroupList"]["mpArray"]
    state = {}
    for i in [0, 3, 4] if broken else [0, 1, 2]:
        entries = groups[i]["mPartsVisibleInfo"]["mpArray"]
        if isinstance(entries, dict):
            # R8 and later drive all three paired groups from part ranks.
            assert entries["パーツ番号"] == 5
            if broken:
                state.update({1: 0, 2: 1, 6: 0, 7: 1, 8: 0, 9: 1})
            entries = [entries]
        for part in entries:
            state[part["パーツ番号"]] = part["描画"]
    assert set(state) == set(range(13)) | {100}
    assert all(state[i] + state[j] == 1 for i, j in [(1, 2), (4, 5), (6, 7), (8, 9)])
    assert state[1] == state[6] == state[8] == int(not broken)
    return tuple(i for i in state if not state[i] or i == 100)


def verify(parts, report):
    from view import pose, geo

    prepare()
    total = mats = meshes = tri = 0
    for path, blob in parts.items():
        if not path.startswith(NX + "arc/"):
            continue
        rows = readarc(blob)[1]
        for key, m, imgs in materials(rows):
            total += 1
            mats += len(imgs)
            meshes += len(m["mesh_list"])
            shapes = geo(m, models.regear.transforms(m), imgs)
            assert shapes and all(np.isfinite(p).all() for p, im, c in shapes)
            assert len(shapes) == sum(
                s["drawMode"] == 0xEFFF for s in m["mesh_list"]
            ), key
            tri += sum(len(p) // 3 for p, im, c in shapes)
    rows = readarc(parts[NX + bird.BOSS])[1]
    assert total == 31 and len(report) == 120
    m = tm.parse(one(rows, M))
    assert m["bones"] == 45 and len(m["mesh_list"]) == 24
    collision(rows, m)
    gear_sources(parts)
    assert np.array_equal(tex.decode(rows[0][2]), tex.decode(gx.gu(pe[0][2])))
    for broken in (0, 1):
        visible(rows, broken)
    for bank, i, src, g, count in report:
        d = lm(rows)[bank][1]
        h = clips(d, "<")[i]
        before = lm(ku)[bank][1]
        old = clips(before, "<")[i]
        assert d[h + 8 : h + 16] == before[old + 8 : old + 16]
        off, n, frames = up("<3I", d, h)
        assert frames == g and n >= count + 1
        for a in range(off, off + 36 * n, 36):
            assert d[a + 3] == 255 or m["remap"][d[a + 3]] < 45
            size, p = up("<2I", d, a + 8)
            assert p + size <= len(d)
        for t in (0, 0.5, 1):
            assert np.isfinite(pose(m, d, h, "<", t)).all()
    print(
        "PASS",
        total,
        "models,",
        mats,
        "material bindings,",
        meshes,
        "mesh entries,",
        tri,
        "triangles across draw groups",
    )
    print(
        "PASS all 120 animation slots, start, midpoint and end, full albedo pixel match, intact/broken groups"
    )
    return dict(models=total, materials=mats, meshes=meshes, triangles=tri, poses=360)


def collision(rows, m):
    tune = rows[525][2]
    assert tune[140:220] == pe[8][2][208:288]
    d = rows[522][2]
    assert up("<I", d, 8)[0] == 25 and len(d) == 16 + 26 * 44
    for i in range(25):
        p = 16 + 44 * i
        a, b, shape, zone, part = up("<5H", d, p)
        assert (a, shape, zone) == tuple(up(">4H", pe[17][2], p)[j] for j in (0, 2, 3))
        assert (
            zone < 8
            and part < 8
            and m["remap"][a] < 45
            and (shape != 2 or m["remap"][b] < 45)
        )
    size = rows[521][2]
    hit = rows[520][2]
    assert up("<I", size, 8)[0] == 31
    end = 16 + 31 * 8
    for j in range(31):
        n, o = up("<II", size, 16 + j * 8)
        assert o == end and n <= 5
        end += 48 * n
        for p in range(o, end, 48):
            a, b, shape = up("<3H", size, p)
            assert a == 255 or m["remap"][a] < 45
            assert shape != 2 or m["remap"][b] < 45
            assert np.isfinite(up("<9f", size, p + 12)).all()
        if j in bird.SHAPES:
            c, src = up(">II", pe[16][2], 16 + 8 * bird.SHAPES[j])
            assert n == c - 1
            for k in range(n):
                radius, *v = up(">7f", pe[16][2], src + k * 40 + 12)
                assert up("<9f", size, o + k * 48 + 12) == (
                    radius,
                    *v[:3],
                    0,
                    *v[3:],
                    0,
                )
    assert end == len(size)
    assert hit != ku[520][2] and all(hit[p + 25] < 30 for p in range(16, len(hit), 32))
    print(
        "PASS 8 MH3U hitzones, 25 collision shapes, 5 converted attack groups and all GU hit references"
    )


def gear_sources(parts, armor=models.MODELS, first=92, weapons=models.WEAPONS):
    for g in "mf":
        for j, dst in enumerate(armor):
            for part in models.PARTS:
                raw = models.raw(g, first + j, part)
                rows = readarc(parts[NX + models.armor(g, dst, part)])[1]
                main = next(
                    b
                    for k, t, b in raw
                    if t == T and k.endswith(f"{part}{first + j:03}_BM")
                )
                assert np.array_equal(tex.decode(gx.gu(main)), tex.decode(one(rows, T)))
                lib = mrl.read(one(rows, L))
                for (name, b, albedo, env), q in zip(
                    models.mh3mats(raw), lib["mats"], strict=True
                ):
                    cut = bool(b[7] & 8)
                    assert bool(q["words"][7] & 0x1000000) == cut
                    if cut:
                        assert ((q["words"][7] >> 8) & 255) == (b[7] >> 16 & 255)
                    assert q["params"][13][2] == (0x8E54A573 if cut else 0x171DD572)
    for n, (_, _, _, caf, dst) in weapons.items():
        raw = w.cafe(models.nxmodel.wp(n, caf))
        rows = readarc(parts[NX + models.weapon(n, dst)])[1]
        main = next(b for k, t, b in raw if t == T and k.endswith(f"{caf:03}_BM"))
        assert np.array_equal(tex.decode(gx.gu(main)), tex.decode(one(rows, T)))
    print("PASS 27 full-resolution MH3U gear color maps and all armor cutout flags")
