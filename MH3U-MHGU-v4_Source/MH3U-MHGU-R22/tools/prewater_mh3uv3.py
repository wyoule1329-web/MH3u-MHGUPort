"""Read-only checks for the MH3uV3 distribution and the V3 source archive."""
import argparse
from hashlib import file_digest, sha256
import json
from pathlib import Path, PurePosixPath
import re
import sys
import tomllib
from zipfile import BadZipFile, ZipFile

import paths

ROOT = Path(__file__).resolve().parents[1]
KITS = ROOT / "tools/prewater_src/mh3uv3"
CATALOG = KITS / "release.json"

# The small monster uses a documentation portrait and shares the hatch quest.
MONSTERS = {
    "gigginox": ("Gigginox", "em003_12", 11162,
        "cdc421ea752c10bac6933a99e98123269daadc367a1f3086561fc6a9729bfbff"),
    "giggi": ("Giggi", "ems044_12", None,
        "0c4ce789f614f8e26cfdb2905c903632a01bce6602d0460c93955deab076b113"),
    "baleful_gigginox": ("Baleful Gigginox", "em003_13", 11163,
        "018fc062cd55eeb3ecf20ef263ac5bfda6541b8cb7741d5fcf955315dcaff1f3"),
}


def require(condition, message):
    if not condition:
        raise ValueError(message)



def monster_files(key):
    """Files that identify this actor and the shared runtime in the V3 update."""
    _, code, quest, _ = MONSTERS[key]
    files = ["exefs/subsdk1", f"romfs/nativeNX/arc/enemy/{code}.arc"]
    if quest:
        files.extend(f"romfs/nativeNX/mhgu_de/micon_{scale}.tex" for scale in ("hd", "sd"))
    else:
        quest = 11162  # The remaining six placements are selected in the runtime.
    files.append(f"romfs/nativeNX/loc/arc/quest/q{quest:07}.arc")
    if key == "gigginox":
        files.append("romfs/nativeNX/arc/enemy/ems044_12.arc")
    return files


def check_monsters(changes):
    from prewater_mh3uv3_em import sources
    sources()
    with (ROOT / "allocations.toml").open("rb") as stream:
        registry = tomllib.load(stream)["prewater_mh3uv3"]
    require(registry.keys() == MONSTERS.keys(), "Wrong V3 monster list")
    for key, (title, code, quest, checksum) in MONSTERS.items():
        spec = paths.package_toml(key)
        folder = ROOT / "monsters/3u" / key
        portrait = ".github/icons/" + title.replace(" ", "_") + ".png"
        expected = dict(name=key, title=title, game="3u", kind="monster", code=code,
                        overlay="mh3uv3", profile="prewater", requires_core="6.0.1",
                        requires=["tundra"], portrait=portrait)
        require(expected.items() <= spec.items(), f"Wrong package metadata for {title}")
        row = registry[key]
        require(row["kind"] == "monster" and row["actors"] == [code] and
                row["quests"] == ([quest] if quest else []), f"Wrong assignment for {title}")
        require((folder / "build.py").is_file() and (folder / "notes/README.md").is_file(),
                f"Incomplete package for {title}")
        require(sha256((ROOT / portrait).read_bytes()).hexdigest() == checksum,
                f"Wrong portrait for {title}")
        for name in monster_files(key):
            require(name in changes, f"Missing {title} release record for {name}")
    require(registry["giggi"]["spawn_quests"] == [11156, 11157, 11158, 11162, 11198, 11297, 11298],
            "Wrong Tundra placements for Giggi")


