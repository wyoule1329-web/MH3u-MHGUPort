"""Read back every file in the clean and R9 incremental installation paths."""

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
    r9 = base / "Qurupeco-R9"
    with ExitStack() as stack:

        def read(p, top=False):
            return files(stack.enter_context(zipfile.ZipFile(p)), top)

        orig = read(v3, True)
        a = read(base / "Qurupeco-R8/Qurupeco-G1-R8-V3-patch.zip")
        b = read(r9 / "Qurupeco-G1-R9-V3-patch.zip")
        c = read(r9 / "Qurupeco-G1-R8-to-R9.zip")
        assert len(a) == 44 and len(b) == 45 and len(c) == 4
        complete = orig | b
        upgrade = orig | a | c
        assert complete.keys() == upgrade.keys() and len(upgrade) == 5722
        for k, ref in complete.items():
            x = get(ref)
            if ref != upgrade[k]:
                assert get(upgrade[k]) == x, k
        print(
            "PASS same 5,722 effective files from clean MH3uV3 plus R9 or R8 plus the four-file update"
        )


if __name__ == "__main__":
    verify()
