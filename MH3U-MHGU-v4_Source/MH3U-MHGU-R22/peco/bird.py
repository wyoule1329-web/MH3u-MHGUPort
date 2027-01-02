"""Qurupeco visuals, states, collision and hagi records."""

from scan import *
import copy, xf, nxmodel, numpy as np, choices
from PIL import Image

BOSS = "arc/enemy/em008_12.arc"


def portraits(row=2, col=3, prefix="peco"):
    # Original MH3U icon sheet, regular Qurupeco is column 3 in row 2.
    src = tex.decode(
        gx.gu(
            next(
                d
                for k, t, d in w.cafe("arc/ID/ID_cock_eng.arc")
                if t == T and k.endswith("td_icon_m_ID_eng")
            )
        )
    )[112 * row : 112 * (row + 1), 112 * col : 112 * (col + 1)]
    assert src.shape == (112, 112, 4)
    out = {}
    for suffix, n in [("hd", 144), ("sd", 72)]:
        ix = ((np.arange(n) + 0.5) * 112 // n).astype(int)
        page = np.zeros((512 * n // 72, 512 * n // 72, 4), "u1")
        page[:n, :n] = src[ix[:, None], ix]
        raw = tex.encode_gu(page, "bc3", 1)
        assert raw[:24] == mod("mhgu_de/micon_" + suffix + ".tex")[:24]
        actual = tex.decode(raw)
        assert np.abs(actual[:n, :n].astype(float) - page[:n, :n]).mean() < 10
        assert not actual[n:, :, 3].any() and not actual[:, n:, 3].any()
        out[NX + "mhgu_de/" + prefix + "_" + suffix + ".tex"] = raw
    return out


def appearance(source=pe):
    raw = nxmodel.port(source[3][2], flip=True)
    m = tm.parse(raw)
    host = tm.parse(ku[4][2])
    z = bytearray(raw)
    # All six material slots sample the same Cafe albedo. Use the cutout
    # wing shader on the feather fringe only. Preserve the normal map.
    for j, idx in enumerate([0, 1, 1, 1, 0, 2]):
        p = m["offsets"]["materials"] + 128 * j
        z[p : p + 128] = pk("<128s", host["material_names"][idx].encode())
    pos = m["offsets"]["bones"] + 152 * m["bones"]
    for native, orig in [(80, 18), (81, 18), (90, 23), (91, 23)]:
        assert z[pos + native] == 255
        z[pos + native] = m["remap"][orig]
    return bytes(z)


def skins(source=pe):
    from models import nxtex

    # Preserve the Cafe colour blocks and their exact tail-fringe alpha.
    # GU has a separate specular sampler. The Cafe normal's alpha stores its intensity.
    base = nxtex(source[0][2])
    norm = tex.decode(gx.gu(source[1][2]))
    gloss = np.repeat(norm[:, :, 3:4], 4, axis=2)
    assert np.array_equal(tex.decode(base), tex.decode(gx.gu(source[0][2])))
    return [base, tex.encode_gu(norm, "bc5"), tex.encode_gu(gloss, "bc4")]


def states():
    d = ku[5][2]
    root = xf.parse(d)
    arr = root["mPartsVisibleGroupList"]["mpArray"]

    def state(pairs):
        g = copy.deepcopy(arr[0])
        entry = g["mPartsVisibleInfo"]["mpArray"][0]
        g["mPartsVisibleInfo"]["mpArray"] = [
            dict(entry, パーツ番号=p, 描画=v) for p, v in pairs
        ]
        return g

    # GU's first break toggles the beak, second toggles both flints.
    basic = [(v, 1) for v in (0, 3, 4, 10, 11, 12, 100)]

    def face(b):
        return [(1, 1 - b), (2, b), (5, 0)]

    def arms(b):
        return [(6, 1 - b), (7, b), (8, 1 - b), (9, b)]

    root["mPartsVisibleGroupList"]["mpArray"] = [
        state(basic + face(0) + arms(0)),
        state(face(0)),
        state(arms(0)),
        state(face(1)),
        state(arms(1)),
    ]
    result = xf.build(d, root)
    assert xf.parse(result) == root
    return result


def bdd(cam):
    src = pe[17 + cam][2]
    dest = ku[522 + cam][2]
    out = []
    use = [
        1,
        2,
        0,
        0,
        18,
        13,
        13,
        12,
        10,
        18,
        17,
        15,
        1,
        1,
        1,
        4,
        6,
        8,
        23,
        25,
        27,
        29,
        31,
        33,
        2,
    ]
    for i, k in enumerate(use):
        p = 16 + 44 * i
        q = 16 + 44 * (0 if cam else k)
        joint, end, shape = up(">3H", src, p)
        assert shape in (0, 1, 2)
        # Preserve the original damage row and use GU flinch dispatch separately.
        info = (
            dest[q + 6 : q + 16]
            if cam
            else pk("<H", up(">H", src, p + 6)[0]) + dest[q + 8 : q + 16]
        )
        if cam and i not in (0, 1, 2, 3, 4, 5, 12, 13, 14, 15, 16, 17, 18, 21, 24):
            continue
        out.append(
            pk("<3H", joint, end if shape == 2 else 65535, shape)
            + info
            + np.frombuffer(src, ">u4", 7, p + 16).astype("<u4").tobytes()
        )

    return dest[:8] + pk("<I", len(out)) + dest[12:16] + b"".join(out) + dest[-44:]


def tuning():
    src = pe[8][2]
    dst = bytearray(ku[525][2])
    assert all(src[p + 9] == 100 for p in range(208, 288, 10))
    assert dst[210:220] == bytes([100]) * 10
    dst[140:220] = src[208:288]
    return bytes(dst)


# Café HTD refers to an HTS group at +20. GU HDE stores that reference at +25.
# Convert matching beak, rush and tail volumes. Keep GU's contact window,
# reaction, projectile and mounting events, including the per-quest multipliers.
SHAPES = {0: 0, 4: 1, 5: 5, 14: 8, 16: 4}


def power():
    src = pe[15][2]
    d = bytearray(ku[520][2])
    assert up(">I", src, 8)[0] == 18 and up("<I", d, 8)[0] == 55
    for j in range(1, 54):
        p = 16 + 32 * j
        if d[p + 25] not in SHAPES or up("<H", d, p + 4)[0] < 20:
            continue
        group = SHAPES[d[p + 25]]
        k = next(x for x in range(1, 18) if up(">H", src, 16 + 32 * x + 20)[0] == group)
        value = up(">H", src, 16 + 32 * k + 4)[0]
        assert 20 <= value <= 40
        put("<H", d, p + 4, value)
    return bytes(d)


def contact():
    d = ku[521][2]
    z = bytearray(d)
    for i in range(up("<I", d, 8)[0]):
        n, p = up("<2I", d, 16 + i * 8)
        for a in range(p, p + n * 48, 48):
            for v in (a, a + 2):
                old = up("<H", z, v)[0]
                put(
                    "<H",
                    z,
                    v,
                    {80: 18, 81: 18, 90: 23, 91: 23, 21: 22, 22: 23}.get(old, old),
                )
    src = pe[16][2]
    h = up("<II", z, 16)
    # Cafe has a terminator per list and tightly packed XYZ vectors. GU
    # has an empty final group and 16-byte XYZ rows. Recompute every offset.
    out = bytearray(z[: h[1]])
    for i in range(up("<I", d, 8)[0]):
        count, start = up("<II", z, 16 + i * 8)
        if i not in SHAPES:
            payload = z[start : start + count * 48]
        else:
            n, p = up(">II", src, 16 + 8 * SHAPES[i])
            payload = bytearray()
            count = n - 1
            assert up(">H", src, p + 40 * count)[0] == 65535
            for j in range(count):
                joint, end, kind, _, _, _, radius, *v = up(">6H7f", src, p + j * 40)
                assert kind in (0, 1, 2) and 0 < radius < 180
                payload += pk(
                    "<6H9f", joint, end, kind, 0, 0, 0, radius, *v[:3], 0, *v[3:], 0
                )
        assert len(payload) == count * 48
        put("<2I", out, 16 + i * 8, count, len(out))
        out += payload
    return bytes(out)


def carve(d):
    z = bytearray(d)
    for p, ids in [(26, [FEATHER, SCALE, SAC, BEAK]), (46, [None, SCALE, FLINT])]:
        assert sum(z[p : p + 4 * len(ids) : 4]) == 100 and z[p + 4 * len(ids)] == 255
        for j, k in enumerate(ids):
            if k is not None:
                put("<H", z, p + 4 * j + 2, k)
    return bytes(z)


def enemy(banks):
    import plains

    ai, log = choices.combat()
    rep = dict(enumerate(skins()))
    rep.update(
        {
            4: appearance(),
            5: states(),
            520: power(),
            521: contact(),
            525: tuning(),
            522: bdd(0),
            523: bdd(1),
            527: ai,
            539: carve(ku[539][2]),
        }
    )
    for i in [530, 532, 533]:
        rep[i] = plains.travel(i)
    rows = [(k, t, rep.get(i, banks.get(k, d))) for i, (k, t, d) in enumerate(ku)]
    return arc(rows), log
