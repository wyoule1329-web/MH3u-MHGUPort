"""Revision 2. Fit Cafe body tracks to GU contact cues and root trajectories.

Each segment is (source id, destination tick / source tick anchors). Overlaps
crossfade in local joint space. The two halves of the skid deliberately share
a pose. GU's root trajectory, events, flags and the clock of each slot stay put.
"""

import numpy as np
from scipy.spatial.transform import Rotation
from kinematics import local, skeleton, fk, motion
from scan import pe, ku, clips, lm, up, pk, lru_cache


@lru_cache(None)
def source(k):
    d = lm(pe)[k // 100][1]
    h = clips(d, ">")[k % 100]
    assert h
    n, l, tr = local(d, h, ">")
    tr = {key: x for key, x in tr.items() if key[0] != 255}
    if k == 41:
        # Only takeoff keys the fractured tip and jaw scale. Bake those
        # optional channels only in that segment, using bind values elsewhere.
        assert len(tr) == 56
    else:
        assert len(tr) == 54
        tr[137, 0] = np.tile([0.0, 0.0, 0.0, 1.0], (n, 1))
        tr[4, 2] = np.tile([1.0, 1.0, 1.0, 0.0], (n, 1))
    tr[0, 0] = np.tile([0.0, 0.0, 0.0, 1.0], (n, 1))
    return n, l, tr


def segment(src, *anchors):
    assert len(anchors) % 2 == 0 and len(anchors) >= 4
    xs = anchors[0::2]
    ys = anchors[1::2]
    assert np.all(np.diff(xs) > 0) and min(ys) >= 0 and max(ys) < source(src)[0], (
        src,
        anchors,
    )
    return src, list(zip(xs, ys))


def plan(key, n, loop):
    end = n - 1

    def exact(i):
        f, l, _ = source(i)
        if 0 < loop < end and 0 < l < f - 1:
            return [segment(i, 0, 0, loop, l, end, f - 1)]
        return [segment(i, 0, 0, end, f - 1)]

    # Takeoff, aerial glide and held aerial attacks use actual flying poses.
    direct = {
        (0, 3): 14,
        (0, 4): 5,
        (0, 6): 7,
        (0, 103): 221,
        (1, 1): 27,
        (1, 6): 31,
        (1, 7): 32,
        (1, 9): 31,
        (1, 10): 31,
        (1, 14): 42,
        (1, 15): 45,
        (1, 16): 46,
        (1, 26): 27,
        (1, 31): 216,
        (1, 97): 27,
        (1, 102): 27,
        (2, 3): 207,
        (2, 21): 223,
        (2, 37): 9,
        (2, 46): 214,
        (2, 49): 68,
    }
    if key in direct:
        return exact(direct[key])
    if key == (0, 21):
        return [
            segment(208, 0, 0, 65, 72),
            segment(64, 52, 0, 95, 55, 142, 111, 217, 177, end, 240),
        ]
    if key in [(0, 22), (0, 25)]:
        return [segment(42, 0, 37, end, 54)]
    if key in [(0, 24), (0, 27), (0, 30)]:
        return [segment(33, 0, 0, end, 40)]
    if key == (0, 28):
        return [segment(33, 0, 0, end, 25)]
    if key == (0, 102):
        return [segment(8, 0, 0, 60, 70), segment(8, 60, 12, 104, 70)]
    if key == (2, 2):
        # Start with the grounded push-off, then a complete cyclic charge.
        return [
            segment(8, 0, 0, 23, 37, 28, 44),
            segment(208, 16, 8, 28, 25, 73, 82),
            segment(208, 73, 0, 92, 25),
        ]
    if key == (2, 4):
        return [
            segment(222, 0, 10, 17, 31, 32, 42),
            segment(222, 22, 4, 35, 16, 56, 31, 80, 52, 100, 76, 122, 98, end, 116),
        ]
    if key == (2, 5):
        return [segment(222, 0, 0, 32, 31, 55, 52, 73, 76, 93, 98, end, 116)]
    if key == (2, 6):
        return [segment(208, 0, 25, 42, 65, 60, 82), segment(64, 45, 0, end, 63)]
    if key == (2, 7):
        return [segment(64, 0, 63, 36, 93, 112, 164, 172, 202, end, 240)]
    if key == (2, 9):
        return [segment(47, 0, 0, 45, 45, 60, 60, 64, 66, 70, 70, end, 180)]
    if key == (2, 12):
        return [segment(50, 0, 0, 14, 20, 30, 40, 60, 66, 91, 94, end, 120)]
    if key in [(2, 23), (2, 24)]:
        return [segment(47, 0, 0, 30, 34, 55, 45, 68, 60, 78, 67, 133, 137, end, 180)]
    if key in [(2, 17), (2, 18)]:
        # Four contacts, beak down, struggle, pull free and snap.
        if key == (2, 17):
            start = segment(222, 0, 0, 31, 31, 77, 52, 104, 76, 129, 98, 155, 116)
            hold, release, last = 166, 354, 420
        else:
            start = segment(222, 0, 23, 6, 31, 46, 52, 83, 76, 108, 98, 136, 116)
            hold, release, last = 147, 344, 413
        return [
            start,
            segment(209, hold - 24, 0, hold, 10, hold + 82, 51),
            segment(217, hold + 60, 16, release, 84, release + 44, 116),
            segment(
                47, release + 18, 0, last - 6, 45, last, 66, last + 15, 115, end, 180
            ),
        ]
    if key == (2, 20):
        return [segment(33, 0, 0, 44, 40), segment(42, 33, 27, end, 54)]
    if key == (2, 34):
        return [segment(223, 0, 0, 64, 41, end, 61)]
    if key == (2, 35):
        return [segment(223, 0, 61, 40, 78, 80, 94)]
    if key == (2, 36):
        return [segment(223, 0, 78, 63, 125, 109, 154, end, 190)]
    if key == (2, 22):
        return [
            segment(8, 0, 33, 26, 69),
            segment(208, 11, 12, 77, 82),
            segment(208, 77, 0, end, 70),
        ]
    if key == (2, 40):
        return [
            segment(225, 0, 35, 25, 69, 56, 113, 86, 150),
            segment(9, 65, 0, 98, 44, 114, 58, end, 84),
        ]
    if key == (2, 42):
        return [segment(227, 0, 0, 85, 91), segment(41, 64, 0, 113, 64, end, 114)]
    if key == (2, 48):
        return [segment(66, 0, 0, 46, 42), segment(221, 34, 0, 90, 84, end, 120)]
    if key == (3, 23):
        return [
            segment(54, 0, 0, 178, 146),
            segment(27, 160, 36, 182, 54),
            segment(27, 182, 0, end, 54),
        ]
    return None


def mix(x, y, w, rot):
    if rot:
        y = np.where((x * y).sum(1, keepdims=True) < 0, -y, y)
    z = x + (y - x) * w[:, None]
    if rot:
        z /= np.linalg.norm(z, axis=1, keepdims=True)
    return z


def smooth(x):
    w = x.clip(0, 1)
    return w * w * (3 - 2 * w)


def layer(schedule, n):
    data = {}
    stop = -1
    for idx, anchors in schedule:
        f, _, tr = source(idx)
        a, b = np.array(anchors).T
        start, last = a[0], a[-1]
        assert start <= stop + 1 and last > stop and last < n
        times = np.interp(np.arange(start, last + 1), a, b)
        lower = np.floor(times).astype(int)
        upper = np.minimum(lower + 1, f - 1)
        overlap = stop - start + 1
        for key, values in tr.items():
            if key not in data:
                assert start == 0
                data[key] = np.empty((n, 4))
            x = data[key]
            y = mix(values[lower], values[upper], times - lower, key[1] == 0)
            if overlap > 0:
                w = smooth(np.linspace(0, 1, overlap))
                y[:overlap] = mix(x[start : stop + 1], y[:overlap], w, key[1] == 0)
            x[start : last + 1] = y
        stop = last
    assert stop == n - 1
    return data


def reflect(tr):
    pairs = [(5 + i, 9 + i) for i in range(4)] + [(14 + i, 19 + i) for i in range(5)]
    pairs += [(60, 70), (61, 71), (135, 136), (143, 144)]
    swap = dict(pairs + [(b, a) for a, b in pairs])
    sign = np.array([[1, -1, -1, 1], [-1, 1, 1, 1], [1, 1, 1, 1]])
    return {(swap.get(j, j), kind): x * sign[kind] for (j, kind), x in tr.items()}


def heading(m, n, tr):
    t = fk(m, n, tr)
    v = t[:, m["remap"][2], :3, 3] - t[:, m["remap"][0], :3, 3]
    return np.unwrap(np.arctan2(v[:, 0], v[:, 2]))


def animate(key, n, loop, schedule):
    tr = layer(schedule, n)
    ticks = np.arange(n)
    if key in [(2, 4), (2, 17)]:
        # The upper body performs the pecks while legs continue the run
        # during forward travel. The two chains meet at the hip.
        stop = 75 if key == (2, 4) else 100
        leg = layer([segment(208, 0, 0, stop - 1, 82)], stop)
        w = smooth(ticks[:stop] / 8) * smooth((stop - 1 - ticks[:stop]) / 25)
        for bone in range(13, 24):
            x = tr[bone, 0]
            x[:stop] = mix(x[:stop], leg[bone, 0], w, True)
    if key == (2, 24):
        tr = reflect(tr)
    if key in [(2, 23), (2, 24)]:
        d = lm(ku)[2][1]
        _, _, host = local(d, clips(d, "<")[key[1]], "<")
        correction = heading(skeleton(False), n, host) - heading(skeleton(True), n, tr)
        # Aim the wind-up; let the original jaw, neck and recovery lead the snap.
        correction *= smooth(ticks / 9) * smooth((85 - ticks) / 25)
        tr[0, 0] = Rotation.from_euler("y", correction[:, None]).as_quat()
    for (j, ty), v in tr.items():
        if loop < n - 1:
            span = min(12, (n - 1 - loop) // 3)
            target = np.tile(v[loop], (span + 1, 1))
            if ty == 0 and v[-1] @ target[0] < 0:
                target = -target
            if np.linalg.norm(target[0] - v[-1]) > 0.00001:
                w = smooth(np.linspace(0, 1, span + 1))[:, None]
                v[-span - 1 :] += w * (target - v[-1])
            v[-1] = target[-1]
        if ty == 0:
            v /= np.linalg.norm(v, axis=1, keepdims=True)
            # Suppress discontinuous quaternion flips at transition edges.
            for _ in range(32):
                dot = (v[1:] * v[:-1]).sum(axis=1)
                fast = np.abs(dot) < np.cos(np.deg2rad(18))
                if not fast.any():
                    break
                adjust = np.flatnonzero(fast[1:] | fast[:-1]) + 1
                adjust = adjust[adjust != loop]
                z = v[adjust]
                u = 2 * z
                for delta in [-1, 1]:
                    a = v[adjust + delta]
                    u += np.where((a * z).sum(axis=1, keepdims=True) < 0, -a, a)
                v[adjust] = u / np.linalg.norm(u, axis=1, keepdims=True)
            v[1:] *= np.cumprod(np.where((v[1:] * v[:-1]).sum(1) < 0, -1.0, 1.0))[
                :, None
            ]
        assert np.isfinite(v).all()
    if key in ((0, 113), (0, 115), (2, 4), (2, 6), (2, 17), (2, 18)):
        # Independent leg and neck sources can have different hip heights.
        # Lift the local pelvis only on ground penetration, easing either
        # side of the lowest foot. The movement track remains untouched.
        m = skeleton(True)
        fkpos = fk(m, n, tr)
        ground = fkpos[:, [m["remap"][j] for j in [18, 23]], 1, 3].min(1)
        need = np.maximum(0.0, 1.0 - ground)
        pad = np.pad(need, (6, 6))
        lift = np.max(
            [
                pad[6 + j : 6 + j + n] * float(np.cos(j * np.pi / 14) ** 2)
                for j in range(-6, 7)
            ],
            axis=0,
        )
        # Join the two support heights as well as their source poses.
        # A one-sided filter at the file boundary can miss a lower foot
        # just beyond the wrap point. Preserve the larger clearance.
        if loop < n - 1:
            shared = max(lift[loop], lift[-1])
            for center in (loop, n - 1):
                lift = np.maximum(lift, shared * smooth(1 - np.abs(ticks - center) / 6))
        tr[0, 1][:, 1] += lift
    return tr


def encode(head, x, loop):
    """NX quaternions use four signed 14-bit components. Preserve flags."""
    kind = head[1]
    n = len(x)
    ref = loop if loop < n else 0
    pos = x[ref].copy()
    if kind:
        pos[3] = up("<f", head, 28)[0]
    head[16:32] = pk("<4f", *pos)
    if np.max(np.ptp(x, axis=0)) < 1e-7:
        head[0] = 1 if kind else 2
        return head, b"", b""
    deviation = np.linalg.norm(x[1:-1] - 0.5 * (x[2:] + x[:-2]), axis=1)
    tol = [0.00022, 0.024, 0.0002][kind]
    keys = np.unique(
        np.r_[np.arange(0, n, 2), np.where(deviation > tol)[0] + 1, n - 1, ref]
    ).astype(int)
    step = np.diff(keys, append=n - 1)
    v = x[keys]
    if not kind:
        head[0] = 6
        q = np.rint(v * 4096).astype("<i8").astype("<u8") & 16383
        data = step.astype("<u8")
        for y in q.T:
            data = (data << 14) | y
        return head, b"", data.tobytes()
    head[0] = 4
    a = v[:, :3].min(axis=0)
    span = np.ptp(v[:, :3], axis=0)
    limits = pk("<8f", *span, 0, *a, pos[3])
    quant = np.rint(65535 * (v[:, :3] - a) / np.where(span, span, 1)).clip(0, 65535)
    return head, limits, np.column_stack([quant, step]).astype("<u2").tobytes()


def repack(bank, d, changes):
    offsets = clips(d, "<")
    target = bytearray(d[: up("<I", d, min(h for h in offsets if h))[0]])
    for slot, h in enumerate(offsets):
        if not h:
            continue
        p, count, n, loop = up("<4I", d, h)
        key = (bank, slot)
        schedule = plan(key, n, loop)
        tracks = [motion.rawtrack(d, a) for a in range(p, p + count * 36, 36)]
        if schedule:
            tr = animate(key, n, loop, schedule)
            # Supply a matching descriptor set when changing to/from clip 41.
            if not any(i == 41 for i, _ in schedule):
                del tr[137, 0], tr[4, 2]
            templates = {(head[3], head[1]): head for head, _, _ in tracks}
            tracks = [entry for entry in tracks if entry[0][3] == 255]
            for bone, kind in sorted(
                tr, key=lambda pair: (skeleton(True)["remap"][pair[0]], pair[1])
            ):
                head = templates.get(
                    (bone, kind),
                    bytearray(
                        pk("<4Bf2I4fI", 2, kind, 0, bone, 1.0, 0, 0, 0, 0, 0, 0, 0)
                    ),
                )
                tracks.append((head, b"", b""))
            for j, (head, _, _) in enumerate(tracks):
                if head[3] != 255:
                    tracks[j] = encode(head, tr.pop((head[3], head[1])), loop)
            assert not tr, key
            changes[key] = schedule
        motion.packbank(target, h, d, tracks)
    return bytes(target)
