"""R7. Correct Qurupeco's takeoff poses without changing the GU flight controller."""

from revision6 import *

R7 = OUT / "Qurupeco-R7"
BASE6 = "3734378c4b7fdeff1df9bef9f8cc5127c9b5eee36a91c5e6160442ca4bb2d449"
DELTA7 = R7 / "Qurupeco-G1-R6-to-R7.zip"
PATCH7 = R7 / "Qurupeco-G1-R7-V3-patch.zip"

# Each grounded windup ends one tick before the controller adds the specified
# height. Express the incoming pose in ground coordinates during the blend.
# GU 1.4 entries d4c898 -> d4cf68, d4d0b8 -> d4d0f8 and d51568 -> d51708.
TAKEOFF = {
    0x118: (0x119, 403, (0, 0, 8, 21, 17, 44, 23, 54, 30, 54), 18),
    0x168: (0x169, 300, (0, 0, 19, 16, 44, 34, 62, 46, 69, 51, 74, 54), 66),
}
# These moves already start in the right coordinate space. Account for the
# actual sole below the last joint on both feet, including the corrected
# airborne phase of the hop and leaping strike. 0x169 is relative to +300.
SUPPORT = {0x10E: 0, 0x165: 0, 0x119: 403, 0x169: 300, 0x214: 0, 0x256: 0, 0x257: 0}


def load6():
    with archive(PATCH6, BASE6) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    meta = json.loads((R6 / "build.json").read_text())
    assert len(parts) == 44 and all(
        sha(d) == meta["files"][k]["sha256"] for k, d in parts.items()
    )
    return parts, meta


def read_pose(rows, code):
    d = lm(rows)[code >> 8][1]
    return kin.local(d, clips(d, "<")[code & 255], "<")


