"""Read back every file in the clean and R4 incremental installation paths."""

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
    r5 = base / "Qurupeco-R5"
    with ExitStack() as stack:

        def read(p, top=False):
            return files(stack.enter_context(zipfile.ZipFile(p)), top)

        orig = read(v3, True)
        a = read(base / "Qurupeco-R4/Qurupeco-G1-R4-V3-patch.zip")
        b = read(r5 / "Qurupeco-G1-R5-V3-patch.zip")
        c = read(r5 / "Qurupeco-G1-R4-to-R5.zip")
        assert len(a) == len(b) == 44 and len(c) == 2
        complete = orig | b
        upgrade = orig | a | c
        assert complete.keys() == upgrade.keys() and len(upgrade) == 5722
        for k, ref in complete.items():
            x = get(ref)
            if ref != upgrade[k]:
                assert get(upgrade[k]) == x, k
        print(
            "PASS same 5,722 effective files from clean MH3uV3 plus R5 or R4 plus the two-file update"
        )


if __name__ == "__main__":
    verify()
