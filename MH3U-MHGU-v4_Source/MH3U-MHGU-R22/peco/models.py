"""Build private armor and weapon archives. Material conversion adapted from PreWater gear/v07."""

from scan import *
from spec import WEAPONS, MODELS
import player as regear, nxmodel, numpy as np
from struct import pack, unpack_from as u


def armor(g, n, p):
    return f"arc/player/com/{g}/{n:03}/{p}.arc"


def template_rows(k):
    return readarc(mod(k))[1]


def raw(g, n, p):
    return w.cafe(nxmodel.armor(g, n, p))


def crc(k):
    return zlib.crc32(k.encode()) ^ 0xFFFFFFFF


def stem(g, n, p):
    return f"player\\mod\\{g}\\pl{n}\\{g}_{p}{n}"


def names(m):
    return [
        m[i : i + 128].split(b"\0")[0].decode()
        for i in range(
            u(">I", m, 48)[0], u(">I", m, 48)[0] + 128 * u(">H", m, 10)[0], 128
        )
    ]


def mh3mats(r):
    d = one(r, L)
    count, nt, _, tp, mp = u(">5I", d, 8)
    paths = [
        d[tp + 76 * i + 12 : tp + 76 * i + 76].split(b"\0")[0].decode()
        for i in range(nt)
    ]
    wmap = {w[1]: w for j in range(count) for w in [u(">15I", d, mp + 60 * j)]}
    for k in names(one(r, M)):
        w = wmap[zlib.crc32(k.encode()) ^ 0xFFFFFFFF]
        refs = {tag: v for _, v, tag in (u(">3I", d, w[13] + i * 12) for i in range(8))}
        yield (
            k,
            w,
            paths[refs[0xCD06F189] - 1],
            paths[refs[0xE88E618A] - 1] if refs.get(0xE88E618A) else None,
        )


def pmrl(r):
    d = one(r, L)
    for j in range(u("<I", d, 8)[0]):
        w = u("<15I", d, u("<I", d, 24)[0] + 60 * j)
        block = d[w[13] : w[13] + w[2]]
        params = [u("<3I", block, j * 12) for j in range(w[6] & 4095)]
        yield w, block, params


def nxtex(d, mips=True):
    w, h, f = gx.info(d)
    fmt = {11: "bc1", 12: "bc3"}[f]
    z = gx.gu(d, fmt)
    if not mips:
        return z
    n = max(w, h).bit_length()
    # Rebuild the mip tail in NX layout. Base blocks remain identical.
    img = tex.decode(z)
    chain = tex.mip_chain(img, 2)
    val = tex.encode_gu(chain[1], fmt, n - 1)
    lay = tex.gu_layout(w, h, n, fmt)
    assert len(z) - 24 == lay[0][-1] and len(val) - 20 - 4 * (n - 1) == sum(
        k[-1] for k in lay[1:]
    )
    size = sum(k[-1] for k in lay)
    return (
        tex.gu_header(w, h, n, tex.GU_FMT[fmt], [l[4] for l in lay], size)
        + z[24:]
        + val[20 + 4 * (n - 1) :]
    )


