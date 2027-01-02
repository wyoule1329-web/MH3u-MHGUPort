"""Sandy Plains daytime scenery helpers. Source units are Wii U room indices."""

import itertools
import sys

import numpy as np
from models import crc, names
from scan import V3, L, M, T, gx, mod, pk, put, readarc, tex, tm, up, w

# isort: split
import mrl_anim
import sdl

# Reuse the original port's vertex encoder, envelope and strip builder.
sys.path.append(str(V3 / "tools/prewater_src/Sandy-Plains-v8/src"))
import tower

SDL = 0x4C0DB839
UV_CB = 0x6C801214
UV_VAR = 0x85008D01
HAZE_FIELDS = {"mHazeMapScale", "mHazeSpeed", "mHazeScale", "mHazeBias"}


def room(a):
    return f"arc/stage/m40d/a{a:02}.arc"


def source(a):
    return w.cafe(f"arc/stage/m02/m02a{a:02}.arc")


def find(rows, key, t):
    (i,) = [i for i, (n, q, b) in enumerate(rows) if q == t and n == key]
    return i


def get(rows, key, t):
    return rows[find(rows, key, t)][2]


def setdata(rows, key, t, b):
    rows[find(rows, key, t)] = (key, t, b)


def mainkey(a):
    return rf"stage\m05d\m05a{a:02}d\m05a{a:02}d"


def cafekey(a):
    return rf"stage\m02d\m02a{a:02}d\m02a{a:02}d"


def sdlkey(a, suffix):
    return rf"stage\m05d\m05a{a:02}d\sdl\m05a{a:02}d-{suffix}"


def cafe_sdl(b):
    assert b[:4] == b"\0LDS"
    (st,) = up(">I", b, 20)
    for i in range(up(">H", b, 6)[0]):
        typ, parent, k, _, time, pos = up(">6I", b, 24 + 24 * i)
        name = b[st + k :].split(b"\0")[0].decode("ascii", "replace")
        yield i, typ >> 24, parent, name, typ & 65535, time, pos


def heat(src, dst, a):
    data = next(b for k, t, b in src if t == SDL and k.endswith("-f"))
    nodes = list(cafe_sdl(data))
    ids = [i for i, _, _, n, *_ in nodes if n == "HazeFilter"]
    key = sdlkey(a, "f")
    sl = sdl.parse(get(dst, key, SDL))
    filters = [tr for _, n, _, tr in sdl.objects(sl) if n == "HazeFilter"]
    assert len(ids) == len(filters) == int(a in (6, 7, 8))
    if not ids:
        return {}
    props = {"Draw": 1, "Move": 1}
    for _, typ, p, n, num, _, off in nodes:
        if p == ids[0] and n in HAZE_FIELDS:
            assert num == 1 and typ in (7, 8)
            props[n] = up(">4f", data, off) if typ == 7 else up(">f", data, off)[0]
    assert set(props) == HAZE_FIELDS | {"Draw", "Move"}
    for name, v in props.items():
        tr = filters[0][name]
        sdl.set_values(sl, tr, [v] * len(tr["times"]))
    setdata(dst, key, SDL, sdl.build(sl))
    return props


def bindings(data, be=False):
    e = ">" if be else "<"
    count, nt, _, tp, mp = up(e + "5I", data, 8)
    assert mp == tp + 76 * nt
    for i in range(count):
        addr = mp + 60 * i
        x = up(e + "15I", data, addr)
        ti = up(e + "I", data, x[13] + (28 if be else 124))[0]
        if not 0 < ti <= nt:
            continue
        p = tp + 76 * (ti - 1) + 12
        path = data[p : p + 64].split(b"\0")[0].decode()
        yield i, addr, x, path, data[x[14] : x[14] + x[12]]


def cafe_materials(src, a):
    # The port flattened several small models into the room. The SP suffix
    # encodes the source ARC entry AND material, not a duplicate counter.
    for obj, (key, t, mesh) in enumerate(src):
        if t != M or not key.startswith("stage"):
            continue
        lib = get(src, key, L)
        ns = names(mesh)
        for _, _, x, path, anim in bindings(lib, True):
            if not anim:
                continue
            ids = [i for i, n in enumerate(ns) if crc(n) == x[1]]
            if not ids:
                continue
            (idx,) = ids
            n = ns[idx]
            if key != cafekey(a) and "suimen" not in key:
                n += f"_SP{obj:03}_{idx:03}"
            yield n, path, anim, x[3]


