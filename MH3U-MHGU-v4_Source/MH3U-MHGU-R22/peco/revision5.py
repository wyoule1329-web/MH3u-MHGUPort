"""Build regular Qurupeco R5 for the user's MH3uV3 base."""

from revision4 import *
import flint_r5 as fl
import kinematics as kin
import numpy as np

R5 = OUT / "Qurupeco-R5"
BASE4 = "7fdfa9b09127b1b3dc272719badd6f23993a4e4b7ca80595ba2264ba3673a28f"
DELTA5 = R5 / "Qurupeco-G1-R4-to-R5.zip"
PATCH5 = R5 / "Qurupeco-G1-R5-V3-patch.zip"
SIZE = 0.60


def pel5(pel):
    result = bytearray(pel)
    for key, rec in records(pel, 2):
        if key not in (0, 1, 2):
            continue
        assert (
            name(rec).endswith(("em066_00_001", "em066_00_002")) and pel.count(rec) == 1
        )
        offset = pel.index(rec) + len(rec) - 160 + 32
        put("<3f", result, offset, *(a * SIZE for a in up("<3f", pel, offset)))
    return bytes(result)


def sizes(d):
    result = bytearray(d)
    for i in range(up("<I", d, 8)[0]):
        n, p = up("<II", d, 16 + 8 * i)
        assert n == 1
        put("<f", result, p + 12, SIZE * up("<f", d, p + 12)[0])
    return bytes(result)


def nose(d, groups=(1,)):
    # The intact upper bill shared the flare joints and could move away
    # from the skull. A single bind frame keeps the bridge and tip together.
    z = bytearray(d)
    m = tm.parse(d)
    head = m["remap"][3]
    for mesh in m["mesh_list"]:
        if mesh["group"] not in groups:
            continue
        assert mesh["stride"] == 28
        p = m["offsets"]["vb"] + mesh["streamOff"] + 28 * mesh["vertexStart"]
        for off in range(p, p + mesh["numVertices"] * 28, 28):
            put("<h", z, off + 6, 32767)
            put("<4B", z, off + 16, *([head] * 4))
            put("<2e", z, off + 24, 0, 0)
    return bytes(z)


def hinge(d):
    # Swing-twist decomposition about local X for the jaw. Leave every
    # head/neck channel, pure hinge track, scale and translation alone.
    out = bytearray(d)
    updated = []
    for i, h in enumerate(clips(d, "<")):
        if not h:
            continue
        p, n, f, l = up("<4I", d, h)
        for a in range(p, p + 36 * n, 36):
            if (d[a + 3], d[a + 1]) != (4, 0):
                continue
            dt, q = kin.native_keys(d, a)
            if np.max(np.abs(q[:, 1:3])) < 0.0001:
                continue
            vals = src.motion.sample(
                np.asarray(dt, dtype=int), q.copy(), np.arange(f), True
            )
            vals[:, 1:3] = 0
            vals /= np.linalg.norm(vals, axis=1, keepdims=True)
            desc, bounds, data = src.retime.encode(bytearray(d[a : a + 36]), vals, l)
            assert not bounds
            out += bytes(-len(out) % 16)
            put("<II", desc, 8, len(data), len(out) if data else 0)
            put("<I", desc, 32, 0)
            out[a : a + 36] = desc
            out += data
            updated.append(i)
    return bytes(out), updated


def load4():
    with archive(FULL, BASE4) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    meta = json.loads((R4 / "build.json").read_text())
    assert len(parts) == 44 and all(
        sha(d) == meta["files"][k]["sha256"] for k, d in parts.items()
    )
    return parts, meta


def build5():
    parts, meta = load4()
    rows = readarc(parts[ACTOR])[1]
    assert len(rows) == 546 and rows[392][0] == r"effect\pel\em\em008_00u"
    changes = {4: nose, 392: pel5, 480: sizes, 512: sizes, 523: sizes}
    for i, fn in changes.items():
        k, t, d = rows[i]
        if fn == sizes:
            assert k.endswith("hitsize") and k.startswith("shell")
        rows[i] = (k, t, fn(d))
    edits = []
    for b in range(4):
        k, t, d = rows[b + 6]
        buf, changed = hinge(d)
        if b == 2:
            buf = fl.lunge(buf)
        rows[b + 6] = (k, t, buf)
        edits.append(changed)
    k, t, d = rows[533]
    buf, rolls = fl.scripts(d)
    rows[533] = (k, t, buf)
    parts[ACTOR] = arc(rows)
    parts[runtime.NS] = fl.module(parts[runtime.NS])
    update = {k: parts[k] for k in (ACTOR, runtime.NS)}
    for k, d in update.items():
        meta["files"][k].update(size=len(d), sha256=sha(d))
    writezip(DELTA5, update)
    writezip(PATCH5, parts)
    meta["r4_decisions"] = meta.pop("decisions")
    meta.update(
        revision=5,
        previous=BASE4,
        delta=sha(DELTA5.read_bytes()),
        sha256=sha(PATCH5.read_bytes()),
        programs=fl.PROGRAMS,
        source_bindings=fl.bindings(),
        ground_rolls=rolls,
        projectile_scale=SIZE,
        hinge_slots=edits,
        flint_travel=float(fl.path()[-1]),
        active_cutoffs=fl.CUTOFF,
    )
    (R5 / "build.json").write_text(json.dumps(meta, indent=2) + "\n")
    print("Hinge tracks", list(map(len, edits)), "ground choices", len(rolls))
    for fn, key in [(DELTA5, "delta"), (PATCH5, "sha256")]:
        print(fn.name, fn.stat().st_size, meta[key])


if __name__ == "__main__":
    build5()
