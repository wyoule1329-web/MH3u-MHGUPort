"""Deserted Island uses the native map 6 path, with no V3 stage redirect."""

from scan import *
import xf

AREAS = (2, 3, 5, 7, 8)
MASK = sum(1 << n for n in AREAS)
GUEST = r"quest\boss\setEmMain\b_m06em001_00"


def actors():
    def find(q, name):
        return next(rec for rec in readarc(gu(quest(q)))[1] if rec[0].endswith(name))

    # A stock GU land spawn and the regular Rathian's island nest.
    lead = find(11478, "b_m06em057_00")
    guest = find(11357, "b_m06em001_00")
    small = readarc(mod(quest(11294)))[1][2]
    assert small[0].endswith("z_m06d_11294")
    assert lead[2][12] == 5 and guest[2][12] == 8 and guest[0] == GUEST
    return {0: lead[2], 1: guest[2], 3: small[2]}


def travel(rows):
    # Kut-Ku has no map 6 entries. Its private Crimson archive shares the
    # island graph with a native flyer, including food and nest flags.
    src = readarc(mod("arc/enemy/em001_01.arc"))[1]
    for i in range(5):
        k, t, d = ku[530 + i]
        assert rows[536 + i][:2] == (k, t)
        if i < 4:
            key, ty, ref = src[21 + i]
            assert t == ty and key.split(chr(92))[1] == k.split(chr(92))[1]
            if i == 2:
                offset = 12 + 86 * 6
                assert up("<4H", ref, offset) == (MASK, 256, 256, 8)
                d = d[:offset] + ref[offset : offset + 86] + d[offset + 86 :]
            else:
                root = xf.parse(d)
                dest = root["RouteFindDataResource"]["mpArray"]
                assert not any(x["mMapNo"] == 6 for x in dest)
                extra = [
                    x
                    for x in xf.parse(ref)["RouteFindDataResource"]["mpArray"]
                    if x["mMapNo"] == 6
                ]
                assert extra
                dest.extend(extra)
                dest.sort(key=lambda x: x["mMapNo"])
                d = xf.build(d, root)
                assert xf.parse(d) == root
        rows[536 + i] = (k, t, d)
