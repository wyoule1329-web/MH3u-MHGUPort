"""Build the two Jhen sieges against the Ashen v4 import, keeping that import intact."""
import argparse
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
from zipfile import BadZipFile, ZipFile

import paths
import prewater as pw
from prewater import ROOT, require, digest, checked_path
from prewater_src.jhen_g4 import updates

SOURCE = ROOT / "tools/prewater_src/jhen_g4"
OUT = pw.DUMP / "jhen-v6"
DEST = pw.RELEASE.parent / "prewater-jhen-v6"
PREFIX = "romfs/nativeNX/"
NIGHT = "great_desert_night"
NIGHT_DIR = ROOT / "maps/3u" / NIGHT
NIGHT_SOURCE = NIGHT_DIR / "tools/build_great_desert_night.py"
NIGHT_PATH = PREFIX + "arc/stage/m43d/"
NIGHT_FILES = ("a00.arc", "a01.arc", "a02.arc", "m43d.arc")
ART = {
    "jhen_mohran": ("Jhen_Mohran.png", "ec9b64efa7fe86bacf85849a7403aea67eb8b9c019de9f2f3877f5e8325a64bc"),
    "hallowed_jhen_mohran": ("Hallowed_Jhen_Mohran.png", "c7ce3f7d685c70d63afc0d0c632f7ec59924260419b53ec2f16c1d45e53172ec"),
    NIGHT: ("Great_Desert_Night.png", "67c92dfa97db01c41cbf27754f32e58d52b5edad72604798ea85ede701f61cb0"),
}
MONSTERS = {"jhen_mohran": (11160, "em092_12", 166, 0xc5c, 216, 216),
            "hallowed_jhen_mohran": (11161, "em092_13", 167, 0xd5c, 245, 197)}
LANGUAGES = ("eng", "fre", "ger", "spa", "ita", "chT", "chS")


def catalog():
    """Layer the delta onto the immutable v4 catalog without registering stock actors."""
    lock, base = pw.tables()
    manifest = updates.check()
    with (ROOT / "allocations.toml").open("rb") as stream:
        tree = tomllib.load(stream)
    reg = tree["prewater_jhen"]
    require(set(reg) == {*MONSTERS, NIGHT}, "Wrong Jhen package set")
    owners = {}
    def claim(owner, name):
        path = PREFIX + name
        require(path not in base and path not in owners, f"Already allocated: {path}")
        owners[path] = owner

    for key, row in reg.items():
        spec = paths.package_toml(key)
        kind = "map" if key == NIGHT else "monster"
        required = [NIGHT] if key == "hallowed_jhen_mohran" else []
        require(spec["name"] == key and spec["profile"] == "prewater" and
                spec["game"] == "3u" and spec["overlay"] == "jhen" and
                spec["requires_core"] == lock["base"] and spec["requires"] == required and
                spec["kind"] == kind == row["kind"], f"Wrong package metadata for {key}")
        filename, checksum = ART[key]
        image = (NIGHT_DIR / "notes" / filename).relative_to(ROOT).as_posix() if key == NIGHT else ".github/icons/" + filename
        require(spec.get("preview" if key == NIGHT else "portrait") == image and
                (ROOT / image).is_file() and digest(ROOT / image) == checksum,
                f"Missing or changed V6 artwork: {image}")
        if key == NIGHT:
            require(row["stages"] == [43] and spec["folder"] == 43 and
                    spec["day_folder"] == 33 and spec["quest"] == MONSTERS["hallowed_jhen_mohran"][0]
                    and spec["archives"] == list(NIGHT_FILES), "Wrong night stage")
            require(NIGHT_SOURCE.is_file(), f"Missing Great Desert Night builder: {NIGHT_SOURCE}")
            for arc in NIGHT_FILES:
                claim(key, f"arc/stage/m43d/{arc}")
            continue
        q, actor, notes, record, icon, cell = MONSTERS[key]
        require((ROOT / "monsters/3u" / key / "module" / (actor + ".c")).is_file(),
                f"Missing V3 siege module for {key}")
        require(row["quests"] == [q] and row["actors"] == [actor] and spec["code"] == actor
                and row["notes_entry"] == notes and row["record"] == record
                and row["ui_icon"] == icon and row["atlas_cell"] == cell
                and row["host_quest"] == 11150, f"Wrong quest or record for {key}")
        offset = q - 11160
        require(row["series"] == [1412+2*offset, 1413+2*offset] and
                row["armor"] == [559+2*offset, 560+2*offset] and
                row["items"] == ([3300, 3303] if offset else [3292, 3299]),
                f"Unexpected gear or item IDs for {key}")
        claim(key, f"arc/enemy/{actor}.arc")
        claim(key, f"loc/arc/quest/q{q:07}.arc")
        claim(key, f"loc/quest/questData/questData_{q:07}.ext")
        claim(key, f"loc/quest/questLink/questLink_{q:07}.qdl")
        for language in LANGUAGES:
            claim(key, f"{language}/quest/questData/questData_{q:07}_{language}.gmd")
        for model in row["weapons"]:
            claim(key, f"arc/weapon/{model}.arc")
        for slot in row["armor"]:
            for gender in "mf":
                for part in ("helm", "body", "arm", "wst", "leg"):
                    claim(key, f"arc/player/com/{gender}/{slot:03}/{part}.arc")

    require(len(owners) == 75 and owners.keys() == {n for n, r in manifest.items() if r["before"] is None},
            "V6 additions differ from allocations.toml")
    for path, row in manifest.items():
        pw.safe_name(path)
        if path in base:
            owner, _, _, checksum = base[path]
            require(checksum == row["before"], f"Wrong input digest for {path}")
            owners[path] = owner
    require(len(owners) == len(manifest) == 84, "Missing shared overrides")
    require(base[PREFIX+"loc/arc/quest/q0011150.arc"][0] == "dahren_mohran", "Missing Dah'ren")
    deps = {n: v[3] for n, v in base.items() if n.startswith(PREFIX+"mhgu_de/") and n.endswith(".bin")}
    require(deps == json.loads(updates.DEPENDENCIES.read_text(encoding="utf-8")), "Base table mismatch")
    require(len(set(base) | owners.keys()) == 5588, "Unexpected merged path count")
    print("PreWater v4 + Jhen G4 V6: 5,588 files, 51 quest bundles. 75 additions, 9 shared changes.")
    print("11160  Jhen Mohran           Great Desert (day, m33d)    Jhen_Mohran.png")
    print("11161  Hallowed Jhen Mohran  Great Desert (night, m43d)  Hallowed_Jhen_Mohran.png")
    print("Great Desert Night in maps/3u/great_desert_night  |  " + ", ".join(NIGHT_FILES))
    return lock, base, manifest, owners


