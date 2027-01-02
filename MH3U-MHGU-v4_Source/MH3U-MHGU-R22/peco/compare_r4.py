"""Compare the effective installation including every inherited file."""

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
    out = root / "out"
    new = out / "Qurupeco-R4"
    with ExitStack() as stack:

        def read(p, top=False):
            return files(stack.enter_context(zipfile.ZipFile(p)), top)

        orig = read(v3, True)
        cumulative = read(new / "Qurupeco-G1-R4-V3-patch.zip")
        update = read(new / "Qurupeco-G1-R3-to-R4.zip")
        a = read(out / "Qurupeco/MHGU-V3-Qurupeco-G1.zip", True)
        b = read(out / "Qurupeco-R2/MHGU-V3-Qurupeco-G1-R2.zip", True)
        c = orig | read(out / "Qurupeco-R3/Qurupeco-G1-R3-V3-patch.zip")
        assert (len(orig), len(cumulative), len(update)) == (5682, 44, 3)
        result = orig | cumulative
        assert len(result) == 5722 and result.keys() == a.keys() == b.keys() == c.keys()
        for source in (a, b, c):
            source.update(update)
        for key, ref in result.items():
            data = get(ref)
            assert all(get(src[key]) == data for src in (a, b, c) if src[key] != ref), (
                key
            )
        print(
            "PASS all 5,722 effective files match from clean V3 plus cumulative R4 or R1, R2, R3 plus the three-file update"
        )


if __name__ == "__main__":
    verify()
