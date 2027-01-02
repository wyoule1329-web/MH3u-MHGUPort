"""Read back R14, including all mip levels, both throat draws and every motion."""

from collections import Counter, defaultdict

import check
import kinematics as kin
import numpy as np
import revision14 as r
import verify_r3 as verify
import view
from scan import clips, lm


def channel(source):
    # Independent 64-bit DXT3 decoder for the supplied Cafe images.
    width, height, f = r.gx.info(source)
    assert f == 12
    rows = r.gx.linear(source)[..., :8].copy().view("<u8")
    nib = (rows >> (4 * np.arange(16, dtype="u8"))) & 15
    return (
        nib.reshape(height // 4, width // 4, 4, 4)
        .transpose(0, 2, 1, 3)
        .reshape(height, width)
        * 17
    ).astype("u1")


def chain(img, n):
    for _ in range(n):
        yield img
        h, w = img.shape
        if w > 1:
            img = np.rint(img.reshape(h // 2, 2, w // 2, 2).mean((1, 3))).astype("u1")


def read(path, sha):
    with r.archive(path, sha) as z:
        assert len(z.namelist()) == len(set(z.namelist())) and z.testzip() is None
        return {k: z.read(k) for k in z.namelist()}


def inspect_levels(rows, old, idx, src, cut, tally):
    data = rows[idx][2]
    h = r.tex.parse(data)
    assert h["mips"] == h["width"].bit_length() == h["height"].bit_length()
    assert data[: 20 + 4 * h["mips"]] == old[idx][2][: 20 + 4 * h["mips"]]
    for mip, want in enumerate(chain(channel(src), h["mips"])):
        actual = r.tex.decode(data, mip)
        before = r.tex.decode(old[idx][2], mip)
        assert actual.shape == before.shape
        if h["fmt"] == 23:
            assert np.array_equal(actual[:, :, :3], before[:, :, :3])
            c = 3
        else:
            assert h["fmt"] == 25
            c = 0
        a, b = actual[:, :, c], before[:, :, c]
        err = abs(a.astype(int) - want)
        assert err.max() <= 20 and (mip or err.mean() < 2), (
            rows[idx][0],
            mip,
            err.max(),
            err.mean(),
        )
        if mip == 0:
            assert err.mean() < abs(b.astype(int) - want).mean()
            tally["error"] += int(err.sum())
            tally["prior"] += int(abs(b.astype(int) - want).sum())
            tally["pixels"] += a.size
        if cut:
            assert np.array_equal(a >= cut, want >= cut), (rows[idx][0], mip)
            if mip == 0:
                tally["flipped"] += int(((b >= cut) != (want >= cut)).sum())
        tally["levels"] += 1


def gear(before, after):
    count = Counter()
    weapons = 0
    for key, raw, number in r.sources():
        old, rows = (r.readarc(k[key])[1] for k in (before, after))
        assert [(k, t) for k, t, _ in old] == [(k, t) for k, t, _ in rows]
        source = next(b for k, t, b in raw if t == r.T and k.endswith(number + "_BM"))
        cut = r.cutoff(raw)
        for i, (name, t, b) in enumerate(rows):
            if i == 0:
                inspect_levels(rows, old, i, source, cut, count)
            elif name == rows[0][0] + "+A":
                inspect_levels(rows, old, i, source, 0, count)
                for mip in range(8):
                    assert np.array_equal(
                        r.tex.decode(b, mip)[:, :, 0],
                        r.tex.decode(rows[0][2], mip)[:, :, 3],
                    )
                count["gloss"] += 1
            else:
                assert rows[i] == old[i]
                if t == r.T:
                    for mip in range(r.tex.parse(b)["mips"]):
                        assert r.tex.decode(b, mip)[:, :, :3].any()
                        count["levels"] += 1
        cuts = set()
        for filename, m, images in check.materials(rows):
            count["models"] += 1
            count["mats"] += len(images)
            cuts.update(n for _, n in images if n)
            shapes = view.geo(m, r.models.regear.transforms(m), images)
            assert len(shapes) == sum(s["drawMode"] == 0xEFFF for s in m["mesh_list"])
            for p, im, c in shapes:
                assert np.isfinite(p).all() and np.max(im[:, :, 3]) >= c
        assert cuts == ({cut} if cut else set())
        count["cut"] += int(bool(cut))
        weapons += int("/weapon/" in key)
    assert weapons == 14 and count["models"] == 60 and count["gloss"] == 50
    print(
        f"PASS 40 armor archives and 14 weapons, {count['models']} models including accessories, {count['mats']} material bindings, {count['levels']} mip levels. Original RGB colors preserved at every resolution."
    )
    print(
        f"PASS {count['cut']} cutout archives. {count['flipped']:,} base-level mask decisions corrected against the source. Zero threshold disagreements across all mip levels. All 50 gloss maps agree with their paired channels."
    )
    print(
        f"PASS Mean absolute gear channel error fell from {count['prior'] / count['pixels']:.2f} to {count['error'] / count['pixels']:.2f} on a 0–255 scale."
    )
    hammer = r.NX + r.models.weapon(2, 60)
    from preview import gearshape, shot

    raw = r.w.cafe(r.models.nxmodel.wp(2, 14))
    mask = channel(next(d for k, t, d in raw if t == r.T and k.endswith("014_BM")))
    for data in [before, after]:
        _, m, im = next(check.materials(r.readarc(data[hammer])[1]))

        def render(im, m=m):
            return np.array(shot(gearshape(m, im), 380, 315, (90, 34, 80)))[:, :, 3]

        # Compare to the source's intended cutouts, including the gaps
        # in the feather fringe and bindings.
        source = [(a.copy(), c) for a, c in im]
        for a, c in source:
            a[:, :, 3] = mask
        holes = int((render(source) != render(im)).sum())
        if data is before:
            holes_before = holes
    assert holes_before > 100 and holes < holes_before * 0.02, (holes_before, holes)
    print(
        "PASS Peco Igniter, Smithy angle. Silhouette mismatches against MH3U alpha fell from",
        holes_before,
        "to",
        holes,
        "in a 760 × 630 offline render.",
    )


def adjacency(m):
    s = verify.mesh(m, 4)
    idx = (
        np.array(
            list(
                view.nxmodel.model.strip_triangles(
                    m["ib"], s["indexStart"], s["numIndices"]
                )
            )
        )
        - s["vertexStart"]
    )
    v = verify.vertices(m, 4)
    _, points = np.unique(v[:, :6], axis=0, return_inverse=True)
    edges = defaultdict(list)
    for j, tri in enumerate(points.ravel()[idx]):
        for a, b in zip(tri, np.roll(tri, 1)):
            edges[tuple(sorted((a, b)))].append(j)
    pairs = np.array([p for p in edges.values() if len(p) == 2])
    assert len(pairs) == 310 and len(idx) == 216
    return idx, pairs


def folds(p, idx, pairs):
    a, b, c = p[:, idx].transpose(2, 0, 1, 3)
    n = np.cross(b - a, c - a)
    n /= np.linalg.norm(n, axis=2)[:, :, None]
    cos = (n[:, pairs[:, 0]] * n[:, pairs[:, 1]]).sum(2)
    assert np.isfinite(cos).all()
    # Count a fold when the two adjoining faces meet beyond 120 degrees.
    return int((cos < -0.5).sum())


def neck(old, rows, *, regular=False):
    assert len(old) == len(rows) and [i for i, b in enumerate(old) if b != rows[i]] == [
        0,
        2,
        4,
    ]
    _, _, im = next(check.materials(rows[:6]))
    assert {c for a, c in im} == {0, 20}
    cafe = r.w.cafe(r.w.em(3 if regular else 51))
    count = Counter()
    for i, j, c in [(0, 0, 20), (2, 1, 0)]:
        inspect_levels(rows, old, i, cafe[j][2], c, count)
    spec = channel(cafe[1][2])[820:, :410].astype(int)
    noise = [
        abs(r.tex.decode(data[2][2])[820:, :410, 0] - spec).mean()
        for data in [old, rows]
    ]
    assert noise[1] < noise[0] * 0.1
    print(
        f"PASS {'Regular' if regular else 'Crimson'}. Throat atlas gloss error {noise[0]:.2f} → {noise[1]:.2f}. Normal map, RGB colors, shaders, animation banks, wing effects and combat records unchanged."
    )
    models = [r.tm.parse(data[4][2]) for data in [old, rows]]
    m = models[1]
    fixed = {
        0,
        10,
        11,
        12,
        13,
        20,
        58,
        59,
        60,
        61,
        62,
        63,
        66,
        68,
        69,
        70,
        73,
        75,
        77,
        80,
        109,
        113,
        114,
        115,
        116,
        117,
        119,
        121,
        136,
        137,
        138,
        139,
    }
    allowed = np.zeros(len(old[4][2]), bool)
    for g in (4, 5):
        a, b = [verify.vertices(model, g) for model in models]
        changes = set(np.where((a != b).any(1))[0])
        assert len(changes) == 56 and not changes & fixed
        s = verify.mesh(m, g)
        for i in changes:
            p = m["offsets"]["vb"] + s["streamOff"] + 28 * (i + s["vertexStart"])
            allowed[p + 6 : p + 8] = allowed[p + 16 : p + 20] = allowed[
                p + 24 : p + 28
            ] = True
        for pos in set(map(bytes, b[:, :6])):
            group = b[[v.tobytes() == pos for v in b[:, :6]]]
            assert (
                len(np.unique(group[:, [6, 7, 16, 17, 18, 19, 24, 25, 26, 27]], axis=0))
                == 1
            )
    assert np.array_equal(
        *[np.frombuffer(x[4][2], "u1")[~allowed] for x in (old, rows)]
    )
    assert np.array_equal(
        *[np.delete(verify.vertices(m, g), np.s_[20:24], 1) for g in (4, 5)]
    )
    print(
        "PASS Same fit in both throat draws. Body seams, UVs, bind positions, skeleton and all other meshes unchanged."
    )
    idx, pairs = adjacency(m)
    chains = [
        [25, 26, 27, 28],
        [24, 14, 15, 16],
        [23, 8, 6, 4],
        [93, 92, 91, 103],
        [84, 86, 90, 111],
    ]
    nclips = frames = 0
    counts = np.zeros(2, int)
    gap = 1e9
    for _, d in lm(rows):
        for off in clips(d, "<"):
            if not off:
                continue
            f, _, tr = kin.local(d, off, "<")
            local = kin.fk(m, f, tr)
            frames += f
            nclips += 1
            for j, model in enumerate(models):
                p = verify.skin(model, local, 4)
                counts[j] += folds(p, idx, pairs)
            a, b, c, e = p[:, chains].transpose(2, 0, 1, 3)
            v = e - a
            delta = ((c - b) * v).sum(2) / np.linalg.norm(v, axis=2)
            assert np.isfinite(delta).all()
            gap = min(gap, delta.min())
    print(
        f"PASS {nclips} clips, {frames:,} animation frames. Minimum projected spacing across all five R9 throat strips {gap:.3f}. Severe adjacent face bends {counts[0]:,} → {counts[1]:,} ({1 - counts[1] / counts[0]:.1%} fewer)."
    )
    assert frames == 33273 and gap > 0 and counts[1] < 0.5 * counts[0]


def main():
    check.prepare()
    before, _ = r.load13()
    info = r.json.loads((r.R14 / "build.json").read_text())
    full, update, undo = [
        read(p, info[n])
        for p, n in [(r.FULL, "sha256"), (r.UPDATE, "delta"), (r.UNDO, "rollback")]
    ]
    assert before | update == full and full | undo == before
    assert set(update) == set(undo) == {r.ACTOR} | {k for k, _, _ in r.sources()}
    assert (
        len(update) == 55
        and len(full) == 85
        and set(before) == set(full) == set(info["files"])
    )
    assert all(
        r.sha(v) == info["files"][k]["sha256"] and len(v) == info["files"][k]["size"]
        for k, v in full.items()
    )
    print(
        "PASS R13 + 55 replacement archives = R14. Rollback restores all R13 entries byte for byte. Both quests, game module, tables, stages and regular Qurupeco unchanged."
    )
    gear(before, full)
    neck(r.readarc(before[r.ACTOR])[1], r.readarc(full[r.ACTOR])[1])


if __name__ == "__main__":
    main()
