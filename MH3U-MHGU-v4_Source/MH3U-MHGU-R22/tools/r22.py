"""Build and verify the complete R22 overlay on the MH3uV3 distribution."""

import argparse
import hashlib
import json
import os
import subprocess
import sys
import tomllib
from pathlib import Path
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parents[1]
PECO = ROOT / "peco"
MANIFEST = ROOT / "release/r22/manifest.json"
PATCH = ROOT / "out/MH3U-High-Rank-R22/MH3U-R22-Complete-V3-Patch.zip"
EXPECTED = "d206749b3555f9b9fb68edd6c90a5cc57f081c05b3b56b11f519c6f6b74cd0e4"
BIRDS = ("qurupeco", "crimson_qurupeco")
STAGES = (
    "build",
    "revision",
    *(f"revision{i}" for i in range(3, 11)),
    "crimson",
    *(f"revision{i}" for i in range(12, 18)),
    "check_install_r17",
    "revision18",
    "check_install_r18",
    "revision19",
    "check_install_r19",
    "highrank",
    "board_r21",
    "armor_r22",
)


def require(value, message):
    if not value:
        raise ValueError(message)


def load_toml(path):
    return tomllib.loads(path.read_text(encoding="utf-8"))


def check_source(path):
    # Compile in memory. Importing these modules would open the user's game inputs.
    compile(path.read_bytes(), str(path), "exec")


def catalog(package=None):
    sys.path.insert(0, str(PECO))
    from hr_data import HUNTS

    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    files = data["files"]
    ids = load_toml(ROOT / "allocations.toml")["prewater_r22"]
    require(data["revision"] == 22 and data["sha256"] == EXPECTED, "Wrong R22 manifest")
    require(
        len(files) == 577 and sum(f["replace"] for f in files.values()) == 17,
        "Unexpected file counts",
    )
    require("exefs/subsdk1" in files, "Missing shared module")
    for stage in STAGES:
        check_source(PECO / f"{stage}.py")
    for name in BIRDS:
        folder = ROOT / "monsters/3u" / name
        bird = load_toml(folder / "package.toml")
        alloc = ids[name]
        actor = bird["code"]
        record = alloc["record"]
        require(
            alloc["actors"] == [actor]
            and actor == f"em{record & 255:03}_{record >> 8:02}",
            f"Actor mismatch for {name}",
        )
        check_source(folder / "module" / f"{actor}.py")
        require(f"romfs/nativeNX/arc/enemy/{actor}.arc" in files, f"Missing {actor}")
        png = (ROOT / bird["portrait"]).read_bytes()
        require(
            hashlib.sha256(png).hexdigest() == bird["portrait_sha256"],
            f"Icon mismatch for {name}",
        )
        for size in ("sd", "hd"):
            tex = f"romfs/nativeNX/mhgu_de/{bird['texture']}_{size}.tex"
            require(tex in files, f"Missing {tex}")
        habitat = bird["requires"][0]
        stage = ROOT / "maps/3u" / habitat
        region = load_toml(stage / "package.toml")
        for rel in region.get("r22", region)["route_sources"]:
            check_source(stage / rel)
        target = next(h for h in HUNTS if h.name == bird["title"])
        require(
            alloc["quests"] == [target.base, *target.ids], f"Quest mismatch for {name}"
        )
        if package in (None, name, habitat):
            print(
                f"{bird['title']} · {actor} · icon {alloc['ui_icon']} · "
                f"G1 {target.base} {bird['g1']} · {region['title']} · {bird['roamer']}"
            )
    rooms = {f"romfs/nativeNX/arc/stage/m40d/a{i:02}.arc" for i in range(12)}
    require(
        set(data["r16"]["changed"]) == rooms <= files.keys(),
        "Sandy Plains room mismatch",
    )
    require(
        "romfs/nativeNX/loc/arc/stage/map_com/m40.arc" in files,
        "Missing Sandy Plains routes",
    )
    high = ids["high_rank"]
    quests = {q["id"]: q for q in data["quests"]}
    require(
        len(quests) == len(data["quests"]) == 24 and len(HUNTS) == 12,
        "Wrong quest count",
    )
    for board in ("village", "hub"):
        require(
            high[board] == [getattr(hunt, board) for hunt in HUNTS],
            f"Wrong {board} slots",
        )
    for hunt in HUNTS:
        for qid in hunt.ids:
            q = quests[qid]
            require(
                (q["monster"], q["base"]) == (hunt.name, hunt.base),
                f"Wrong target {qid}",
            )
    for qid in [*quests, *(ids[name]["quests"][0] for name in BIRDS)]:
        prefix = "romfs/nativeNX/"
        for part in (
            f"loc/arc/quest/q{qid:07}.arc",
            f"loc/quest/questData/questData_{qid:07}.ext",
            f"loc/quest/questLink/questLink_{qid:07}.qdl",
            *(
                f"{lang}/quest/questData/questData_{qid:07}_{lang}.gmd"
                for lang in ("eng", "fre", "ger", "ita", "spa", "chS", "chT")
            ),
        ):
            require(prefix + part in files, f"Missing {part}")
    lo, hi = high["armor_series"]
    require(
        [a["id"] for a in data["gear"]["armor"]] == list(range(lo, hi + 1)),
        "Armor ID mismatch",
    )
    lo, hi = high["new_items"]
    require(
        set(range(lo, hi + 1)) <= set(map(int, data["gear"]["items"])),
        "Item ID mismatch",
    )
    print(
        "R22 catalog verified · 12 Sandy Plains rooms · 24 High Rank quests · 24 armor series"
    )
    return data


