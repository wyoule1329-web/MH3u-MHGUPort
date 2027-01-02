"""Generate a local R19 checker while preserving the pinned R17 checker."""

import json
from pathlib import Path

import check_install_r17 as earlier

DEST = earlier.OUT / "Qurupeco-R19"


def checker():
    spec = earlier.manifest()
    current = json.loads((DEST / "build.json").read_text())
    old = json.loads((earlier.OUT / "Qurupeco-R18" / "build.json").read_text())
    assert current["revision"] == 19 and old["sha256"] == current["previous"]
    hashes = {key: item["sha256"] for key, item in current["files"].items()}
    spec["expected"] = {k: v["sha256"] for k, v in old["files"].items()}
    actors = current["r19"]["changed"]
    assert set(hashes) == set(spec["expected"])
    assert {k for k, h in hashes.items() if h != spec["expected"][k]} == set(actors)
    spec["earlier"] = {k: spec["expected"][k] for k in actors}
    spec["expected"] = hashes
    previous = spec["groups"]
    others = previous.pop("Other files for both hunts")
    others.remove(actors[1])
    spec["groups"] = {
        "Regular Qurupeco · hunt files": [actors[0]],
        "Crimson Qurupeco · hunt files": [actors[1]],
        **{k: v for k, v in previous.items() if v != [actors[0]]},
        "Other files for both hunts": others,
    }
    assert sorted(k for group in spec["groups"].values() for k in group) == sorted(
        hashes
    )
    template = Path(earlier.__file__).with_suffix(".html").read_text()
    template = template.replace("R17", "R19").replace("R16", "R18")
    data = json.dumps(spec, separators=(",", ":"))
    assert "<" not in data and template.count("/*MANIFEST*/null") == 1
    (DEST / "Check-R19.html").write_text(template.replace("/*MANIFEST*/null", data))


if __name__ == "__main__":
    checker()
