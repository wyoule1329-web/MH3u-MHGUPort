"""Read back every file in the clean and R10 incremental installation paths."""

from compare_r3 import files, get, Path, os, digest, BASE, zipfile
from contextlib import ExitStack


def verify():
    root = Path(__file__).resolve().parent.parent
    v3 = Path(
        os.environ.get(
            "PECO_BUILD", root / "sources/MHGU Definitive Edition-MH3uV3.zip"
        )
    )
    assert digest(v3) == BASE
    base = root / "out"
    r10 = base / "Qurupeco-R10"
    with ExitStack() as stack:

        def read(p, top=False):
            return files(stack.enter_context(zipfile.ZipFile(p)), top)

        orig = read(v3, True)
        a = read(base / "Qurupeco-R9/Qurupeco-G1-R9-V3-patch.zip")
        b = read(r10 / "Qurupeco-G1-R10-V3-patch.zip")
        c = read(r10 / "Qurupeco-G1-R9-to-R10.zip")
        assert len(a) == 45 and len(b) == 45 and len(c) == 1
        complete = orig | b
        upgrade = orig | a | c
        assert complete.keys() == upgrade.keys() and len(upgrade) == 5722
        for k, ref in complete.items():
            x = get(ref)
            if ref != upgrade[k]:
                assert get(upgrade[k]) == x, k
        print(
            "PASS same 5,722 effective files from clean MH3uV3 plus R10 or R9 plus the one-file update"
        )


if __name__ == "__main__":
    verify()
