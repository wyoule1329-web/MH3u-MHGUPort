"""Check the V6 source distribution or package a local, verified build."""
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

SRC = Path(__file__).resolve().parent
MANIFEST = SRC / "expected.json"
DEPENDENCIES = SRC / "base-checks.json"
UPDATE = "Jhen-G4-v6-Update.zip"
FROM_V5 = "Jhen-G4-v5-to-v6.zip"
V5_DELTA = (
    "exefs/subsdk1",
    "romfs/nativeNX/arc/enemy/em092_13.arc",
    "romfs/nativeNX/arc/enemy/ems049_00.arc",
)
PAGES = {
    "hd": "d06071b8340729e25f0a07b150e96e8bd4dbc9630b391a7ab2f3cc64e1df23cc",
    "sd": "04a5f8c5d7c3ed005f4825605b72d9143b1ce538e00c0cb8123e33bcd36ccac9",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as stream:
        return sha256(stream.read()).hexdigest()


def check():
    """Run without importing the game-specific modules or opening local archives."""
    for path, reference in [
        (MANIFEST, "45aba17d483258fd3dd9434c0874ad70790d05f9c0597c4c0dcf2312f12a06b2"),
        (DEPENDENCIES, "193ed0d79e90a225b6a70879038ac62eec4f0aa370f390b568dba74413b652ca"),
    ]:
        raw = path.read_bytes().replace(b"\r\n", b"\n")
        require(sha256(raw).hexdigest() == reference, f"Unexpected V6 manifest: {path.name}")
    expected = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for size, value in PAGES.items():
        key = f"romfs/nativeNX/mhgu_de/micon_{size}.tex"
        require(expected[key]["after"] == value, f"Wrong V6 portrait page: {size}")
    require(len(expected) == 84 and set(V5_DELTA) <= expected.keys(), "Incomplete manifest")
    for name in ("build.py", "sand.py", "sandcheck.py", "verify.py", "apply_to_copy.py",
                 "ref/tools_tex.py", "ref/LICENSE", "qc.cpp"):
        require((SRC / name).is_file(), f"Missing {name}")
    sources = [*SRC.glob("*.py"), *(SRC / "ref").glob("*.py")]
    for path in sources:
        compile(path.read_bytes(), str(path), "exec")
    print(f"Checked {len(sources)} Python source files, both V6 manifests and both portrait hashes.")
    return expected


def archive(path, entries):
    """Write explicit members only and test the resulting payload."""
    with ZipFile(path, "x") as out:
        for name, source in entries:
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            out.writestr(info, source.read_bytes(), compress_type=ZIP_DEFLATED, compresslevel=6)
    with ZipFile(path) as check_zip:
        require(check_zip.namelist() == [k for k, _ in entries], "ZIP paths differ")
        for name, source in entries:
            require(check_zip.read(name) == source.read_bytes(), f"ZIP mismatch: {name}")


def pack(expected, patch, dist):
    actual = {p.relative_to(patch).as_posix() for p in patch.rglob("*") if p.is_file()}
    require(actual == set(expected), "Expected the 84-file V6 patch. Run the Jhen build or import first.")
    for name, row in expected.items():
        require(digest(patch / name) == row["after"], f"V6 byte mismatch: {name}")
    dist.mkdir(parents=True, exist_ok=True)
    paths = (UPDATE, FROM_V5, "SHA256SUMS.txt")
    require(not any((dist / p).exists() for p in paths), "Choose another output directory or move the existing updates aside.")
    with TemporaryDirectory(dir=dist) as staging:
        work = Path(staging)
        overlay = [
            ("INSTALL.md", SRC / "INSTALL.md"),
            ("apply_to_copy.py", SRC / "apply_to_copy.py"),
            ("manifest.json", MANIFEST),
            ("base-checks.json", DEPENDENCIES),
        ]
        overlay.extend(("Patch/" + k, patch / k) for k in sorted(expected))
        archive(work / UPDATE, overlay)
        archive(work / FROM_V5, [(k, patch / k) for k in V5_DELTA])
        lines = [f"{digest(work / p)}  {p}\n" for p in paths[:2]]
        (work / paths[2]).write_text("".join(lines), encoding="ascii", newline="\n")
        for name in paths:
            (work / name).rename(dist / name)
    print("Verified all 84 files. Wrote the cumulative overlay, three-file V5 update and checksums to", dist)
