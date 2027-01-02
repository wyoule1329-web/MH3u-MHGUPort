"""Read back every file in the clean and R8 incremental installation paths."""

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
    r8 = base / "Qurupeco-R8"
    with ExitStack() as stack:

        def read(p, top=False):
            return files(stack.enter_context(zipfile.ZipFile(p)), top)

        orig = read(v3, True)
        a = read(base / "Qurupeco-R7/Qurupeco-G1-R7-V3-patch.zip")
        b = read(r8 / "Qurupeco-G1-R8-V3-patch.zip")
        c = read(r8 / "Qurupeco-G1-R7-to-R8.zip")
        assert len(a) == len(b) == 44 and len(c) == 5
        complete = orig | b
        upgrade = orig | a | c
        assert complete.keys() == upgrade.keys() and len(upgrade) == 5722
        for k, ref in complete.items():
            x = get(ref)
            if ref != upgrade[k]:
                assert get(upgrade[k]) == x, k
        print(
            "PASS same 5,722 effective files from clean MH3uV3 plus R8 or R7 plus the five-file update"
        )


if __name__ == "__main__":
    verify()