def verify(folder, manifest):
    checked_path(folder)
    names = {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}
    require(names == set(manifest), f"Missing or unexpected files in {folder}. Run the Jhen build or import.")
    for name, row in manifest.items():
        require(digest(checked_path(folder / name)) == row["after"], f"Changed V6 file: {name}")
    print(f"Verified {len(manifest)} file(s) against the overlay manifest.")


def restore(archive, dest, manifest):
    # Import only known data paths. Never execute scripts from an input archive.
    with ZipFile(archive) as z:
        names = [i.filename for i in z.infolist() if not i.is_dir()]
        expected = {"Patch/" + n for n in manifest}
        require(len(set(names)) == len(names) and expected == {n for n in names if n.startswith("Patch/")},
                "Expected the cumulative Jhen G4 V6 update ZIP")
        for name in manifest:
            info = z.getinfo("Patch/" + name)
            require(info.file_size <= 64 * 1024**2, f"Unexpected size for {name}")
            path = dest / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with z.open(info) as src, path.open("xb") as dst:
                shutil.copyfileobj(src, dst)


def generate(args, lock, work):
    base = pw.source_path(args.source)
    require(base.is_file() and digest(base) == lock["sha256"], "Expected the original PreWater v4 ZIP")
    rom = args.romfs.expanduser().resolve(strict=True)
    wua = args.wua.expanduser().resolve(strict=True)
    require(rom.is_file() and wua.is_file(), "Supply the MHGU RomFS ZIP and MH3U Wii U WUA")
    env = dict(os.environ, JHEN_V4=str(base), JHEN_ROM=str(rom), JHEN_WUA=str(wua),
               PYTHONUTF8="1", PYTHONOPTIMIZE="0")
    # Some original V6 tests read sibling Python sources and use CWD-relative table paths.
    for source in [*SOURCE.glob("*.py"), *SOURCE.glob("ref/*.py"), SOURCE / "expected.json"]:
        path = work / source.relative_to(SOURCE)
        path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, path)
    shutil.copyfile(NIGHT_SOURCE, work / NIGHT_SOURCE.name)
    subprocess.run([sys.executable, "-u", "build.py"], cwd=work, env=env, check=True)


