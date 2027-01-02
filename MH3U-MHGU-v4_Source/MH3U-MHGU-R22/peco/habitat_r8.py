"""Translate the two em003 map 2 movement branches and its own patrol loops."""

import copy
import re
import xf
import numpy as np
from scan import pe, up, pk, w
from choices import source_scripts
from plains import zones, adj, paths


def branches():
    # Group 1 script 58, stage 2, 6f switch 8. Case zero and ELSE.
    b = (
        source_scripts(1)[58]
        .split(bytes.fromhex("2a0102"))[1]
        .split(bytes.fromhex("2a0103"))[0]
    )
    assert b.startswith(bytes.fromhex("6f00086f0100")) and b.endswith(b"\x6f\xff")
    modes = []
    for s in b[6:-2].split(b"\x6f\x02"):
        rooms, fallback = s.split(b"\x07\x02")
        assert rooms.startswith(b"\x07\0") and fallback == bytes.fromhex("03010407ff")
        routes = {}
        for segment in rooms.split(b"\x07\x01")[1:]:
            a, body = segment[0], segment[1:]
            cases = {}
            if body.startswith(b"\x22\0"):
                cond, body = body[:-2].split(b"\x22\x02")
                for arm in cond.split(b"\x22\x01")[1:]:
                    cases[arm[0]] = arm[1:]
            cases[255] = body
            routes[a] = {}
            for prev, code in cases.items():
                if code.startswith(b"\x03\x01") and len(code) == 3:
                    opts = [(100, code[2])]
                else:
                    assert re.fullmatch(
                        rb"\x4a\0(?:\x4a\x01.\x03\x01.)+\x4a\xff", code, re.S
                    )
                    opts = list(zip(code[4:-2:6], code[7:-2:6]))
                assert sum(n for n, d in opts) == 100 and all(
                    d != a and d in zones for n, d in opts
                )
                routes[a][prev] = opts
        modes.append(routes)
    assert list(map(sorted, modes)) == [[2, 3, 4, 6, 9], [6, 7, 8, 9]]
    return modes


def select(d):
    data = xf.parse(d)
    first, second = branches()
    log = {}
    for room in data["RouteFindDataResource"]["mpArray"]:
        if room["mMapNo"] != 5:
            continue
        a = room["mAreaNo"]
        arr = room["mAreaSelDataArray"]
        template = arr["mpArray"][0]
        out = []
        # Cafe 0x2336eb4 -> 0x23372bc tests the actor's route byte
        # for 2 or 3. Use GU's route number (record+1a6), with route 0
        # fallback, instead of blending two independent script branches.
        # Both EMC switches default to room 4. Avoid a self transfer if
        # a guest forces the eastern variant into 4.
        log[a] = {}
        for route in (0, 2, 3):
            branch = first if route == 0 else second
            cases = (
                branch.get(a, {255: [(100, 4)]}) if a != 4 or route == 0 else first[4]
            )
            for last, opts in cases.items():
                r = dict(
                    template,
                    RouteNo=route,
                    Param=0,
                    Status=0 if last == 255 else 2,
                    BackArea=last,
                )
                for j in range(4):
                    weight, dst = opts[j] if j < len(opts) else (255, 255)
                    r[f"Next{j + 1}Area"] = dst
                    r[f"Next{j + 1}Rand"] = weight
                out.append(r)
                for _, dest in opts:
                    walk = paths(a)[dest]
                    assert len(walk) > 1 and all(
                        y in adj[x] for x, y in zip(walk, walk[1:])
                    )
            log[a][route] = cases
        arr["mpArray"] = out
    assert sorted(log) == zones
    b = xf.build(d, data)
    assert xf.parse(b) == data
    return b, log


def positions():
    ground = w.cafe("arc/stage/m02/m02.arc")
    for i, area in enumerate(zones):
        b = pe[9][2]
        a, n, count, pt, info = up(">IHHII", b, up(">I", b, 40)[0] + 16 * i)
        assert a == area and n == count
        xyz = np.frombuffer(b, ">f", 4 * n, pt).reshape(n, 4)[:, :3].astype(float)
        # Match the source floor face before packing the GU world positions.
        mesh = next(d for k, t, d in ground if k.endswith(f"m02a{a:02}d-a-g00"))
        _, _, na, nb, nc = up(">HHIII", mesh, 16)
        o = 0xA4 + 28 * na + 176
        idx = np.frombuffer(mesh, ">u2", 16 * nb, o).reshape(-1, 16)[:, 6:9]
        v = (
            np.frombuffer(mesh, ">f", nc * 4, o + 32 * nb)
            .reshape(-1, 4)[:, :3]
            .astype(float)
        )
        A, B, C = v[idx].transpose(1, 0, 2)
        U, V = B - A, C - A
        det = U[:, 0] * V[:, 2] - U[:, 2] * V[:, 0]
        for p in xyz:
            x, y, z = (p - A).T
            with np.errstate(divide="ignore", invalid="ignore"):
                s = (x * V[:, 2] - z * V[:, 0]) / det
                t = (U[:, 0] * z - U[:, 2] * x) / det
                h = A[:, 1] + s * U[:, 1] + t * V[:, 1]
                p[1] = min(
                    h[
                        (s >= -1e-6)
                        & (t >= -1e-6)
                        & (s + t <= 1.000001)
                        & (abs(det) > 1e-6)
                    ],
                    key=lambda y: abs(y - p[1]),
                )
        ids = b[info : info + 8 * count : 8]
        b = pe[13][2]
        aa, num, loop, _ = up(">4I", b, up(">I", b, 40)[0] + 16 * i)
        assert a == aa and num == 2
        steps, offset = up(">II", b, loop)
        order = [ids[j] for j in b[offset : offset + 3 * steps : 3]]
        yield a, xyz, order


def patrol(d):
    obj = xf.parse(d)
    arr = obj["RouteFindDataResource"]["mpArray"]
    template = arr[0]
    log = {}
    assert not any(o["mMapNo"] == 5 for o in arr)
    for a, pts, order in positions():
        log[a] = dict(order=order, points=pts.tolist())
        # g0/1 issues patrol 96 00. GU looks for the private route
        # before the common map's (0x8ab70). Also cover offset 1.
        for idx in (0, 1):
            dest = copy.deepcopy(template)
            dest.update(mMapNo=5, mAreaNo=a, mIndex=idx)
            sub = dest["mAreaDataArray"]
            ref = sub["mpArray"][0]
            sub["mpArray"] = [
                dict(ref, mPointPos=int.from_bytes(pk("<3f", *pts[j]), "little"))
                for j in order
            ]
            arr.append(dest)
    arr.sort(key=lambda s: (s["mMapNo"], s["mAreaNo"], s["mIndex"]))
    raw = xf.build(d, obj)
    assert xf.parse(raw) == obj
    return raw, log
