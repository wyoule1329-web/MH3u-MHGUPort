from base import *

TEXT = {
    "eng": (
        "A Voice in the Sand",
        "Caravan Lookout",
        "I heard a Rathian behind the ridge.\nThen the same bird did my voice!\nIt's in Area 6, clacking its wings.\nMind the sparks as you close in.",
        "Hunt a Qurupeco",
    ),
    "fre": (
        "Un cri dans le sable",
        "Guetteur",
        "Un Qurupeco imite une Rathian\ndans la zone 6. Attention aux\nétincelles de ses ailes !",
        "Chasser un Qurupeco",
    ),
    "ger": (
        "Ruf im Sand",
        "Karawanenwache",
        "Ein Qurupeco in Gebiet 6 ahmt\neine Rathian nach. Achte auf\ndie Funken seiner Flügel!",
        "Erjage einen Qurupeco",
    ),
    "ita": (
        "Una voce tra le dune",
        "Sentinella",
        "Un Qurupeco imita una Rathian\nnella zona 6. Attenzione alle\nscintille delle sue ali!",
        "Caccia un Qurupeco",
    ),
    "spa": (
        "Una voz en la arena",
        "Vigía",
        "Un Qurupeco imita a una Rathian\nen la zona 6. ¡Cuidado con las\nchispas de sus alas!",
        "Caza un Qurupeco",
    ),
    "chT": (
        "砂原的奇聲",
        "商隊守衛",
        "在區域６，有隻彩鳥模仿雌火龍的叫聲。\n小心牠翅膀擦出的火花！",
        "狩獵１頭彩鳥",
    ),
    "chS": (
        "砂原的奇声",
        "商队守卫",
        "在区域６，有只彩鸟模仿雌火龙的叫声。\n小心它翅膀擦出的火花！",
        "狩猎１头彩鸟",
    ),
}


def questfiles():
    # V3's existing G1 Sandy Plains spawn. Keep the tested floor point and small-monster set.
    src = 11288
    swaps = {str(src): str(Q), "b_m05em076_88": "b_m05em008_65"}
    pools = {
        "rem_sp11165a": [
            (SCALE, 2, 28),
            (FEATHER, 1, 23),
            (BEAK, 1, 10),
            (FLINT, 1, 14),
            (SAC, 1, 18),
            (FEATHER, 2, 7),
        ]
    }
    out = {}
    rows = []
    ref = gu(ext(11106))
    assert ref[18] == 11 and ref[100] == HOST
    for k, t, d in arcpack.read(mod(quest(src)))[1]:
        for a, b in swaps.items():
            k = k.replace(a, b)
            if "questLink" in k or "questData" in k:
                d = d.replace(a.encode(), b.encode())
        n = k.split("\\")[-1]
        suf = ""
        if n in pools:
            pool = pools[n]
            assert sum(i[2] for i in pool) == 100 and len(pool) == d[9]
            d = d[:24] + b"".join(P("<HBB", *i) for i in pool) + d[24 + 4 * len(pool) :]
        if n.startswith("b_m05"):
            assert read("<I", d, 12)[0] == 6
        if n.startswith("questLink_"):
            suf = ".qdl"
        elif n.startswith("questData_") and n.endswith(str(Q)):
            b = bytearray(d)
            assert b[18:21] == bytes([11, 5, 5]) and b[31] == 1
            put("<I", b, 12, Q)
            put("<HH", b, 32, HOST, 1)
            b[100:113] = ref[100:113]
            b[214] = ICON + 4
            for off, v in [(49, 650), (57, 6900), (65, 552), (77, 380)]:
                put("<I", b, off, v)
            d = bytes(b)
            suf = ".ext"
        elif n.startswith("questData_"):
            lang = n.split("_")[-1]
            title, client, bio, goal = TEXT[lang]
            fields = d[58:].decode().split(chr(0))
            assert len(fields) == 8
            fields[:3] = [title, client, bio.replace("\n", "\r\n")]
            fields[4] = goal
            fields[6] = ""
            body = chr(0).join(fields).encode()
            d = d[:32] + P("<I", len(body)) + d[36:58] + body
            suf = ".gmd"
        if suf:
            out[NX + k.replace(chr(92), "/") + suf] = d
        rows.append((k, t, d))
    assert len(out) == 9 and not set(out) & (files | stock)
    out[NX + quest(Q)] = arc(rows)
    assert b"11288" not in out[NX + ext(Q)]
    return out