def keyframes(b):
    # Cafe 0x61 stores full UV keys. 0x41 stores four independent function
    # descriptors for U, V, U scale and V scale. A ramp can repeat several
    # times before the outer animation wraps. Only accept complete tile loops.
    count, off, period, flags, cbl, _, track, cb, cb2, kn, var = up(">11I", b)
    assert (count, off, flags, cbl, track, cb, cb2, var) == (
        1,
        8,
        0xC0004001,
        28,
        32,
        0x6C8010FF,
        0x6C8010FF,
        0x3FC00D01,
    )
    kind, n = kn >> 24, kn & 65535
    if kind == 0x61:
        assert len(b) == 44 + 24 * n
        keys = [up(">I5f", b, 44 + 24 * i) for i in range(n)]
        assert keys[0][0] == 0 and keys[-1][0] <= period
        if keys[-1][0] < period:
            keys.append((period, *keys[-1][1:]))
    elif kind == 0x41:
        assert len(b) == 364 and n == 4
        ramps = []
        for i in range(4):
            f, start, end = up(">Iff", b, 44 + 80 * i)
            mode, cycle = f >> 28, f & 0xFFFFFFF
            assert mode in (0, 1) and (mode or start == end)
            assert cycle and (not mode or period % cycle == 0)
            ramps.append((cycle, start, end))
        assert all(s == e == 1 for _, s, e in ramps[2:])
        # Extend ramp deltas across cycle boundaries for wrap-addressed UVs.
        keys = [
            (t, *(s + (e - s) * t / c for c, s, e in ramps), 0.0) for t in (0, period)
        ]
    else:
        raise ValueError(hex(kind))
    assert all(su == sv == 1 for _, u, v, su, sv, r in keys)
    assert all(
        abs(x - y - round(x - y)) < 1e-5 for x, y in zip(keys[0][1:], keys[-1][1:])
    )
    assert all(a[0] < z[0] for a, z in itertools.pairwise(keys))
    # tower.encode_mesh writes V'=1-V. Preserve the source direction.
    return [(t, u, -v, su, sv, -r) for t, u, v, su, sv, r in keys]


def block(keys):
    return mrl_anim.build(
        [
            {
                "name": 0xF05CF980,
                "flags": 7,
                "frames": keys[-1][0],
                "tracks": [{"kind": 22, "cb": UV_CB, "var": UV_VAR, "keys": keys}],
            }
        ]
    )


def animate(dst, a, materials):
    key = mainkey(a)
    orig = get(dst, key, L)
    lib = bytearray(orig)
    ns = tm.parse(get(dst, key, M))["material_names"]
    tracks = []
    for i, addr, x, path, old in bindings(orig):
        n = ns[i]
        assert x[1] == crc(n)
        if old or (n, path) not in materials:
            continue
        anim, _ = materials[n, path]
        # Leave fixed panoramas, the static herd cards and non-linear wind
        # curves alone. Their transforms are not simple independent UV loops.
        if any(token in path for token in ("kinkei2_BM", "-sora_BM", "-apu1_BM")):
            continue
        if anim[36] == 0x41 and any(anim[z] >> 4 > 1 for z in (44, 124, 204, 284)):
            continue
        assert x[2] == 800 and up("<I", lib, x[13] + 32)[0] == UV_CB
        ks = keyframes(anim)
        new = block(ks)
        lib += bytes(-len(lib) % 16)
        put("<I", lib, addr + 48, len(new))
        put("<I", lib, addr + 56, len(lib))
        lib += new
        tracks.append(
            {
                "name": n,
                "texture": path.split("\\")[-1],
                "period": ks[-1][0],
                "keys": len(ks),
                "index": i,
            }
        )
    assert tracks
    setdata(dst, key, L, bytes(lib))
    return tracks


