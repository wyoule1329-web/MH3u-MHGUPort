"""Use the MH3U map-2 habitat and the warp markers V3 actually installs on map 5."""

from scan import *
import copy, xf
from collections import deque


def habitat(i):
    b = pe[i][2]
    stage, n, o = up(">3I", b, 32)
    assert stage == 2
    return [up(">I", b, o + 16 * j)[0] for j in range(n - 1)]


zones = habitat(9)
assert zones == habitat(13) == [2, 3, 4, 6, 7, 8, 9]


def graph():
    rooms = {}
    for key, t, d in readarc(mod("loc/arc/stage/map_com/m40.arc"))[1]:
        if d[:3] != b"RPP":
            continue
        a = int(key[-2:])
        if a in zones:
            r = list(it("<3fIHHfhBBI", d[12:]))
            rooms[a] = [
                b
                for b in zones
                if a != b
                and {(f[3] & 3, f[5]) for f in r if f[8] == b and f[3] & 3}
                >= {(1, 0), (1, 2), (2, 0), (2, 2)}
            ]
    # Retain reciprocal ground and aerial markers. Never route to a missing transition.
    g = {a: [b for b in rooms[a] if a in rooms[b]] for a in zones}
    assert min(map(len, g.values())) >= 2
    return g


adj = graph()


def paths(a):
    q = deque([a])
    found = {a: [a]}
    while q:
        k = q.popleft()
        for b in adj[k]:
            if b not in found:
                found[b] = found[k] + [b]
                q.append(b)
    assert set(found) == set(zones)
    return found


def travel(i):
    d = ku[i][2]
    if i == 532:
        z = bytearray(d)
        start = 12 + 86 * 5
        z[start : start + 86] = bytes(86)
        put("<4H", z, start, sum(1 << a for a in zones), 1 << 3, 1 << 9, 0)
        opts = [
            d[o : o + 6]
            for o in (12 + 86 * 2 + 8 + j * 6 for j in range(1, 13))
            if all(up("<3H", d, o))
        ]
        for j, a in enumerate(zones):
            z[start + 8 + a * 6 : start + 14 + a * 6] = opts[j % len(opts)]
        return bytes(z)
    root = xf.parse(d)
    arr = root["RouteFindDataResource"]["mpArray"]
    sample = [a for a in arr if a["mMapNo"] == 2]
    assert sample and not any(a["mMapNo"] == 5 for a in arr)
    out = []
    if i == 530:
        for st in sample:
            x = copy.deepcopy(st)
            x["mMapNo"] = 5
            for a, row in enumerate(x["mAreaSelDataArray"]["mpArray"]):
                hops = {a: 0}
                if a in zones:
                    ps = paths(a)
                    hops = (
                        {k: j for j, k in enumerate(ps[9])}
                        if st["mKind"] == 4
                        else {k: len(v) - 1 for k, v in ps.items()}
                    )
                for k in range(1, 13):
                    row[f"A{k:02}"] = hops.get(k, 255)
            out.append(x)
    else:
        assert i == 533
        sample = sample[0]
        for a in zones:
            x = copy.deepcopy(sample)
            x.update(mMapNo=5, mAreaNo=a)
            sel = x["mAreaSelDataArray"]["mpArray"]
            ref = sel[0] if isinstance(sel, list) else sel
            choices = []
            for prev in adj[a] + [255]:
                r = ref.copy()
                r.update(
                    Status=2 if prev != 255 else 0, BackArea=prev, Param=0, RouteNo=0
                )
                dst = [b for b in adj[a] if b != prev]
                dst.sort(key=lambda b: (abs(b - a), b))
                dst = dst[:4]
                for j in range(4):
                    r[f"Next{j + 1}Area"] = dst[j] if j < len(dst) else 255
                    r[f"Next{j + 1}Rand"] = (
                        ((100 // len(dst)) + int(j < 100 % len(dst)))
                        if j < len(dst)
                        else 255
                    )
                choices.append(r)
            x["mAreaSelDataArray"]["mpArray"] = choices
            out.append(x)
    root["RouteFindDataResource"]["mpArray"] = sorted(
        arr + out, key=lambda a: a["mMapNo"]
    )
    b = xf.build(d, root)
    assert xf.parse(b) == root
    return b
