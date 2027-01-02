"""R14. Convert Cafe BC2 transparency and refit Crimson's throat skin."""

import json
from functools import lru_cache

import numpy as np
import revision13 as r13
from crimson import (
    ACTOR,
    ARMOR,
    GEAR,
    NX,
    OUT,
    T,
    arc,
    archive,
    gx,
    models,
    put,
    readarc,
    sha,
    tex,
    tm,
    w,
    writezip,
)

BASE13 = "31beea9ddc1151ec7bcf31c493e1166499862da05940df6b123def6bac52970a"
R14 = OUT / "Crimson-Qurupeco-R14"
UPDATE = R14 / "Qurupecos-Textures-R13-to-R14.zip"
FULL = R14 / "Both-Qurupecos-G1-R14-V3-patch.zip"
UNDO = R14 / "Restore-R13-Textures.zip"


def load13():
    with archive(r13.FULL, BASE13) as z:
        prev = {p: z.read(p) for p in z.namelist()}
    info = json.loads((r13.R13 / "build.json").read_text())
    assert info["sha256"] == BASE13 and info["revision"] == 13
    assert len(prev) == 85 and all(
        sha(v) == info["files"][k]["sha256"] for k, v in prev.items()
    )
    return prev, info


def sources():
    for ids, first, wp in [(models.MODELS, 92, models.WEAPONS), (ARMOR, 157, GEAR)]:
        for g in "mf":
            for j, dest in enumerate(ids):
                for part in models.PARTS:
                    yield (
                        NX + models.armor(g, dest, part),
                        models.raw(g, first + j, part),
                        f"{first + j:03}",
                    )
        for n, (*_, src, dest) in wp.items():
            yield (
                NX + models.weapon(n, dest),
                w.cafe(models.nxmodel.wp(n, src)),
                f"{src:03}",
            )


def alpha4(data):
    # These Wii U TEXs have explicit DXT3 alpha. The first eight bytes
    # in a block are 16 nibbles, low first. They are not BC3 endpoints.
    width, height, f = gx.info(data)
    assert f == 12 and width == height and width in (128, 1024)
    a = gx.linear(data)[:, :, :8]
    return (
        tex.from_blocks(
            np.stack((a & 15, a >> 4), axis=-1).reshape(-1, 4, 4, 1),
            height // 4,
            width // 4,
        )
        * 17
    )


def cutoff(rows):
    values = {
        w[7] >> 16 & 255
        for key, t, _ in rows
        if t == models.M
        for _, w, _, _ in models.mh3mats([r for r in rows if r[0] == key])
        if w[7] & 8
    }
    assert len(values) <= 1
    return next(iter(values), 0)


@lru_cache(None)
def palettes(cut):
    # Choose BC4 endpoint pairs from all 16 source levels. Avoid even
    # one alpha-test flip, including when a GPU rounds interpolants up.
    endpoints = np.indices((16, 16)).reshape(2, -1).T * 17
    a, b = endpoints.T
    pal = np.stack(
        [a, b]
        + [
            np.where(
                a > b,
                ((7 - i) * a + i * b) // 7,
                ((5 - i) * a + i * b) // 5 if i <= 4 else 255 * (i == 6),
            )
            for i in range(1, 7)
        ],
        axis=1,
    )
    v = np.arange(16) * 17
    cost = (pal[:, None, :] - v[None, :, None]) ** 2
    if cut:
        cost += 10**7 * ((pal[:, None, :] >= cut) != (v[None, :, None] >= cut))
        cost += 10000 * (pal[:, None, :] == cut - 1)
    return endpoints, cost.min(2), cost.argmin(2)


def explicit_blocks(values, cut):
    # Each block's histogram suffices to pick its least-squares palette.
    endpoints, err, sel = palettes(cut)
    v = values.reshape(-1, 16) // 17
    hist = np.zeros((len(v), 16), np.int32)
    np.add.at(hist, (np.arange(len(v))[:, None], v), 1)
    unique, idx = np.unique(hist, axis=0, return_inverse=True)
    best = (unique @ err.T).argmin(1)[idx.ravel()]
    index = sel[best[:, None], v].astype(np.uint64)
    return pack_alpha(endpoints[best], index)


def pack_alpha(endpoints, index):
    bits = (index << (np.arange(16, dtype=np.uint64) * 3)).sum(1, dtype=np.uint64)
    return np.column_stack(
        (endpoints, bits.astype("<u8").view("u1").reshape(-1, 8)[:, :6])
    ).astype("u1")


