"""Read back every file in the clean and R11 incremental installation paths."""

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
    r11 = base / "Crimson-Qurupeco-R11"
    with ExitStack() as stack:

        def read(p, top=False):
            return files(stack.enter_context(zipfile.ZipFile(p)), top)

        orig = read(v3, True)
        a = read(base / "Qurupeco-R10/Qurupeco-G1-R10-V3-patch.zip")
        b = read(r11 / "Both-Qurupecos-G1-R11-V3-patch.zip")
        c = read(r11 / "Crimson-Qurupeco-G1-R10-to-R11.zip")
        assert len(a) == 45 and len(b) == 85 and len(c) == 44
        complete = orig | b
        upgrade = orig | a | c
        assert complete.keys() == upgrade.keys() and len(upgrade) == 5762
        for k, ref in complete.items():
            x = get(ref)
            if ref != upgrade[k]:
                assert get(upgrade[k]) == x, k
        print(
            "PASS same 5,762 effective files from clean MH3uV3 plus R11 or R10 plus the 44-file update"
        )


if __name__ == "__main__":
    verify()
