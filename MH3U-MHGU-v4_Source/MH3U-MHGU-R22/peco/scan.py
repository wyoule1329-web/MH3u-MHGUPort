"""Adapter between the V3 Cafe converters and a clean V3 archive."""

from base import *
import collections as C, zlib
from ref import tools_mod as tm
from struct import unpack_from as up, pack as pk, iter_unpack as it
from pathlib import Path as P
from arcpack import read as readarc, build

os.environ.setdefault("GIGGI_WUA", str(ROOT / "work/mh3u.wua"))
import wii as w, gx

M, T, L = 0x58A15856, 0x241F5DEB, 0x2749C8A8
pe = w.cafe(w.em(3))
ku = readarc(gu("arc/enemy/em008_00.arc"))[1]


def lm(entries):
    return [(k, d) for k, t, d in entries if d[:4] in (b"\0TML", b"LMT\0")]


def clips(d, e):
    return up(e + str(up(e + "H", d, 6)[0]) + "I", d, 8)


def one(rows, t):
    return next(d for k, kind, d in rows if t == kind)


def messages(lang):
    def txt(d):
        return d[-up(">I", d, 32)[0] :].decode(errors="replace").split(chr(0))

    return {
        k.split(chr(92))[-1][:-4]: txt(d)
        for k, t, d in w.cafe("arc/ID/ID_res_" + lang + ".arc")
        if d[:4] == b"\0DMG"
    }


@lru_cache(None)
def rodata():
    raw = w.A.read(next(k for k in w.A.files if k.endswith(".rpx")))
    for j in range(up(">H", raw, 48)[0]):
        _, typ, flags, addr, p, n, *_ = up(">10I", raw, up(">I", raw, 32)[0] + 40 * j)
        if typ == 1 and addr == 0x1010A000:
            return (
                zlib.decompress(raw[p + 4 : p + n])
                if flags & 0x8000000
                else raw[p : p + n]
            )
    raise ValueError("Incorrect Cafe input")
