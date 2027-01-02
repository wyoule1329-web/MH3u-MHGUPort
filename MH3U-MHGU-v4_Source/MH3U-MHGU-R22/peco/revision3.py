"""Build an R2 incremental and a cumulative 44-file V3 overlay. No R2 writes."""

from scan import *
import json, runtime
from revision import PATCH as PREVIOUS, R2, ACTOR
import source_r3 as src, contact_r3 as hit, dispatch_r3 as drive

R3 = OUT / "Qurupeco-R3"
DELTA = R3 / "Qurupeco-G1-R2-to-R3.zip"
PATCH = R3 / "Qurupeco-G1-R3-V3-patch.zip"
R2SHA = "66a72b9da1e59bd7e69bcaad022bccb609fd9cf03a7de73e299e587e24f7ebc4"


def previous():
    with archive(PREVIOUS, R2SHA) as z:
        parts = {k: z.read(k) for k in z.namelist()}
    meta = json.loads((R2 / "build.json").read_text())
    assert len(parts) == 44 and all(
        sha(v) == meta["files"][k]["sha256"] for k, v in parts.items()
    )
    return parts, meta


def build():
    parts, meta = previous()
    old = readarc(parts[ACTOR])[1]
    rows = old.copy()
    commands, total = drive.scripts(rows[527][2], meta["decisions"])
    converted = {
        4: src.bill(old[4][2]),
        520: hit.attacks(old[520][2]),
        521: hit.volumes(old[521][2]),
        527: commands,
    }
    for i in range(4):
        converted[6 + i] = src.bank(i, old[6 + i][2])
    for i, d in converted.items():
        rows[i] = (*old[i][:2], d)
    parts[ACTOR] = arc(rows)
    parts[runtime.NS] = drive.module(parts[runtime.NS])
    updated = {k: parts[k] for k in (ACTOR, runtime.NS)}
    used = set()
    for row in meta["motion_slots"]:
        key = tuple(row[:2])
        if key in src.TRANSFER:
            row[2] = [
                idx
                for idx, pts in src.assign(
                    key,
                    row[3],
                    up(
                        "<I",
                        lm(rows)[key[0]][1],
                        clips(lm(rows)[key[0]][1], "<")[key[1]] + 12,
                    )[0],
                )
            ]
        target = lm(rows)[key[0]][1]
        h = clips(target, "<")[key[1]]
        row[4] = up("<I", target, h + 4)[0]
        used.update(row[2])
    for name, steps in drive.PROGRAMS:
        used.update(srcid for srcid, hits in steps)
    assert used == set(src.directory()), (
        sorted(set(src.directory()) - used),
        sorted(used - set(src.directory())),
    )
    print("Source assignments", len(used), "custom routing references", total)
    for k, v in updated.items():
        meta["files"][k].update(size=len(v), sha256=sha(v))
    writezip(DELTA, updated)
    writezip(PATCH, parts)
    for k in ("retimed", "checks", "guarded_script"):
        meta.pop(k, None)
    meta.update(
        revision=3,
        previous=R2SHA,
        delta=sha(DELTA.read_bytes()),
        sha256=sha(PATCH.read_bytes()),
        source_clips=len(used),
        source_directory={
            i: dict(bank=k >> 8, slot=k & 255) for i, k in src.directory().items()
        },
        routes=drive.PICKS,
        programs=drive.PROGRAMS,
        projectile_ticks=drive.SHOTS,
        script_references=total,
        damage_rows=hit.HIT,
        first_action=drive.FIRST,
        source_bindings=drive.bindings(),
    )
    (R3 / "build.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(DELTA.name, DELTA.stat().st_size, meta["delta"])
    print(PATCH.name, PATCH.stat().st_size, meta["sha256"])


if __name__ == "__main__":
    build()
