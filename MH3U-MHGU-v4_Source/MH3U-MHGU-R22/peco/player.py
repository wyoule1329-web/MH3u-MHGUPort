# Adapted from PreWater MH3U Gigginox v01 regear.py.
"""Convert MH3U player skin palettes to the GU player skeleton before exporting."""

from nxmodel import *
from struct import pack_into

CTC = 0x535D969F
XFS = 0x66C89ED2


def transforms(m):
    w = np.array(m["local"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    for i, z in enumerate(m["bone_list"]):
        if z["parent"] != 255:
            assert z["parent"] < i
            w[i] = w[z["parent"]] @ w[i]
    return w


def convert_player(raw, template):
    # Match player joints by their game IDs, never by their local mesh index.
    # MH3U pelvis 13 and GU root 0 coincide. GU anchors both thighs at 0.
    # The optional helmet ornament joints are rigid on GU.
    src = conv(raw, True)
    m = tm.parse(src)
    t = tm.parse(template)

    def name(i):
        return 0 if i == 13 else 4 if i >= 20 else i

    assert {q["index"] for q in m["bone_list"] if q["index"] >= 20} <= (
        {20, 21, 22, 23} if m["bones"] in (4, 5, 7) else set()
    )
    ids = [b["index"] for b in t["bone_list"] if b["index"] < 20]
    assert set(ids) == {name(q["index"]) for q in m["bone_list"]}
    before = transforms(m)
    after = transforms(t)
    lut = [ids.index(name(q["index"])) for q in m["bone_list"]]
    n = len(ids)
    ob = m["offsets"]["bones"]
    new = bytearray(src[:ob])
    remap = bytearray([255] * 256)
    src_ix = []
    ref_ix = []
    for j, r in enumerate(ids):
        remap[r] = j
        si = m["remap"][r] if m["remap"][r] != 255 else m["remap"][13]
        ti = t["remap"][r]
        assert si != 255 and np.allclose(before[si], after[ti], atol=0.001)
        src_ix.append(si)
        ref_ix.append(ti)
        s = t["bone_list"][ti]
        b = m["bone_list"][si]

        def at(i):
            if i == 255:
                return 255
            return ids.index(t["bone_list"][i]["index"])

        radius = max(
            m["bone_list"][j]["furthest"]
            for j in range(len(lut))
            if lut[j] == len(src_ix) - 1
        )
        new += pk(
            "<4B5f",
            r,
            at(s["parent"]),
            at(s["mirror"]),
            0,
            radius,
            s["pdist"],
            *s["pos"],
        )
    # Use the native local transforms. Keep MH3U inverse binds because these
    # matrices also carry the source vertex quantization and box origin.
    new += b"".join(pk("<16f", *t["local"][j]) for j in ref_ix)
    new += b"".join(pk("<16f", *m["invbind"][j]) for j in src_ix)
    new += remap
    for skin in m["skin_list"]:
        new += pk("<I24s", len(skin), bytes(lut[j] for j in skin))
    diff = len(new) - m["offsets"]["groups"]
    assert diff == 152 * (n - m["bones"])
    new += src[m["offsets"]["groups"] :]
    pack_into("<H", new, 6, n)
    for o in range(44, 64, 4):
        pack_into("<I", new, o, up("<I", src, o)[0] + diff)
    check = tm.parse(new)
    assert check["vb"] == m["vb"] and check["ib"] == m["ib"]
    assert np.allclose(transforms(check), after[ref_ix], atol=0.001)
    res = model.convert(bytes(new), edges=True, vcolour=True)
    assert tm.parse(res)["remap"] == bytes(remap)
    return res


def face_visible(d):
    # GU stores one pair of halfword masks per hairstyle. Preserve the
    # original hair coverage and restore visibility of the hunter's face.
    assert len(d) == 1097 and b"mDispFlag1" in d
    buf = bytearray(d)
    for i in range(32):
        j = len(buf) - 2 - 20 * (31 - i)
        assert up("<I", buf, j - 4)[0] == 1
        buf[j : j + 2] = b"\xff\xff"
    return bytes(buf)