def material(name, source, env, main, sphere, spec):
    # Pick the GU effect program by function, then restore the per-surface
    # Cafe alpha-test and rasterization state. Never clip solid surfaces.
    cut = bool(source[7] & 8)
    # Cafe marks some Ivory and Qurupeco opaque surfaces with XfBA names.
    # The material state itself determines the alpha test.
    if "_skin_" in name:
        template = ("m", "body", 3)
    elif env:
        template = ("f", "body", 3) if cut else ("m", "arm", 1)
    elif "_sym" in name:
        template = ("m", "arm", 2) if cut else ("m", "body", 0)
    else:
        template = ("f", "helm", 1) if cut else ("m", "body", 1)
    g, p, i = template
    w, buf, z = list(pmrl(template_rows(armor(g, 342, p))))[i]
    w, buf = list(w), bytearray(buf)
    assert w[5] == 0x108CF1C2 and not w[12]
    assert w[7] >> 20 == (0x8D9 if cut else 0x8C8)
    w[1] = crc(name)
    w[7] = (w[7] & ~0xFF00) | (((source[7] >> 16) & 255) << 8 if cut else 0)
    if source[5] == 0x5342A0E0:
        w[5] = 0x5342A1CE
        w[7] |= 12 << 16
    else:
        assert source[5] in (0x108CF0D4, 0x09AAF0DC)
    for j, (a, b, c) in enumerate(z):
        if a & 15 == 3:
            val = {0x371DCDC3: main, 0x382DCDC3: sphere, 0x385DCDC3: spec}[a]
            assert val
        elif j == 8 and "_skin_" not in name:
            assert a == 0x57DDCDC0
            val = 0xA826A57E if cut else 0x9E8C857F
        elif j == 13:
            assert a == 0x572DCDC0
            val = 0x8E54A573 if cut else 0x171DD572
        else:
            continue
        put("<I", buf, j * 12 + 4, val)
    return w, bytes(buf)


def piece(g, srcid, dst, p, template_id=None):
    srcrows = raw(g, srcid, p)
    template = template_rows(armor(g, template_id or (342 + srcid - 92), p))
    converted = bytearray(regear.convert_player(one(srcrows, M), one(template, M)))
    m = tm.parse(converted)
    target = stem(g, dst, p)
    source = dict((k, d) for k, t, d in srcrows if t == T)
    bm = stem(g, f"{srcid:03}", p) + "_BM"
    assert gx.info(source[bm]) == (128, 128, 12)
    images = {target + "_BM": nxtex(source[bm])}

    def index(key):
        return list(images).index(key) + 1

    records = []
    for i, (old, w, a, e) in enumerate(mh3mats(srcrows)):
        assert old == m["material_names"][i]
        new = old.replace(str(srcid).zfill(3), str(dst)).replace(
            str(srcid) + "_", str(dst) + "_"
        )
        # Male Qurupeco Z vest retains earlier material labels in Cafe.
        if (g, srcid, p) == ("m", 158, "body"):
            new = new.replace("body93_", f"body{dst}_")
        if (g, srcid, p) == ("m", 158, "arm") and a.endswith("f_skin_BM"):
            a = a.replace("f_skin_BM", "m_skin_BM")
        assert len(new) < 128 and new != old
        put("<128s", converted, m["offsets"]["materials"] + i * 128, new.encode())
        sphere = 0
        if "_skin_" in old:
            assert not e and a.endswith(g + "_skin_BM")
            images[a] = next(
                d
                for k, t, d in template_rows(armor(g, 342, "body"))
                if t == T and k == a
            )
            main = spec = index(a)
        else:
            assert a == bm
            main = spec = 1
            if e:
                assert e in source and "\\env_" in e
                env = target + "_" + e.split(chr(92))[-1]
                assert len(env) < 64
                images[env] = nxtex(source[e])
                sphere = index(env)
                gloss = tex.decode(images[target + "_BM"]).copy()
                gloss[:, :, :3] = gloss[:, :, 3:4]
                gloss[:, :, 3] = 255
                images[target + "_BM+A"] = tex.encode_gu(gloss, "bc4")
                spec = index(target + "_BM+A")
        records.append(material(new, w, e, main, sphere, spec))
    mrl = library(m, images, records)
    result = [(k, T, d) for k, d in images.items()] + [
        (target, L, mrl),
        (target, M, bytes(converted)),
    ]
    if p == "helm":
        result.append(
            (target, regear.XFS, regear.face_visible(one(template, regear.XFS)))
        )
    data = build(result, 9)
    assert readarc(data) == (17, result)
    return data