def mesh_samples(m, *, full=False):
    # The two leg streams are separate draws of group 0. Select both by
    # joint membership and bake the bind transform into the skin weights.
    limbs = []
    ids = np.array([bone["index"] for bone in m["bone_list"]])
    for s in m["mesh_list"]:
        if s["group"] == 100 or s["drawMode"] != 0xEFFF:
            continue
        assert s["stride"] == 28
        off = s["streamOff"] + s["vertexStart"] * 28
        buf = np.frombuffer(m["vb"], "u1", s["numVertices"] * 28, off).reshape(-1, 28)
        mask = np.isin(ids[buf[:, 16]], [16, 17, 18, 21, 22, 23])
        if full:
            limbs.append(buf)
        elif mask.any():
            limbs.append(buf[mask])
    assert len(limbs) > 2 if full else len(limbs) == 2
    v = np.concatenate(limbs)
    bi = v[:, 16:20]
    wt = np.column_stack(
        (v[:, 6:8].copy().view("<i2") / 32767, v[:, 24:28].copy().view("<f2"))
    )
    wt = np.c_[wt, 1 - wt.sum(1)]
    x = np.column_stack([v[:, :6].copy().view("<i2") / 32767, np.ones(len(v))])
    ib = np.array(m["invbind"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    verts = (ib[bi] @ x[:, None, :, None])[..., 0] * wt[:, :, None]

    def height(n, tr):
        t = kin.fk(m, n, tr)
        return np.concatenate(
            [
                np.einsum("fnbi,nbi->fn", t[j : j + 16, :, 1, :][:, bi], verts).min(1)
                for j in range(0, n, 16)
            ]
        )

    return height


def clearance(height, n, tr, altitude, *, join=False):
    # Smooth only upward into adjacent ticks. Never push an airborne foot
    # down. A small margin covers NX re-quantization and fractional ticks.
    need = np.maximum(0.0, 1.0 - altitude - height(n, tr))
    if altitude or join:
        # A feather can pass through the ground between two valid samples.
        # Bound both ends of each interval by its deepest subframe.
        sub = np.arange((n - 1) * 4 + 1) / 4
        a = sub.astype(int)
        b = np.minimum(a + 1, n - 1)
        detail = {
            k: src.retime.mix(x[a], x[b], sub - a, k[1] == 0) for k, x in tr.items()
        }
        gap = 1.5 - altitude - height(len(sub), detail)
        guard = gap[:-1].reshape(-1, 4)[:, 1:].max(1)
        need[:-1] = np.maximum(need[:-1], guard)
        need[1:] = np.maximum(need[1:], guard)
        if join:
            need[-1] = 0
    pad = np.pad(need, (5, 5))
    lift = np.max(
        [pad[5 + j : 5 + j + n] * np.cos(j * np.pi / 12) ** 2 for j in range(-5, 6)],
        axis=0,
    )
    if join:
        # At the last tick the following pose already provides clearance.
        # Let the extra lift from neighboring samples fade out at the seam.
        lift = need + (lift - need) * src.retime.smooth(np.arange(n)[::-1] / 5)
    tr[0, 1][:, 1] += lift
    return lift


def windup(code, rows, following):
    nxt, upward, anchors, begin = TAKEOFF[code]
    n, loop, base = read_pose(rows, code)
    assert n == anchors[-2] + 1 and loop == 0xFFFFFFFF
    # MH3U 42 starts at rest, crouches and pushes off. 66 and 68 instead
    # start with the hip near zero and expect an already airborne origin.
    tr = src.retime.animate(
        (1, code & 255), n, loop, [src.retime.segment(42, *anchors)]
    )
    del tr[4, 2], tr[137, 0]
    jaw = tr[4, 0]
    jaw[:, 1:3] = 0
    jaw /= np.linalg.norm(jaw, axis=1, keepdims=True)
    assert tr.keys() == base.keys() - {(255, 4)} == following.keys() - {(255, 4)}
    w = src.retime.smooth(np.linspace(0, 1, n - begin))
    for key, a in tr.items():
        target = np.tile(following[key][0], (len(w), 1))
        if key == (0, 1):
            target[:, 1] += upward
        a[begin:] = src.retime.mix(a[begin:], target, w, key[1] == 0)
    return tr


def encode_local(d, changes):
    # Redirect only edited descriptors. Preserve GU movement tracks,
    # events, duration, loop points and all other pointer positions.
    out = bytearray(d)
    for slot, edited in changes.items():
        h = clips(d, "<")[slot]
        p, count, n, loop = up("<4I", d, h)
        written = set()
        for a in range(p, p + count * 36, 36):
            key = d[a + 3], d[a + 1]
            if key not in edited:
                continue
            assert key[0] != 255 and len(edited[key]) == n
            head, bounds, data = src.retime.encode(
                bytearray(d[a : a + 36]), edited[key], loop
            )
            put("<I", head, 32, src.motion.put(out, bounds) if bounds else 0)
            put("<II", head, 8, len(data), src.motion.put(out, data) if data else 0)
            out[a : a + 36] = head
            written.add(key)
        assert written == edited.keys()
    return bytes(out)


def patch(rows):
    model = tm.parse(rows[4][2])
    height = mesh_samples(model)
    # The wing and tail tips pass close to the floor on the first beat.
    # Check all draws, including broken-part variants, on the two handoffs.
    full = mesh_samples(model, full=True)
    changes = {}
    audit = {}
    for code, offset in SUPPORT.items():
        n, loop, tr = read_pose(rows, code)
        lift = clearance(full if offset else height, n, tr, offset)
        if loop < n:
            assert not lift[loop:].any()
        if code in (0x256, 0x257):
            assert not lift[12:].any()
        changes[code] = {(0, 1): tr[0, 1]}
        audit[hex(code)] = dict(
            origin=offset,
            max_lift=float(lift.max()),
            ticks=np.flatnonzero(lift).tolist(),
        )
    for code, (nxt, offset, timing, start) in TAKEOFF.items():
        follow = read_pose(rows, nxt)[2]
        follow.update(changes.get(nxt, {}))
        tr = windup(code, rows, follow)
        lift = clearance(full, len(tr[0, 1]), tr, 0, join=True)
        assert lift[-1] < 0.001
        changes[code] = tr
        audit[hex(code)] = dict(
            source=42,
            anchors=timing,
            blend=start,
            next_motion=hex(nxt),
            origin_change=offset,
        )
    for b in (1, 2):
        k, t, d = rows[6 + b]
        subset = {i & 255: tr for i, tr in changes.items() if i >> 8 == b}
        rows[6 + b] = (k, t, encode_local(d, subset))
    return audit


def build7():
    parts, meta = load6()
    rows = readarc(parts[ACTOR])[1]
    audit = patch(rows)
    parts[ACTOR] = arc(rows)
    meta["files"][ACTOR].update(size=len(parts[ACTOR]), sha256=sha(parts[ACTOR]))
    for row in meta["motion_slots"]:
        code = (row[0] << 8) | row[1]
        if code in TAKEOFF:
            row[2] = [42, {0x118: 43, 0x168: 68}[code]]
    writezip(DELTA7, {ACTOR: parts[ACTOR]})
    writezip(PATCH7, parts)
    meta.update(
        revision=7,
        previous=BASE6,
        delta=sha(DELTA7.read_bytes()),
        sha256=sha(PATCH7.read_bytes()),
        flight_corrections=audit,
    )
    (R7 / "build.json").write_text(json.dumps(meta, indent=2) + "\n")
    for fn, key in ((DELTA7, "delta"), (PATCH7, "sha256")):
        print(fn.name, fn.stat().st_size, meta[key])


if __name__ == "__main__":
    build7()
