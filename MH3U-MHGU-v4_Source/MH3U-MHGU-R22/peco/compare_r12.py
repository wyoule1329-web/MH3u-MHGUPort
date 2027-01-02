"""Check every effective mod file for clean V3, R10 and R11 upgrades."""

from contextlib import ExitStack
from compare_r3 import BASE, Path, digest, files, get, os, zipfile


def verify():
    root = Path(__file__).resolve().parent.parent
    v3 = Path(
        os.environ.get(
            "PECO_BUILD", root / "sources/MHGU Definitive Edition-MH3uV3.zip"
        )
    )
    assert digest(v3) == BASE
    base = root / "out"
    dest = base / "Crimson-Qurupeco-R12"
    with ExitStack() as stack:

        def load(path, top=False):
            return files(stack.enter_context(zipfile.ZipFile(path)), top)

        orig = load(v3, True)
        r10 = orig | load(base / "Qurupeco-R10/Qurupeco-G1-R10-V3-patch.zip")
        r11 = orig | load(
            base / "Crimson-Qurupeco-R11/Both-Qurupecos-G1-R11-V3-patch.zip"
        )
        final = orig | load(dest / "Both-Qurupecos-G1-R12-V3-patch.zip")
        direct = r10 | load(dest / "Crimson-Qurupeco-G1-R10-to-R12.zip")
        upgrade = r11 | load(dest / "Crimson-Qurupeco-Nargacuga-R11-to-R12.zip")
        restore = upgrade | load(dest / "Restore-R11-Rathian.zip")
        assert (
            len(final) == 5762
            and final.keys()
            == direct.keys()
            == upgrade.keys()
            == restore.keys()
            == r11.keys()
        )
        for k, ref in final.items():
            data = get(ref)
            for other in {direct[k], upgrade[k]} - {ref}:
                assert data == get(other), k
            if restore[k] != r11[k]:
                assert get(restore[k]) == get(r11[k]), k
        print(
            "PASS 5,762 effective files match from V3, R10 and R11. The restored mod matches R11."
        )


if __name__ == "__main__":
    verify()