def cafe_parts(data, wanted):
    """Decode a Cafe unrigged stage draw without interpreting any other format."""
    ns = names(data)
    nm = up(">H", data, 8)[0]
    ox, ov, oi = up(">III", data, 52)
    for i in range(nm):
        m = up(">HHIIIIIIIIBBHHHI", data, ox + 48 * i)
        n = ns[m[2] >> 8 & 4095]
        if n not in wanted:
            continue
        assert m[6] == 0x59DC400B and m[8] % 3 == 0
        v = np.frombuffer(data, "u1", 28 * m[1], ov + m[5] + 28 * m[4]).reshape(-1, 28)
        idx = np.frombuffer(data, ">u2", m[8], oi + 2 * m[7]).astype(int) - m[4]
        assert 0 <= idx.min() <= idx.max() < len(v)
        yield (
            n,
            v[:, :12].copy().view(">f4").astype(float),
            v[:, 12:15].view("i1").astype(float),
            v[:, 16:24].copy().view(">f4").astype(float),
            v[:, 24:].copy(),
            idx,
        )


def library(data, new, keep):
    """Bind the port's standard alpha material and preserve the old indices."""
    n, _nt, _, tp, mp = up("<5I", data, 8)
    assert len(data) == mp + 860 * n and tp == 28
    assert len({k for k, p, alpha in new}) == len(new)
    donor = next(
        x for i, addr, x, path, old in bindings(data) if x[3] == 0x23BAF188 and not old
    )
    assert donor[2] == 800
    paths = list(dict.fromkeys(p for k, p, alpha in new))
    tt = data[tp:mp] if keep else b""
    prev = len(tt) // 76
    for p in paths:
        assert len(p.encode()) < 64
        tt += pk("<3I64s", T, 0, 0, p.encode())
    count = len(new) + (n if keep else 0)
    offset = tp + len(tt) + 60 * count
    desc = bytearray()
    blocks = bytearray()
    if keep:
        for i, addr, x, path, old in bindings(data):
            assert not old and x[13] == mp + 60 * n + 800 * i
            desc += pk("<15I", *x[:13], offset + 800 * i, 0)
        blocks += data[mp + 60 * n :]
    for name, path, alpha in new:
        assert alpha
        x = list(donor)
        b = bytearray(data[x[13] : x[13] + 800])
        put("<I", b, 124, prev + 1 + paths.index(path))
        x[1] = crc(name)
        x[13] = offset + len(blocks)
        desc += pk("<15I", *x)
        blocks += b
    assert len(desc) == 60 * count
    return (
        data[:8]
        + pk("<2I", count, len(tt) // 76)
        + data[16:24]
        + pk("<I", tp + len(tt))
        + tt
        + desc
        + blocks
    )


def append_layers(base, layer):
    # Both use one stage group. Keep the entire original draw list, envelopes
    # and buffers as exact prefixes. Only new draws need index relocation.
    head = bytearray(base[:164])
    n, m, nv, ni = up("<HHII", base, 8)
    z, y, zv, zi = up("<HHII", layer, 8)
    names1, d1, v1, i1, end1 = up("<5I", base, 44)
    names2, d2, v2, i2, _end2 = up("<5I", layer, 44)
    assert names1 == names2 == 164 and v1 == d1 + 192 * n and v2 == d2 + 192 * z
    assert nv + zv < 65535 and len(base) == end1 + 4
    mat = base[names1:d1] + layer[names2:d2]
    desc = bytearray(base[d1 : d1 + 48 * n])
    for j in range(z):
        x = list(up("<HHIIIIIIIIBBHHHI", layer, d2 + 48 * j))
        x[2] += m << 12
        x[4] += nv
        x[7] += ni
        x[12] += n
        x[13] += nv
        x[14] += nv
        desc += pk("<HHIIIIIIIIBBHHHI", *x)
    env = base[d1 + 48 * n : v1] + layer[d2 + 48 * z : v2]
    vb = base[v1:i1] + layer[v2:i2]
    idx = np.frombuffer(layer, "<u2", zi, i2).copy()
    idx[idx != 65535] += nv
    ib = base[i1:end1] + idx.tobytes()
    d = 164 + len(mat)
    v = d + len(desc) + len(env)
    i = v + len(vb)
    put("<HH4I", head, 8, n + z, m + y, nv + zv, ni + zi, (ni + zi) // 4, len(vb))
    put("<4I", head, 48, d, v, i, i + len(ib))
    put("<I", head, 128, n + z)
    return bytes(head + mat + desc + env + vb + ib + base[end1:])


def mist(src, dst, a, materials):
    candidates = {
        n: (p, blend)
        for (n, p), (_, blend) in materials.items()
        if p.endswith(("kiri_GSM_HQ", "moya_GSM_HQ"))
    }
    if not candidates:
        return 0
    assert a in (0, 7, 8)
    key = mainkey(a)
    mesh = get(dst, key, M)
    draws = []
    for name, p, normal, uv, col, idx in cafe_parts(
        get(src, cafekey(a), M), candidates
    ):
        path, blend = candidates[name]
        assert blend in (0x23BAF097, 0xD3B1D09C)
        # Use the V3 far-distance remap, exposure and additive-card attenuation.
        r = np.linalg.norm(p, axis=1)
        if blend == 0xD3B1D09C:
            col[:, 3] //= 5
        rgb = col[:, :3].astype(float)
        near = (rgb - np.maximum(rgb - 65.0, 0.0) * 0.45) * [1.035, 1.01, 0.97]
        far = rgb - np.maximum(rgb - 51.0, 0.0) * 0.57
        f = np.clip((r - 8000.0) / 7500.0, 0.0, 1.0)[:, None]
        col[:, :3] = np.rint(near * (1 - f) + far * f).clip(0, 104)
        if r.max() < 16500 and (normal[:, 1].mean() > 86 or col[:, 3].min() < 200):
            p += normal * (1.55 / 127)
        mask = r > 11500
        p[mask] *= (
            (11500 + 5400 * (1 - np.exp(-(r[mask] - 11500) / 13750))) / r[mask]
        )[:, None]
        assert np.max(abs(p)) < 21300
        draws.append((False, name, path, True, p, normal, uv, col, idx))
    draws.sort(key=lambda m: -np.linalg.norm(m[4], axis=1).mean())
    layer, extra = tower.model(draws, mesh)
    assert {k for k, p, _ in extra} == set(candidates)
    setdata(dst, key, M, append_layers(mesh, layer))
    setdata(dst, key, L, library(get(dst, key, L), extra, True))
    for path in sorted({p for p, _ in candidates.values()}):
        b = get(src, path, T)
        assert gx.info(b)[2] == 3
        rgba = gx.linear(b, 4)
        assert np.all(rgba[:, :, :3] == 255) and rgba[:, :, 3].std() > 10
        dst.insert(find(dst, key, L), (path, T, tex.encode_gu(rgba, "bc3")))
    return len(draws)


def flight(src, dst):
    # A01 has a live, single-object scheduler for an unused sky helper.
    # Leave its native GUID, model reference and class in place.
    skey = sdlkey(1, "a00")
    sl = sdl.parse(get(dst, skey, SDL))
    ((i, _, cls, tr),) = sdl.objects(sl)
    (key,) = sdl.values(sl, tr["mpModel"])
    assert key.endswith("-sky00") and sl["frames"] == 1 and cls == 0x45A468EE
    src_key = cafekey(1) + "-a03"
    ctrl = next(b for k, t, b in src if t == SDL and k.endswith("m02a01d-a03"))
    _, typ, _, _, count, to, vo = next(r for r in cafe_sdl(ctrl) if r[3] == "mPos")
    assert typ == 7 and count == 3
    times = np.frombuffer(ctrl, ">u4", count, to) >> 8
    pos = (
        np.frombuffer(ctrl, ">f4", 4 * count, vo).reshape(count, 4)[:, :3].astype(float)
    )
    assert list(times) == [0, 5334, 12000]
    forward = pos[-1] - pos[0]
    forward[1] = 0
    forward /= np.linalg.norm(forward)
    right = np.array([-forward[2], 0, forward[0]])
    # The Cafe track spans nearly half a million units, while the V3 sky
    # ends at 21,300. Keep heading and the middle key's relative time, glide
    # through the open basin, then reset beyond the dome.
    sl["frames"] = 2400
    ticks = (times // 5).astype(int).tolist()
    points = [
        forward * d + right * r + [0, h, 0]
        for d, r, h in (
            (-34000, -3900, 5500),
            (-1900, -3300, 3650),
            (34000, -2500, 4650),
        )
    ]
    template = sdl.parse(get(readarc(mod(room(4)))[1], sdlkey(4, "a00"), SDL))
    _, _, kind, other = sdl.objects(template)[0]
    assert kind == cls
    for n in ("mPos", "mVFCullLevel", "Draw"):
        e = sdl.insert_track(sl, i, other[n])
        e["name_off"] = sdl.add_string(sl, n.encode() + b"\0")
        if n == "mPos":
            sdl.set_values(sl, e, points, [0x3000000 | t for t in ticks])
        if n == "Draw":
            sdl.set_values(sl, e, [0, 1, 0], [0, 10, 2380])
    setdata(dst, skey, SDL, sdl.build(sl))
    # The texture shares an atlas with opaque cliffs. Isolate its actual
    # 128x64 cell before mip generation to keep distant wing edges clean.
    atlas = get(src, cafekey(1) + "-t-kinuki02_BM", T)
    assert gx.info(atlas) == (256, 256, 12)
    pix = tex.decode(gx.gu(atlas))
    alpha = gx.linear(atlas)[:, :, :8]
    pix[:, :, 3] = (
        tex.from_blocks(
            np.stack((alpha & 15, alpha >> 4), -1).reshape(-1, 4, 4, 1), 64, 64
        )[:, :, 0]
        * 17
    )
    cell = pix[64:128, 128:256].copy()
    assert cell[:, :, 3].min() == 0 and cell[:, :, 3].max() == 255
    path = cafekey(1) + "-glide_BM"
    dst.insert(find(dst, key, L), (path, T, tex.encode_gu(cell, "bc3")))
    label = "XfBAW_0__m00_10"
    ((_, p, normals, uv, col, idx),) = cafe_parts(get(src, src_key, M), {label})
    assert len(p) == 31 and len(idx) == 126
    uv = (uv - [1.5, 0.5]) * [2, 4]
    assert uv.min() >= 0 and uv.max() <= 1
    # Keep both original folded wing meshes, orient the heads down-course,
    # and reduce their separation to put the pair in the same field of view.
    for subset, offset, span in [
        (slice(0, 15), (-510, 110, 480), 545),
        (slice(15, None), (620, -130, -670), 660),
    ]:
        pts = p[subset]
        pts -= pts.mean(0)
        axis = np.linalg.lstsq(np.c_[uv[subset], np.ones(len(pts))], pts, rcond=None)[
            0
        ][1]
        axis[1] = 0
        axis /= np.linalg.norm(axis)
        x = np.array([-axis[2], 0, axis[0]])
        r = np.outer(axis, forward) + np.outer(x, right) + np.diag([0, 1, 0])
        pts[:] = (
            pts @ r * (span / np.ptp(pts @ x))
            + right * offset[0]
            + [0, offset[1], 0]
            + forward * offset[2]
        )
        normals[subset] = normals[subset] @ r
    # Folded wings can be viewed from either side with GU backface culling.
    idx = np.r_[idx, idx.reshape(-1, 3)[:, ::-1].ravel()]
    mesh, mats = tower.model(
        [(False, label, path, True, p, normals, uv, col, idx)], get(dst, key, M)
    )
    setdata(dst, key, M, mesh)
    setdata(dst, key, L, library(get(dst, mainkey(1), L), mats, False))
    return {
        "birds": 2,
        "source": src_key,
        "model": key,
        "frames": sl["frames"],
        "position_keys": ticks,
    }


def ground_dust(src, dst):
    # The V3 additive fallback divided all alpha by five. This particular
    # texture already peaks at just 85/255, so use the source feathering.
    a = 6
    name, path, _, state = next(
        m for m in cafe_materials(src, a) if m[1].endswith("-zimenmoya_BM")
    )
    assert state == 0xD3B1D09C and tex.decode(get(dst, path, T))[:, :, 3].max() == 85
    ((_, pos, _, _, col, _),) = cafe_parts(get(src, cafekey(a), M), {name})
    k = mainkey(a)
    buf = bytearray(get(dst, k, M))
    g = tm.parse(bytes(buf))
    (mesh,) = [m for m in g["mesh_list"] if g["material_names"][m["material"]] == name]
    assert mesh["stride"] == 24 and len(pos) == mesh["numVertices"] == 301
    off = up("<I", buf, 52)[0] + mesh["streamOff"] + 24 * mesh["vertexStart"]
    verts = np.frombuffer(buf, "u1", 24 * len(pos), off).reshape(-1, 24)
    assert np.max(abs(verts[:, :12].copy().view("<f4") - pos)) < 1.56
    assert np.array_equal(verts[:, 23], col[:, 3] // 5)
    verts[:, 23] = col[:, 3]
    setdata(dst, k, M, bytes(buf))