def library(m, images, records):
    nm = len(records)
    assert nm == len(m["material_names"])
    mat = 28 + 76 * len(images)
    start = mat + 60 * nm
    for w, block in records:
        w[13] = start
        start += len(block)
    mrl = pack("<4s6I", b"MRL\0", 34, nm, len(images), 0xB2D34C60, 28, mat)
    mrl += b"".join(pack("<3I64s", T, 0, 0, k.encode()) for k in images)
    mrl += b"".join(pack("<15I", *w) for w, b in records) + b"".join(
        b for w, b in records
    )
    assert len(mrl) == start
    return mrl


PARTS = ("helm", "body", "arm", "wst", "leg")


def weapon(n, slot):
    return f"arc/weapon/w{n:02}/{slot:03}.arc"


def weapon_shader(name, src, env):
    # The w01 template has both cutout and environment programs in the
    # opposite order from the model's material names. Select by program.
    cut = bool(src[7] & 8)
    assert not (env and cut)
    no, i, idx = (
        (1, 4, 1)
        if env
        else (1, 4, 0)
        if cut
        else (9, 5, 0)
        if "_emi_" in name
        else (8, 3, 0)
    )
    w, block, params = list(pmrl(template_rows(weapon(no, i))))[idx]
    w = list(w)
    w[1] = crc(name)
    assert not w[12] and bool(w[7] & 0x1000000) == cut
    w[7] = (w[7] & ~0xFF00) | ((src[7] >> 16 & 255) << 8)
    assert [(a, i) for a, i, c in params if a & 15 == 3] == (
        [(0x371DCDC3, 1), (0x382DCDC3, 3), (0x385DCDC3, 2)]
        if env
        else [(0x371DCDC3, 1), (0x385DCDC3, 1)]
    )
    return w, block


def armament(n, model, slot):
    data = w.cafe(nxmodel.wp(n, model))
    old = f"{model:03}"
    new = f"{slot:03}"
    texkey, bm = next((k, d) for k, t, d in data if t == T and k.endswith(old + "_BM"))
    family = texkey.split(chr(92))[-1][:-3].replace(old, new)
    prefix = f"weapon\\w{n:02}\\{family}\\"
    dest = prefix + family
    base = nxtex(bm)
    mask = tex.decode(base).copy()
    mask[:, :, :3] = mask[:, :, 3:4]
    mask[:, :, 3] = 255
    images = {dest + "_BM": base, dest + "_BM+A": tex.encode_gu(mask, "bc4")}
    for k, t, d in data:
        if t == T and k.endswith(("env_w000_BM", "env_w019_BM")):
            images[dest + "_env_w000_BM"] = nxtex(d)
    result = [(k, T, d) for k, d in images.items()]
    for k, typ, d in data:
        if typ != M:
            continue
        key = prefix + k.split(chr(92))[-1].replace(old, new)
        converted = bytearray(nxmodel.port(d, True, True))
        m = tm.parse(converted)
        records = []
        for i, (name, b, albedo, env) in enumerate(
            mh3mats([r for r in data if r[0] == k])
        ):
            assert name == m["material_names"][i] and albedo == texkey
            assert not env or (
                env.endswith(("env_w000_BM", "env_w019_BM")) and len(images) == 3
            )
            label = name.replace(old, new)
            put("<128s", converted, m["offsets"]["materials"] + 128 * i, label.encode())
            records.append(weapon_shader(label, b, env))
        result.extend(
            [(key, L, library(m, images, records)), (key, M, bytes(converted))]
        )
    assert sum(t == M for k, t, d in result) == 1 + (n in (1, 9, 10))
    return arc(result)


def models():
    out = {}
    for g in "mf":
        for j, dst in enumerate(MODELS):
            for part in PARTS:
                out[NX + armor(g, dst, part)] = piece(g, 92 + j, dst, part)
    for n, (_, _, _, model, slot) in WEAPONS.items():
        assert table("loc/arc/resident.arc")[f"pl_w{n:02}"][12 + 16 * slot] == 0
        out[NX + weapon(n, slot)] = armament(n, model, slot)
    assert len(out) == 27 and not set(out) & (files | stock)
    return out


if __name__ == "__main__":
    writezip(ROOT / "work/peco/items.zip", models())