def export_map(patch, manifest, package=NIGHT_DIR):
    """Mirror the verified stage into its map package, preserving local edits."""
    folder = checked_path(package / NIGHT_PATH)
    files = [(checked_path(patch / NIGHT_PATH / name), checked_path(folder / name),
              manifest[NIGHT_PATH + name]["after"]) for name in NIGHT_FILES]
    for src, dst, checksum in files:
        require(src.is_file() and digest(src) == checksum, f"Missing or changed stage archive: {src}")
        if dst.exists():
            require(dst.is_file() and digest(dst) == checksum, f"Preserving modified stage archive: {dst}")
    folder.mkdir(parents=True, exist_ok=True)
    for src, dst, checksum in files:
        if not dst.exists():
            with src.open("rb") as source, dst.open("xb") as dest:
                shutil.copyfileobj(source, dest)
            require(digest(dst) == checksum, f"Stage copy failed: {dst}")
    print(f"Great Desert Night: verified all four stage archives in {folder}")


def create(args, lock, manifest):
    checked_path(OUT)
    require(not OUT.exists(), f"Preserving existing output. Check it or move {OUT} aside first.")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=OUT.parent) as tmp:
        work = Path(tmp)
        if args.action == "import":
            restore(args.archive, work / "Patch", manifest)
        else:
            generate(args, lock, work)
        verify(work / "Patch", manifest)
        export_map(work / "Patch", manifest)
        OUT.mkdir()
        (work / "Patch").rename(OUT / "Patch")
    print("Overlay:", OUT / "Patch")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    sub.add_parser("catalog", help="check both registries, the V6 manifest and all 51 quest bundles")
    build = sub.add_parser("build", help="rebuild and test the overlay from the three local archives")
    build.add_argument("source", nargs="?", help="original PreWater v4 ZIP or configured v4 input")
    build.add_argument("--romfs", type=Path, required=True, help="MHGU RomFS ZIP")
    build.add_argument("--wua", type=Path, required=True, help="MH3U Wii U WUA")
    sub.add_parser("import", help="restore a previously built V6 overlay").add_argument("archive", type=Path)
    sub.add_parser("check", help="verify the 84 local V6 files")
    sub.add_parser("export-map", help="restore missing map package files from a local V6 overlay")
    pkg = sub.add_parser("package", help="make updates, or a full mod from the verified v4 import")
    pkg.add_argument("output", nargs="?", type=Path, default=DEST)
    pkg.add_argument("--full", action="store_true", help="make a complete mod from the imported v4 tree")
    pkg.add_argument("--split", action="store_true", help="make a complete mod in parts under 2 GiB")
    args = parser.parse_args(argv)
    try:
        lock, base, manifest, owners = catalog()
        if args.action in ("build", "import"):
            create(args, lock, manifest)
        if args.action in ("check", "package"):
            verify(OUT / "Patch", manifest)
        if args.action == "export-map":
            export_map(OUT / "Patch", manifest)
        if args.action == "package":
            if args.full or args.split:
                pw.check(base)
                merged = base.copy()
                for name, row in manifest.items():
                    path = OUT / "Patch" / name
                    merged[name] = (owners[name], path, path.stat().st_size, row["after"])
                mod = dict(lock, folder="MH3uV2 - PreWater v4 Jhen Mohran G4 v6")
                pw.package(mod, merged, args.output, args.split, False, label="PreWater-v4-Jhen-G4-v6")
            else:
                updates.pack(manifest, OUT / "Patch", args.output)
    except (ValueError, OSError, KeyError, BadZipFile, subprocess.CalledProcessError) as exc:
        parser.error(str(exc))
    return 0


def package_main(name):
    if name in MONSTERS and sys.argv[1:2] == ["em"]:
        from prewater_mh3uv3_em import package_step
        return package_step(name, sys.argv[2:])
    if sys.argv[1:] == ["--list"]:
        if name in MONSTERS:
            print("em\tCompile and verify this actor’s V3 ARM sections")
        print("catalog\tVerify the private-file manifest and allocations")
        print("build\tRebuild both siege packages and the night stage from local inputs")
        print("import\tRestore the shared V6 overlay ZIP")
        print("check\tCheck every shared resource and both quest bundles")
        print("export-map\tRestore Great Desert Night in the local map package")
        print("package\tExport the verified update or complete mod")
        return 0
    require(name in {*MONSTERS, NIGHT}, "Unknown package")
    return main(sys.argv[1:] or ["check"])


if __name__ == "__main__":
    raise SystemExit(main())
