"""Create the Qurupeco R2 incremental and clean V3 patches in a new directory."""

from scan import *
import retime, bird, json

R1 = OUT / "Qurupeco"
R2 = OUT / "Qurupeco-R2"
PATCH = R2 / "Qurupeco-G1-R2-V3-patch.zip"
DELTA = R2 / "Qurupeco-G1-R1-to-R2.zip"
ACTOR = NX + bird.BOSS
ORIGINAL = "07ae7ba8247f95d02377f76186ad7cafda4577b09691f84dc35ef71bfc418285"


def matte(raw, counts=None):
    # The existing diffuse-only facial material and the body share the same
    # atlas. Rebind just the two interchangeable bill meshes. Do not modify
    # their UVs, bone indices or break-state assignments.
    m = tm.parse(raw)
    z = bytearray(raw)
    touched = {}
    for j, s in enumerate(m["mesh_list"]):
        if s["group"] not in (1, 2):
            continue
        at = m["offsets"]["meshes"] + 48 * j + 4
        val = up("<I", z, at)[0]
        assert val & 4095 == s["group"] and (val >> 12) & 4095 == s["material"] == 1
        put("<I", z, at, val & ~(4095 << 12))
        touched[s["group"]] = s["numVertices"]
    assert touched == (counts or {1: 203, 2: 289})
    after = tm.parse(bytes(z))
    assert after["vb"] == m["vb"] and after["ib"] == m["ib"]
    for a, b in zip(m["mesh_list"], after["mesh_list"], strict=True):
        if a["group"] in (1, 2):
            assert {k for k in a if a[k] != b[k]} == {"material", "raw"}
            assert b["material"] == 0
        else:
            assert a == b
    return bytes(z)


def guard(d):
    # 7/70 and 7/71 are variant-only buried-beak attacks. They use an
    # additional motion bank which the regular host does not register.
    # Redirect this one leaf script locally, retaining all rolls/gates.
    ver, g = emc.parse(d)
    assert g[1][42].hex() == "2e00000007462e020007472effff"
    assert g[1][7].hex() == "000706ff"
    g[1][42] = g[1][7]
    data = emc.build(g, ver)
    assert emc.parse(data) == (ver, g)
    assert not any(op in s for op in (b"\x00\x07F", b"\x00\x07G") for s in g[1])
    return data


def load():
    with archive(R1 / "Qurupeco-G1-V3-patch.zip", ORIGINAL) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    meta = json.loads((R1 / "build.json").read_text())
    assert set(meta["files"]) == set(parts) and len(parts) == 44
    assert all(sha(b) == meta["files"][k]["sha256"] for k, b in parts.items())
    return parts, meta


def build_r2():
    parts, meta = load()
    rows = readarc(parts[ACTOR])[1]
    old = rows.copy()
    changes = {}
    for i in (4, 6, 7, 8, 9, 527):
        k, t, d = rows[i]
        if i == 4:
            d = matte(d)
        elif i == 527:
            d = guard(d)
        else:
            d = retime.repack(i - 6, d, changes)
        rows[i] = (k, t, d)
    assert {i for i, x in enumerate(rows) if old[i] != x} == {4, 6, 7, 8, 9, 527}
    parts[ACTOR] = arc(rows)
    for row in meta["motion_slots"]:
        b, i = row[:2]
        if (b, i) in changes:
            row[2] = [src for src, _ in changes[b, i]]
            row[4] = 56 if 41 in row[2] else 54
    meta["source_clips"] = len({v for r in meta["motion_slots"] for v in r[2]})
    meta["files"][ACTOR].update(sha256=sha(parts[ACTOR]), size=len(parts[ACTOR]))
    writezip(DELTA, {ACTOR: parts[ACTOR]})
    writezip(PATCH, parts)
    meta.update(
        revision=2,
        sha256=sha(PATCH.read_bytes()),
        previous=ORIGINAL,
        delta=sha(DELTA.read_bytes()),
        guarded_script=42,
        retimed={f"{a}/{b}": schedule for (a, b), schedule in changes.items()},
    )
    (R2 / "build.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(
        len(changes),
        "retimed slots;",
        meta["source_clips"],
        "source motions;",
        len(rows),
        "actor resources",
        flush=True,
    )
    print(DELTA.name, DELTA.stat().st_size, meta["delta"])
    print(PATCH.name, PATCH.stat().st_size, meta["sha256"])


if __name__ == "__main__":
    build_r2()
