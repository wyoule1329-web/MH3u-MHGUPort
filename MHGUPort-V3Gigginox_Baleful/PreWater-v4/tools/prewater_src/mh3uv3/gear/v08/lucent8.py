"""Build the single-file v7 to v8 overlay. Requires only Python 3 and the user's v7."""
from hashlib import sha256
from pathlib import Path
import struct
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import zlib

TARGET = "romfs/nativeNX/arc/player/com/m/569/helm.arc"
OUTPUT = "Lucent-Lambent-Casque-v7-to-v8.zip"
V7_HASH = "ad04e1d5be2e408eda8524db3810d27d3aae3ec7363eb27a8bce71d9d88b6940"
DIRECTORY = struct.Struct("<64s4I")
XFS = 0x66C89ED2
# MHGU male open-headgear profile 091, also used by PreWater 194 and 299.
# Each word is mDispFlag0 for one hairstyle. Keep all face masks from v7.
MASKS = (
    0xffff, 0xfff7, 0xffff, 0xffff, 0xffd7, 0xfff7, 0xfffb, 0xffff,
    0xfff7, 0xffdf, 0xffff, 0xfff7, 0xfff7, 0xffff, 0xfff7, 0xfff7,
    0xffff, 0xfff7, 0xffd7, 0xfff7, 0xfffb, 0xffff, 0xffff, 0xfff7,
    0xffff, 0xfff7, 0xffff, 0xffff, 0xfff7, 0xfdf7, 0xffff, 0xffff,
)

def load(path):
    path = Path(path)
    if path.is_dir():
        return (path / TARGET).read_bytes()
    with ZipFile(path) as archive:
        return archive.read(TARGET)

def rewrite(data):
    if sha256(data).hexdigest() != V7_HASH:
        raise ValueError("Expected the unmodified v7 male Lambent Casque archive.")
    magic, version, count = struct.unpack_from("<4sHH", data)
    assert (magic, version, count) == (b"ARC\x00", 17, 6)
    # The hairstyle table is the last resource, so we never move or recompress
    # the model, the materials or any texture.
    entry = 12 + (count - 1) * DIRECTORY.size
    name, kind, size, flags, offset = DIRECTORY.unpack_from(data, entry)
    assert name.rstrip(b"\x00") == rb"player\mod\m\pl569\m_helm569"
    assert kind == XFS and offset + size == len(data)
    xfs = bytearray(zlib.decompress(data[offset:]))
    assert len(xfs) == (flags & 0x1fffffff) == 1097
    assert b"mDispFlag0\x00mDispFlag1\x00" in xfs
    assert struct.unpack_from("<I", xfs, 453)[0] == len(MASKS) == 32
    for i, mask in enumerate(MASKS):
        start = 469 + i * 20
        assert struct.unpack_from("<IHIH", xfs, start - 4) == (1, 0xfc00, 1, 0xffff)
        struct.pack_into("<H", xfs, start, mask)
    body = zlib.compress(xfs, 9)
    result = bytearray(data[:offset])
    struct.pack_into("<I", result, entry + 68, len(body))
    return bytes(result) + body

def resources(data):
    count = struct.unpack_from("<H", data, 6)[0]
    result = {}
    for i in range(count):
        k, t, length, flags, offset = DIRECTORY.unpack_from(data, 12+i*80)
        assert (k, t) not in result
        item = zlib.decompress(data[offset:offset+length])
        assert len(item) == (flags & 0x1fffffff)
        result[k, t] = item
    return result

def verify(before, output):
    with ZipFile(output) as z:
        assert z.namelist() == [TARGET] and z.testzip() is None
        after = z.read(TARGET)
    old, new = resources(before), resources(after)
    assert old.keys() == new.keys()
    changed = [k for k in old if old[k] != new[k]]
    assert len(changed) == 1 and changed[0][1] == XFS
    a, b = old[changed[0]], new[changed[0]]
    allowed = {469+20*i+j for i in range(32) for j in (0, 1)}
    assert {i for i,(x,y) in enumerate(zip(a,b)) if x!=y} <= allowed
    for i, desired in enumerate(MASKS):
        hair, face = struct.unpack_from("<H4xH", b, 469+20*i)
        assert hair == desired and hair & 1 and face == 0xffff
    print("PASS  One replacement file in the patch. ZIP integrity and ARC directory verified.")
    print("PASS  All 32 hair masks updated. All 32 face masks and all other XFS fields preserved.")
    print("PASS  Three textures, the model and the material file match v7 exactly.")
    print("PASS  No other armor, weapon, inventory, quest or executable files included.")
    print("SHA256", sha256(output.read_bytes()).hexdigest(), output.name)

def make(path):
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled.")
    original = load(path)
    result = rewrite(original)
    folder = Path("dist")
    folder.mkdir(exist_ok=True)
    out = folder / OUTPUT
    info = ZipInfo(TARGET, (2026,12,28,0,0,0))
    info.external_attr = 0o100644 << 16
    with ZipFile(out, "w") as z:
        z.writestr(info, result, compress_type=ZIP_DEFLATED, compresslevel=9)
    verify(original, out)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("python lucent8.py /path/to/Lucent-and-Glacial-v6-to-v7.zip")
    make(sys.argv[1])
