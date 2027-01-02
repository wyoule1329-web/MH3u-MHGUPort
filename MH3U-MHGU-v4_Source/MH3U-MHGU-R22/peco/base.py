"""Local V3 add-on. Keep all source archives immutable. Requires Python 3.11+."""

import csv, hashlib, os, sys, struct, zipfile
from pathlib import Path
from struct import pack as P, pack_into as put, unpack_from as read
from functools import lru_cache

if not __debug__:
    raise SystemExit("Run with assertions enabled")
Q = 11165
HOST = 8
ID = 0xC08
ICON = 248
NAME = 303
NOTE = 268
SCALE, FEATHER, BEAK, FLINT, SAC, SCRAP = range(3316, 3322)
ROOT = Path(__file__).resolve().parent.parent
SOURCES = ROOT / "sources"
V3 = Path(os.environ.get("PECO_SOURCE", ROOT)).resolve()
STAGE = V3 / "tools/prewater_src/mh3uv3"
sys.path[1:1] = [str(STAGE / "baleful/v01"), str(V3 / "tools")]
import arcpack, catalog, serialize, emc

sys.path.insert(1, str(STAGE / "gigginox/v01"))
sys.path.insert(0, str(ROOT / "peco"))
from ref import tools_tex as tex
from gulib.gmd import gmd_strings


def sha(b):
    return hashlib.sha256(b).hexdigest()


def archive(f, expected):
    with f.open("rb") as s:
        assert hashlib.file_digest(s, "sha256").hexdigest() == expected, f
    return zipfile.ZipFile(f)


ZIP = archive(
    Path(os.environ.get("PECO_BUILD", SOURCES / "MHGU Definitive Edition-MH3uV3.zip")),
    "f7a23498a5f3c1a5901e829824263ebda86265febd231bd1984584d82f8089d1",
)
PRE = ZIP.namelist()[0]
NX = "romfs/nativeNX/"
files = {i.filename[len(PRE) :] for i in ZIP.infolist() if not i.is_dir()}
assert len(files) == 5682


def prior(p):
    return ZIP.read(PRE + p)


def mod(p):
    return prior(NX + p)


ROM = Path(os.environ.get("PECO_ROMFS", SOURCES / "romfs.zip"))
if ROM.is_file():
    rz = zipfile.ZipFile(ROM)
    stock = {i.filename for i in rz.infolist() if not i.is_dir()}

    def gu(p):
        return rz.read(NX + p)
else:
    if not (ROM / "nativeNX").is_dir():
        raise FileNotFoundError(
            "Set PECO_ROMFS to the GU romfs.zip or a directory containing nativeNX"
        )
    if (SOURCES / "romfs.csv").exists():
        with (SOURCES / "romfs.csv").open() as s:
            stock = {r["path"] for r in csv.DictReader(s)}
    else:
        stock = {
            "romfs/" + p.relative_to(ROM).as_posix()
            for p in (ROM / "nativeNX").rglob("*")
            if p.is_file()
        }

    def gu(p):
        return (ROM / "nativeNX" / p).read_bytes()


@lru_cache(None)
def table(p):
    return {k.split("\\")[-1]: d for k, t, d in arcpack.read(gu(p))[1]}


def ext(q):
    return f"loc/quest/questData/questData_{q:07}.ext"


def quest(q):
    return f"loc/arc/quest/q{q:07}.arc"


def arc(rows):
    b = arcpack.build(rows, 6)
    assert arcpack.read(b) == (17, rows)
    return b


def old_tables():
    for p in sorted(files):
        if p.startswith(NX + "mhgu_de/") and p.endswith(".bin"):
            yield from catalog.tables(prior(p))


OUT = ROOT / "out"


def writezip(path, parts):
    path.parent.mkdir(exist_ok=True, parents=True)
    with zipfile.ZipFile(path, "w") as z:
        for k, v in sorted(parts.items()):
            assert ".." not in Path(k).parts and not Path(k).is_absolute()
            z.writestr(
                zipfile.ZipInfo(k, (2026, 1, 1, 0, 0, 0)),
                v,
                compress_type=zipfile.ZIP_DEFLATED,
                compresslevel=6,
            )
    with zipfile.ZipFile(path) as z:
        assert z.testzip() is None and all(z.read(k) == v for k, v in parts.items())
