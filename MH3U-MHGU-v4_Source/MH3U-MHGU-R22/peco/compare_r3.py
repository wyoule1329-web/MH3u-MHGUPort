"""Stream all three install paths and compare their actual files in memory."""

from pathlib import Path
import zipfile, os
from merge import digest, BASE


def files(z, top):
    return {
        (k.split("/", 1)[1] if top else k): (z, k)
        for k in z.namelist()
        if not k.endswith("/")
    }


def get(ref):
    return ref[0].read(ref[1])


def verify():
    root = Path(__file__).resolve().parent.parent
    out = root / "out"
    v3 = Path(
        os.environ.get(
            "PECO_BUILD", root / "sources/MHGU Definitive Edition-MH3uV3.zip"
        )
    )
    assert digest(v3) == BASE
    new = out / "Qurupeco-R3"
    with (
        zipfile.ZipFile(v3) as orig,
        zipfile.ZipFile(new / "Qurupeco-G1-R3-V3-patch.zip") as patch,
        zipfile.ZipFile(new / "Qurupeco-G1-R2-to-R3.zip") as delta,
        zipfile.ZipFile(out / "Qurupeco/MHGU-V3-Qurupeco-G1.zip") as r1,
        zipfile.ZipFile(out / "Qurupeco-R2/MHGU-V3-Qurupeco-G1-R2.zip") as r2,
    ):
        old = files(orig, True)
        full = files(patch, False)
        update = files(delta, False)
        assert (
            len(old) == 5682 and len(full) == 44 and len(old.keys() & full.keys()) == 4
        )
        merged = old | full
        a = files(r1, True)
        b = files(r2, True)
        assert len(merged) == 5722 and a.keys() == b.keys() == merged.keys()
        assert len(update) == 2 and update.keys() <= a.keys()
        a.update(update)
        b.update(update)
        for k, src in merged.items():
            data = get(src)
            assert get(a[k]) == data == get(b[k]), k
        print(
            "PASS identical 5,722-file installations from clean V3 plus cumulative patch, R1 plus update and R2 plus update"
        )


if __name__ == "__main__":
    verify()