def catalog():
    info = json.loads(CATALOG.read_text(encoding="utf-8"))
    versions = [(name, n) for name, lo, hi in (
        ("gigginox", 1, 20), ("baleful", 1, 6), ("gear", 7, 10),
        ("palico", 11, 11), ("tundra", 12, 17), ("hunts", 18, 18))
        for n in range(lo, hi + 1)]
    expected = [f"{name}/v{n:02d}" for name, n in versions]
    require(info["sources"] == expected, "Incomplete source list")
    for stage in expected:
        folder = KITS / stage
        require((folder / "README.md").is_file() and any(folder.glob("*.py")),
                f"Missing source or guide for {stage}")
    changes = info["changes"]
    require(len(changes) == 197 and info["entries"] == 5682, "Incorrect V3 inventory")
    for name, (source, length, sha) in changes.items():
        path = PurePosixPath(name)
        require(path.parts and path.parts[0] in ("romfs", "exefs") and str(path) == name
                and ".." not in path.parts and "\\" not in name and ":" not in name,
                f"Unexpected install path {name}")
        require(source in expected and length > 0 and re.fullmatch("[0-9a-f]{64}", sha),
                f"Invalid release record for {name}")
    require(changes["exefs/subsdk1"][0] == "hunts/v18", "Expected the Hunts v18 runtime")
    require(re.fullmatch("[0-9a-f]{64}", info["sha256"]), "Invalid ZIP checksum")
    check_monsters(changes)
    for page in (ROOT / "README.md", ROOT / "notes/mh3uv3.md"):
        require(info["download"] in page.read_text(encoding="utf-8"), f"Stale download in {page}")
    print(f'V3 catalog verified. {len(expected)} source stages, {len(MONSTERS)} Tundra packages and {len(changes)} update files.')
    return info


def verify_file(path, length, digest):
    require(path.is_file(), f"Missing file {path}")
    require(path.stat().st_size == length, f"Size mismatch for {path}")
    with path.open("rb") as stream:
        require(file_digest(stream, "sha256").hexdigest() == digest, f"SHA-256 mismatch for {path}")


def archive(path, info):
    verify_file(path, info["size"], info["sha256"])
    with ZipFile(path) as z:
        files = [f for f in z.infolist() if not f.is_dir()]
        prefix = info["folder"] + "/"
        names = {f.filename for f in files}
        require(len(files) == len(names) == info["entries"], "Incorrect V3 file count")
        require(all(n.startswith(prefix) for n in names), "Unexpected mod folder")
        for name, (_, length, _) in info["changes"].items():
            require(prefix + name in names and z.getinfo(prefix + name).file_size == length,
                    f"Incorrect archive entry {name}")
    print(f'Verified full V3 ZIP. Extract the folder named {info["folder"]}.')


def installed(folder, info):
    folder = folder.resolve(strict=True)
    for name, (_, length, sha) in info["changes"].items():
        target = (folder / name).resolve()
        require(target.is_relative_to(folder), f"Outside installation folder {name}")
        verify_file(target, length, sha)
    print(f'Verified {len(info["changes"])} update files. This check excludes unchanged base files.')


def package_main(key, args=None):
    """Expose the same read-only checks from each V3 monster directory."""
    args = sys.argv[1:] if args is None else args
    if args[:1] == ["em"]:
        from prewater_mh3uv3_em import package_step
        return package_step(key, args[1:])
    if args == ["--list"]:
        print("em            Compile and verify this actor’s V3 ARM sections")
        print("catalog       Verify monster packages, portraits and release records")
        print("check FOLDER  Verify this monster’s files in an extracted V3 installation")
        return 0
    return main(args or ["catalog"], monster=key)


def main(args=None, *, monster=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("catalog", help="check the source index without game files")
    if monster is None:
        sub.add_parser("zip", help="verify the complete V3 download").add_argument("path", type=Path)
    sub.add_parser("check", help="verify the V3 changes in an extracted mod folder").add_argument("path", type=Path)
    options = parser.parse_args(args)
    try:
        info = catalog()
        if monster:
            title, code, _, _ = MONSTERS[monster]
            print(f"{title} ({code})")
            info = {**info, "changes": {n: info["changes"][n] for n in monster_files(monster)}}
        if options.action == "zip":
            archive(options.path, info)
        elif options.action == "check":
            installed(options.path, info)
    except (BadZipFile, ValueError, OSError, KeyError, TypeError) as exc:
        print(f"Verification failed. {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
