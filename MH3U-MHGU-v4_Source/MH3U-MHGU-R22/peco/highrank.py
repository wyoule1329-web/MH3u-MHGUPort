"""Build an R19 overlay and a complete V3 overlay without overwriting the inputs."""

import json
from pathlib import Path

from base import NX, OUT, files, sha, stock, writezip
from hr_gear import TUNDRA, build_armor, source, tables
from hr_module import ips, module
from hr_quests import RESULT, quests
from runtime import IPS, NS

DEST = OUT / "MH3U-High-Rank-R20"
UPDATE = DEST / "MH3U-R19-to-R20-High-Rank.zip"
FULL = DEST / "MH3U-R20-Complete-V3-Patch.zip"
SHARED = {NS, IPS, NX + TUNDRA, NX + RESULT}


def build():
    before = {k: source.read(k) for k in source.namelist()}
    tb, stats = tables()
    q, records = quests()
    changed = {
        NS: module(before[NS]),
        IPS: ips(before[IPS]),
        NX + TUNDRA: tb,
        **q,
        **build_armor(),
    }
    assert set(changed) & set(before) == SHARED and len(changed) == 484
    assert not ((set(changed) - SHARED) & (files | stock))
    after = before | changed
    assert len(after) == 577
    for path, payload in ((UPDATE, changed), (FULL, after)):
        writezip(path, payload)
        print(path.name, path.stat().st_size, sha(path.read_bytes()), flush=True)
    assert all(before[k] == after[k] for k in before if k not in SHARED)
    info = {
        "revision": 20,
        "r16": json.loads((Path(source.filename).parent / "build.json").read_text())[
            "r16"
        ],
        "quest": 11166,
        "sha256": sha(FULL.read_bytes()),
        "delta": sha(UPDATE.read_bytes()),
        "previous": sha(Path(source.filename).read_bytes()),
        "quests": records,
        "gear": stats,
        "files": {
            k: {"sha256": sha(v), "replace": k in files, "size": len(v)}
            for k, v in sorted(after.items())
        },
    }
    (DEST / "build.json").write_text(
        json.dumps(info, indent=2, ensure_ascii=False) + "\n"
    )
    return info


def checker(info):
    import check_install_r17 as old

    spec = old.manifest()
    hashes = {k: v["sha256"] for k, v in info["files"].items()}
    spec.update(
        expected=hashes, earlier={k: sha(source.read(k)) for k in sorted(SHARED)}
    )

    def group(k):
        if k in SHARED:
            return "Shared code and tables"
        if k in source.namelist():
            return "R19 hunts and scenery"
        if "/player/" in k:
            return "High Rank armor models"
        if "/arc/quest/" in k:
            return "High Rank quest archives"
        return "High Rank quest headers, links and text"

    groups = {}
    for k in hashes:
        groups.setdefault(group(k), []).append(k)
    spec["groups"] = groups
    template = Path(old.__file__).with_suffix(".html").read_text()
    template = (
        template.replace("R17", "R20")
        .replace("R16", "R19")
        .replace("Qurupeco R20", "MH3U High Rank R20")
        .replace("Qurupeco installation", "MH3U High Rank installation")
        .replace(
            "accept a new G1 hunt for A Voice in the Sand",
            "look for Noisy Neighbor at Village 7★ or Hub 4★ once unlocked",
        )
        .replace(
            "97 patch files for both hunts and Sandy Plains",
            "577 patch files for the expansion",
        )
    )
    (DEST / "Check-R20.html").write_text(
        template.replace("/*MANIFEST*/null", json.dumps(spec, separators=(",", ":")))
    )


if __name__ == "__main__":
    checker(build())