def verify(path, manifest):
    with path.open("rb") as source:
        digest = hashlib.file_digest(source, "sha256").hexdigest()
    require(digest == manifest["sha256"], f"Wrong complete ZIP, SHA-256 {digest}")
    files = manifest["files"]
    with ZipFile(path) as archive:
        require(
            len(archive.infolist()) == len(files)
            and set(archive.namelist()) == files.keys(),
            "Duplicate, missing or unexpected ZIP entry",
        )
        for name, info in files.items():
            require(
                archive.getinfo(name).file_size == info["size"],
                f"Size mismatch for {name}",
            )
            with archive.open(name) as src:
                require(
                    hashlib.file_digest(src, "sha256").hexdigest() == info["sha256"],
                    f"Digest mismatch for {name}",
                )
    print(f"Verified {len(files)} files · SHA-256 {digest}")


def run(stage, *args):
    print(f"Running {stage}", flush=True)
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", PECO_SOURCE=str(ROOT))
    subprocess.run(
        [sys.executable, "-u", PECO / f"{stage}.py", *args],
        check=True,
        env=env,
        cwd=ROOT,
    )


def main(argv=None, package=None):
    ap = argparse.ArgumentParser(description=__doc__)
    subs = ap.add_subparsers(dest="action", required=True)
    subs.add_parser(
        "catalog", aliases=["check"], help="validate package sources without game files"
    )
    subs.add_parser("quests", help="list High Rank hunts by board")
    subs.add_parser(
        "build", help="build all stages on a clean V3 base and verify the result"
    )
    verify_cmd = subs.add_parser("verify", help="verify a complete R22 patch ZIP")
    verify_cmd.add_argument("zip", type=Path, nargs="?", default=PATCH)
    tests = subs.add_parser(
        "test", help="test the locally built overlay using MHGU 1.4"
    )
    tests.add_argument("main", type=Path, help="path to extracted exefs/main")
    opts = ap.parse_args(argv)
    try:
        manifest = catalog(package)
        if opts.action == "quests":
            for q in sorted(
                manifest["quests"], key=lambda q: (q["id"] >= 10000, q["star"], q["id"])
            ):
                board = "Hub" if q["id"] >= 10000 else "Village"
                print(
                    f"{board} {q['star']}★ · {q['id']} · {q['title']} · {q['monster']}"
                )
        elif opts.action == "verify":
            verify(opts.zip, manifest)
        elif opts.action in {"build", "test"}:
            require(__debug__, "Enable Python assertions before building or testing")
            if opts.action == "build":
                for stage in STAGES:
                    run(stage)
            verify(PATCH, manifest)
            run("export_icons", PATCH, "--check")
            if opts.action == "test":
                for suite in ("test_r16", "test_r19", "test_armor_r22"):
                    run(suite, opts.main.resolve())
    except (
        ValueError,
        OSError,
        KeyError,
        BadZipFile,
        subprocess.CalledProcessError,
    ) as err:
        ap.error(str(err))
    return 0


if __name__ == "__main__":
    sys.exit(main())