def tail_blocks(values, cut):
    if not cut:
        return tex.bc4_encode(values)
    # Intermediate mip levels are not quantized to the original 16 levels.
    v = values.reshape(-1, 16).astype(int)
    a, b = v.max(1), v.min(1)
    p = np.stack([a, b] + [((7 - i) * a + i * b) // 7 for i in range(1, 7)], axis=1)
    delta = abs(p[:, None, :] - v[:, :, None])
    delta += 1000 * ((p[:, None, :] >= cut) != (v[:, :, None] >= cut))
    ep = p[:, :2].copy()
    indices = delta.argmin(2)
    # A constrained choice at the alpha boundary can be almost a full
    # palette step away. Refit the endpoints on these mixed blocks only.
    for i in np.where(delta.min(2).max(1) > 18)[0]:
        offsets = np.arange(-24, 25, 3)
        hi, lo = np.meshgrid(
            (a[i] + offsets).clip(0, 255), (b[i] + offsets).clip(0, 255)
        )
        u, l = hi.ravel(), lo.ravel()
        pal = np.stack(
            [u, l] + [((7 - j) * u + j * l) // 7 for j in range(1, 7)], axis=1
        )
        d = abs(pal[:, None, :] - v[i, :, None])
        d += 1000 * ((pal[:, None, :] >= cut) != (v[i, :, None] >= cut))
        error = d.min(2)
        score = (error**2).sum(1) + 10000 * np.maximum(error.max(1) - 18, 0)
        score[u <= l] += 10**9
        best = score.argmin()
        ep[i] = pal[best, :2]
        indices[i] = d[best].argmin(1)
    return pack_alpha(ep, indices.astype(np.uint64))


def replace_channel(original, levels):
    # Reuse every original RGB block at every mip. BC3's first half and
    # BC4's entire block have the same representation for one channel.
    h = tex.parse(original)
    fmt = tex.FMT_GU[h["fmt"]]
    assert fmt in ("bc3", "bc4") and h["mips"] == len(levels)
    layout = tex.gu_layout(h["width"], h["height"], len(levels), fmt)
    dest = bytearray(original[: -len(h["data"])])
    for (x, y, bpp, bh, off, size), blocks in zip(layout, levels, strict=True):
        src = tex.deswizzle(h["data"][off : off + size], x, y, bpp, bh)
        src[:, :, :8] = blocks.reshape(y, x, 8)
        dest.extend(tex.swizzle(src, bpp, bh))
    assert len(dest) == len(original)
    return bytes(dest)


def convert(rows, indices, source, cut):
    chain = tex.mip_chain(alpha4(source), tex.parse(rows[indices[0]][2])["mips"])
    levels = [explicit_blocks(tex.to_blocks(chain[0]), cut)]
    levels.extend(tail_blocks(tex.to_blocks(layer)[..., 0], cut) for layer in chain[1:])
    for j in indices:
        k, t, b = rows[j]
        assert t == T
        rows[j] = (k, t, replace_channel(b, levels))


def equipment(blob, raw, num):
    rows = readarc(blob)[1]
    key, t, base = rows[0]
    assert t == T and key.endswith("_BM") and tex.parse(base)["width"] == 128
    idx = [0] + [j for j, (k, t, b) in enumerate(rows) if t == T and k == key + "+A"]
    origin = next(d for k, t, d in raw if t == T and k.endswith(num + "_BM"))
    convert(rows, idx, origin, cutoff(raw))
    return arc(rows)


# Fitted on 2,878 sampled poses plus near-contact frames of the five R9
# strips. Minimize tight dihedral bends with a penalty on displacement.
# Mirrored UV islands and duplicate seam vertices share a weight tuple.
# The 32 vertices joining the body, bind coordinates, UVs and sac tip stay put.
FITS = {
    (1, 71, 79, 107): ([35, 34, 43, 44], [0.46976, 0.35603, 0.16792, 0.00629]),
    (2, 112): ([34, 35, 43, 44], [0.69652, 0.1823, 0.11553, 0.00564]),
    (3, 108): ([34, 43, 35, 44], [0.46387, 0.32803, 0.174, 0.0341]),
    (4, 111): ([43, 34, 44, 35], [0.5196, 0.36247, 0.07414, 0.04379]),
    (5, 110): ([32, 34, 33, 43], [0.45974, 0.25785, 0.23462, 0.04779]),
    (6, 90): ([43, 34, 33, 44], [0.44072, 0.24217, 0.1921, 0.12501]),
    (7, 89): ([32, 18, 33, 44], [0.60312, 0.24203, 0.12934, 0.02551]),
    (8, 86): ([33, 44, 18, 43], [0.52109, 0.30395, 0.16174, 0.01322]),
    (9, 88): ([18, 32, 44, 33], [0.4185, 0.28438, 0.15143, 0.14569]),
    (14, 92): ([44, 33, 43, 18], [0.4478, 0.35662, 0.15098, 0.0446]),
    (15, 91): ([43, 44, 34, 33], [0.64385, 0.16228, 0.15654, 0.03734]),
    (16, 103): ([43, 34, 44, 35], [0.60455, 0.24353, 0.10226, 0.04966]),
    (17, 104): ([43, 34, 35, 44], [0.43227, 0.37698, 0.14445, 0.0463]),
    (18, 72, 78, 106): ([35, 43, 34, 44], [0.53457, 0.24755, 0.21129, 0.00659]),
    (19, 105): ([43, 34, 35, 44], [0.47616, 0.31807, 0.15404, 0.05173]),
    (21, 87): ([18, 44, 33, 32], [0.46765, 0.35853, 0.10836, 0.06546]),
    (22, 85): ([18, 44, 33, 32], [0.32868, 0.31143, 0.20993, 0.14996]),
    (23, 84): ([44, 33, 18, 32], [0.77843, 0.19904, 0.02253, 0.0]),
    (24, 93): ([44, 33, 18, 32], [0.80427, 0.18393, 0.01177, 4e-05]),
    (25, 99): ([44, 33, 18, 32], [0.77935, 0.16105, 0.05127, 0.00834]),
    (26, 100): ([44, 33, 43, 18], [0.42851, 0.38891, 0.14411, 0.03847]),
    (27, 101): ([43, 44, 34, 33], [0.5659, 0.17605, 0.15936, 0.09869]),
    (28, 102): ([43, 34, 44, 35], [0.63206, 0.18236, 0.1149, 0.07067]),
    (46, 83): ([44, 18, 33, 32], [0.79901, 0.13938, 0.05361, 0.008]),
    (65, 74): ([35, 36, 43, 34], [0.65981, 0.21702, 0.07114, 0.05204]),
    (67, 76): ([36, 35, 34, 43], [0.50497, 0.4597, 0.03516, 0.00016]),
}


def throat(blob):
    m = tm.parse(blob)
    result = bytearray(blob)
    for group in [4, 5]:
        (s,) = [s for s in m["mesh_list"] if s["group"] == group]
        assert s["stride"] == 28 and s["numVertices"] == 146 and s["weights"] == 4
        base = m["offsets"]["vb"] + s["streamOff"] + 28 * s["vertexStart"]
        for indices, (ids, weights) in FITS.items():
            assert abs(sum(weights) - 1) < 0.0001 and len(set(ids)) == 4
            for i in indices:
                p = base + 28 * i
                put("<h", result, p + 6, round(32767 * weights[0]))
                put("<4B", result, p + 16, *ids)
                put("<2e", result, p + 24, *weights[1:3])
    return bytes(result)


def crimson(blob):
    rows = readarc(blob)[1]
    source = w.cafe(w.em(51))
    assert source[0][0].endswith("em051_BM")
    # Base alpha controls feather edges. The normal texture's alpha
    # controls gloss, including the throat's reflection during calls.
    convert(rows, [0], source[0][2], 20)
    convert(rows, [2], source[1][2], 0)
    rows[4] = (*rows[4][:2], throat(rows[4][2]))
    return arc(rows)


def assemble():
    before, info = load13()
    update = {key: equipment(before[key], raw, num) for key, raw, num in sources()}
    assert len(update) == 54
    update[ACTOR] = crimson(before[ACTOR])
    update = {k: v for k, v in update.items() if before[k] != v}
    full = before | update
    for f, entries in (
        (UPDATE, update),
        (FULL, full),
        (UNDO, {k: before[k] for k in update}),
    ):
        writezip(f, entries)
        print(f.name, f.stat().st_size, sha(f.read_bytes()))
    for k, b in update.items():
        info["files"][k].update(sha256=sha(b), size=len(b))
    info.update(
        revision=14,
        previous=BASE13,
        delta=sha(UPDATE.read_bytes()),
        sha256=sha(FULL.read_bytes()),
        rollback=sha(UNDO.read_bytes()),
        r14={"throat_groups": [4, 5], "gear": 54, "changed": sorted(update)},
    )
    (R14 / "build.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    assemble()
