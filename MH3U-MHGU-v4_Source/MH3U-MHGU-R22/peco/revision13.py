"""R13. Short electrical sparks at the wing contacts in Thunder Without Rain."""

from crimson import (
    ACTOR,
    CQ,
    readarc,
    arc,
    pk,
    up,
    put,
    rt,
    sha,
    json,
    archive,
    writezip,
    OUT,
)
from revision12 import PATCH, R12
from revision4 import EFL, fx, records, name

BASE12 = "15165fcc6d835b5ed26c0acff00ead0e76f3dd1bf8876126eb49850babadbf59"
R13 = OUT / "Crimson-Qurupeco-R13"
UPDATE = R13 / "Crimson-Qurupeco-Sparks-R12-to-R13.zip"
FULL = R13 / "Both-Qurupecos-G1-R13-V3-patch.zip"
UNDO = R13 / "Restore-R12-Claps.zip"
OLD_FX = r"effect\em\em003\em003_00_014"
SPARK = r"effect\em\em008\em008_13_880"
CRACKLE = r"effect\base\cm102_003"
# One birth per layer. At 60 Hz the outer streak fades by 7/60 s.
LAYERS = ((1, 2, 3, 19.0, (174, 218, 255, 255)), (2, 1, 4, 11.0, (91, 155, 255, 248)))


def load12():
    with archive(PATCH, BASE12) as z:
        prev = {p: z.read(p) for p in z.namelist()}
    info = json.loads((R12 / "build.json").read_text())
    assert info["sha256"] == BASE12 and info["revision"] == 12
    assert len(prev) == 85 and all(
        sha(v) == info["files"][k]["sha256"] for k, v in prev.items()
    )
    return prev, info


def sparks(data):
    # Keep the two small branching arc meshes only. Drop the flash, long
    # bolt and polyline. None of these one-shot particles requires a stop.
    info, bad = fx.check_efl(data)
    assert not bad and info["n"] == 5 and not up("<I", data, 44)[0]
    entries = info["ents"][:2]
    keep = {p >> 8 for row in entries for p in row} | set(info["tail"])
    blocks = {
        o - 48: bytearray(data[o : o + n])
        for o, n, t in info["blocks"]
        if o - 48 in keep
    }
    for entry, (rise, hold, fade, size, color) in zip(entries, LAYERS, strict=True):
        assert [w & 255 for w in entry] == [0, 5, 17, 2]
        emitter, mesh, life, motion = [blocks[w >> 8] for w in entry]
        assert up("<H", emitter, 12) == (1,) and fx.efl_paths(mesh) == [CRACKLE]
        assert len(life) == 16 and up("<I", life, 12) == (1,)
        # Emit class 0x11 has a single particle with an alpha envelope.
        # Remove the "held" bit from both. No repeats, no long fade-in.
        life[:] = pk("<4I", rise, hold, fade, 0)
        assert up("<f", mesh, 40) == (20.0,)
        put("<f", mesh, 40, size)
        mesh[72:80] = bytes(color) * 2
        # Tilt the outer arc to keep its texture visible to a high camera.
        if up("<f", mesh, 0xD8) == (0.0,):
            put("<f", mesh, 0xD0, 0.5235987756)
        # Limit the original upward drift to keep the spark between the wings.
        assert up("<f", motion, 40)[0] in (10.0, 2.0)
        put("<f", motion, 40, 2.0)
    # Entries store offsets relative to the end of the 48-byte header.
    # Preserve both transforms and the original layout inside each block.
    hdr = bytearray(data[:48])
    payload = bytearray((16 * len(entries) + 4 * len(info["tail"]) + 15) & ~15)
    offset = {}
    for p in sorted(keep):
        assert len(blocks[p]) % 16 == 0
        offset[p] = len(payload)
        payload.extend(blocks[p])
    for i, entry in enumerate(entries):
        put("<4I", payload, 16 * i, *[(offset[v >> 8] << 8) | (v & 255) for v in entry])
    for i, p in enumerate(info["tail"]):
        put("<I", payload, 16 * len(entries) + 4 * i, offset[p])
    put("<I", hdr, 8, len(payload))
    put("<H", hdr, 16, len(entries))
    result = bytes(hdr + payload)
    assert not fx.check_efl(result)[1] and set(fx.efl_paths(result)) == {CRACKLE}
    return result


def actor(raw):
    rows = readarc(raw)[1]
    key, kind, original = rows[365]
    assert (key, kind) == (OLD_FX, EFL) and all(k != SPARK for k, t, b in rows)
    rows[365] = (SPARK, EFL, sparks(original))
    key, kind, pel = rows[392]
    assert len(SPARK) == len(OLD_FX) and pel.count(OLD_FX.encode()) == 1
    assert name(dict(records(pel, 2))[880]) == OLD_FX
    rows[392] = (key, kind, pel.replace(OLD_FX.encode(), SPARK.encode()))
    return arc(rows)


def module(raw):
    # The R12 forward cue (24) precedes wing closure (29). Start the
    # one-tick rise at 28. The retreat's release (46) already leads its
    # wing contact by one tick. Leave the original contact clock untouched.
    b = bytearray(raw)
    off, va, n = up("<III", raw, 16)
    assert (off, va) == (256, 0)
    site = 0x1703B8
    target = 0x1705A0
    assert raw[off + site : off + site + 4] == rt.asm(site, "bl #0x17044c")
    # r1 = elapsed ticks, r8 = contact id. On a long stall acknowledge
    # a missed visual without posting it during the recovery animation.
    code = rt.asm(
        target,
        f"""
        push {{r0-r3,ip,lr}}
        bl #0x108c0
        movw r1,#{CQ}
        cmp r0,r1
        pop {{r0-r3,ip,lr}}
        bne post
        cmp r8,#68
        subseq r1,r1,#4
        blo #0x170444
        cmp r1,#4
        bhs #0x1703bc
        post:
        bl #0x17044c
        b #0x1703bc
    """,
    )
    assert target + len(code) <= 0x170600 and not any(
        b[off + target : off + target + len(code)]
    )
    b[off + target : off + target + len(code)] = code
    b[off + site : off + site + 4] = rt.asm(site, f"b #{target}")
    b[160:192] = bytes.fromhex(sha(b[off : off + n]))
    return bytes(b)


def assemble():
    before, info = load12()
    update = {ACTOR: actor(before[ACTOR]), rt.NS: module(before[rt.NS])}
    full = before | update
    for f, entries in (
        (UPDATE, update),
        (FULL, full),
        (UNDO, {k: before[k] for k in update}),
    ):
        writezip(f, entries)
        print(f.name, f.stat().st_size, sha(f.read_bytes()))
    for k, b in update.items():
        info["files"][k].update(sha256=sha(b), size=len(b))
    for field in ["direct", "previous_r10"]:
        info.pop(field, None)
    info.update(
        revision=13,
        previous=BASE12,
        delta=sha(UPDATE.read_bytes()),
        sha256=sha(FULL.read_bytes()),
        rollback=sha(UNDO.read_bytes()),
        clap=dict(event=880, forward=28, retreat=46, frames=7),
    )
    (R13 / "build.json").write_text(json.dumps(info, indent=2) + "\n")


if __name__ == "__main__":
    assemble()
