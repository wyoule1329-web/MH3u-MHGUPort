"""Qurupeco R3. Build indexed NX tracks from every regular em003 LMT."""

from scan import *
import motion, retime
import numpy as np


@lru_cache(None)
def directory():
    # Preserve the existing GU index space, including unused entries.
    slots = {}
    for b, (_, d) in enumerate(lm(pe)):
        start = len(clips(lm(ku)[b][1], "<"))
        for i, h in enumerate(clips(d, ">")):
            if h:
                assert start < 255
                slots[b * 100 + i] = (b << 8) + start
                start += 1
    assert len(slots) == 97
    return slots


def originals(idx):
    d = lm(pe)[idx // 100][1]
    h = clips(d, ">")[idx % 100]
    p, n, f, l = up(">4I", d, h)
    work = bytearray(64)
    tracks = []
    for k in range(n):
        work[:36] = motion.copytrack(work, d, p + k * 36, f, f)
        tracks.append(motion.rawtrack(work, 0))
    tracks.sort(key=lambda row: row[0][3] != 255)
    assert sum(head[3] == 255 for head, b, v in tracks) == 1
    # NX's root has an explicit rotating channel even for the Cafe neutral pose.
    tracks.insert(
        1, (bytearray(pk("<4Bf2I4fI", 2, 0, 0, 0, 1.0, 0, 0, 0, 0, 0, 1, 0)), b"", b"")
    )
    remap = retime.skeleton(True)["remap"]
    tracks[1:] = sorted(tracks[1:], key=lambda z: (remap[z[0][3]], z[0][1]))
    header = bytearray(60)
    header[8:52] = motion.swap(d[h + 8 : h + 52], 4)
    assert up("<I", header, 48)[0] == 0x800000
    return header, tracks


# Replace redundant R2 gestures with the corresponding travel, landing,
# response and aerial material. Leave the target's clocks and paths alone.
TRANSFER = {
    (0, 112): 20,
    (1, 37): 28,
    (1, 25): 43,
    (1, 102): 61,
    (1, 17): 65,
    (3, 26): 122,
    (0, 103): 205,
    (2, 22): 212,
    (2, 6): 213,
}


def assign(key, n, loop):
    if key in ((2, 6), (2, 22)):
        # Keep the charge-to-skid handoff exactly, change only the mid-run.
        s = retime.plan(key, n, loop)
        return [(TRANSFER[key] if src == 208 else src, pts) for src, pts in s]
    src = TRANSFER[key]
    f = retime.source(src)[0]
    return [retime.segment(src, 0, 0, n - 1, f - 1)]


def replace(key, d, h, tracks):
    n, loop = up("<II", d, h + 8)
    schedule = assign(key, n, loop)
    tr = retime.animate(key, n, loop, schedule)
    if key == (2, 22):
        # This stride ends at a different height to its GU takeoff.
        # Blend in a local pelvis lift only where the toes cross ground.
        m = retime.skeleton(True)
        xyz = retime.fk(m, n, tr)
        lowest = xyz[:, [m["remap"][j] for j in (18, 23)], 1, 3].min(1)
        need = np.pad(np.maximum(0.0, 1.0 - lowest), (6, 6))
        tr[0, 1][:, 1] += np.max(
            [
                need[j + 6 : j + 6 + n] * np.cos(j * np.pi / 14) ** 2
                for j in range(-6, 7)
            ],
            0,
        )
    if key == (2, 6):
        # Crossfade back to the entry used by the loop at 2/2.
        base = retime.animate(key, n, loop, retime.plan(key, n, loop))
        for k, v in tr.items():
            v[:12] = retime.mix(
                base[k][:12], v[:12], retime.smooth(np.linspace(0, 1, 12)), k[1] == 0
            )
    return [
        item
        if item[0][3] == 255
        else retime.encode(item[0], tr[item[0][3], item[0][1]], loop)
        for item in tracks
    ]


AIR = (211, 215, 216, 54, 56)


def airborne(idx):
    # These airborne phases normally rely on Cafe's flight controller.
    # Reproduce the lift in a dedicated copy. Do not change the raw take.
    hdr, tracks = originals(idx)
    f, l, tr = retime.source(idx)
    for j, (head, _, _) in enumerate(tracks):
        if head[3] == 0 and head[1] == 1:
            root = tr[0, 1].copy()
            if idx in (54, 56):
                root[:, 1] += np.interp(
                    np.arange(f), [0, 18, f - 16, f - 1], [305, 318, 318, 290]
                )
            elif idx == 211:
                root[:, 1] += np.interp(
                    np.arange(f), [0, 14, 50, f - 1], [232, 310, 330, 300]
                )
            else:
                root[:, 1] += np.interp(
                    np.arange(f), [0, f - 1], [305, 290] if idx == 215 else [290, 290]
                )
            tracks[j] = retime.encode(head, root, l)
            break
    else:
        raise AssertionError(idx)
    return hdr, tracks


def bank(b, d):
    old = clips(d, "<")
    add = {value & 255: src for src, value in directory().items() if value >> 8 == b}
    if b == 2:
        for idx in AIR:
            add[len(old) + len(add)] = -idx
    count = len(old) + len(add)
    out = bytearray(d[:6] + pk("<H", count) + bytes(count * 4))
    out.extend(bytes(-len(out) % 16))
    desc = {}
    for i in range(count):
        if i < len(old) and not old[i]:
            continue
        pos = len(out)
        put("<I", out, 8 + 4 * i, pos)
        if i in add:
            hdr, tracks = originals(add[i]) if add[i] > 0 else airborne(-add[i])
            # Standard null event tables with the exact source duration.
            anchor = next(h for h in old if h)
            ev = up("<I", d, anchor + 52)[0]
            hdr[52:56] = pk("<I", ev)
            desc[i] = (pos, anchor, tracks)
        else:
            h = old[i]
            hdr = d[h : h + 60]
            p, n = up("<II", hdr)
            tracks = [motion.rawtrack(d, k) for k in range(p, p + n * 36, 36)]
            if (b, i) == (2, 12):
                src, body = originals(50)
                assert hdr[8:16] == src[8:16]
                tracks = tracks[:1] + body[1:]
            if (b, i) in TRANSFER:
                tracks = replace((b, i), d, h, tracks)
            desc[i] = (pos, h, tracks)
        out.extend(hdr)
        out.extend(bytes(4))
    for i, (pos, h, tracks) in desc.items():
        # packbank reads the event pointer from its source header at pos.
        # Build a small, relocated copy for each clip to avoid carrying any
        # original stream addresses into the expanded directory.
        o = up("<I", d, h + 52)[0]
        out_event = pos + 64
        temp = bytearray(out_event) + d[o : o + 320]
        put("<I", temp, pos + 52, out_event)
        for j in range(4):
            assert up("<2I", d, o + 64 + 72 * j) == (1, o + 288 + 8 * j)
            put("<I", temp, out_event + 68 + 72 * j, out_event + 288 + 8 * j)
            if i in add:
                put("<2I", temp, out_event + 288 + 8 * j, 0, up("<I", out, pos + 8)[0])
        motion.packbank(out, pos, temp, tracks)
    assert sum(bool(h) for h in clips(out, "<")) == sum(bool(h) for h in old) + len(add)
    return bytes(out)


def bill(raw, remain=0.32):
    """Give the bill a skull anchor. Keep a smaller amount of the call flare."""
    z = bytearray(raw)
    m = tm.parse(raw)
    head = m["remap"][3]
    for s in m["mesh_list"]:
        if s["group"] not in (1, 2):
            continue
        p = m["offsets"]["vb"] + s["streamOff"] + 28 * s["vertexStart"]
        for off in range(p, p + s["numVertices"] * 28, 28):
            old = up("<4B", z, off + 16)
            a = up("<h", z, off + 6)[0] / 32767
            b, c = up("<2e", z, off + 24)
            w = [a, b, c, 1 - a - b - c]
            moving = [
                (joint, weight * remain)
                for joint, weight in zip(old, w)
                if weight > 0.0005 and joint != head
            ]
            assert len(moving) <= 2
            assert all(
                m["bone_list"][i]["index"] in (134, 135, 136, 137) for i, _ in moving
            )
            if s["group"] == 2 or not moving:
                put("<h", z, off + 6, 32767)
                put("<4B", z, off + 16, head, head, head, head)
                put("<2e", z, off + 24, 0, 0)
                continue
            # All four indices are valid even for a zero-weight channel.
            # The residual is explicitly assigned to the skull.
            ids = [head] + [i for i, v in moving] + [head, head]
            weights = (
                [1 - sum(v for i, v in moving)] + [v for i, v in moving] + [0.0, 0.0]
            )
            put("<h", z, off + 6, round(weights[0] * 32767))
            put("<4B", z, off + 16, *ids[:4])
            put("<2e", z, off + 24, *weights[1:3])
    return bytes(z)
