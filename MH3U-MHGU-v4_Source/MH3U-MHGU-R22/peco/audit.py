"""Check the delivered patch independently of the files in the conversion directory."""

from scan import *
from build import PATCH, DEST
import bird, hunt, choices, equipment, json, plains, runtime


def audit():
    meta = json.loads((DEST / "build.json").read_text())
    assert sha(PATCH.read_bytes()) == meta["sha256"]
    with zipfile.ZipFile(PATCH) as z:
        assert z.testzip() is None
        assert set(z.namelist()) == set(meta["files"])
        for k, v in meta["files"].items():
            assert sha(z.read(k)) == v["sha256"]
        questrows = readarc(z.read(NX + quest(Q)))[1]
        for name, t, d in questrows:
            short = name.split(chr(92))[-1]
            if short.startswith("questData_") or short.startswith("questLink_"):
                suffix = (
                    ".qdl"
                    if "questLink" in short
                    else (".ext" if short.endswith(str(Q)) else ".gmd")
                )
                assert z.read(NX + name.replace(chr(92), "/") + suffix) == d
                if suffix == ".ext":
                    assert (
                        up("<I", d, 12)[0] == Q
                        and d[18:21] == bytes([11, 5, 5])
                        and d[100] == 8
                        and d[214] == ICON + 4
                    )
                if suffix == ".gmd":
                    assert (
                        d[58:].split(bytes(1))[0].decode()
                        == hunt.TEXT[short.split("_")[-1]][0]
                    )
            if short == "rem_sp11165a":
                pool = list(it("<HBB", d[24 : 24 + 4 * d[9]]))
                assert sum(weight for item, count, weight in pool) == 100
                assert {item for item, count, weight in pool} == set(
                    range(SCALE, SCRAP)
                )
        rows = readarc(z.read(NX + bird.BOSS))[1]
        before = emc.parse(ku[527][2])[1]
        current = emc.parse(rows[527][2])[1]
        assert current[1:] == before[1:]
        assert {i for i, (a, b) in enumerate(zip(current[0], before[0])) if a != b} == {
            q["bank"] for q in meta["decisions"]
        }
        rolls = lambda buf: [m[1] for m in choices.PICK.finditer(buf)]
        for q in meta["decisions"]:
            s = rolls(choices.source_scripts(0)[q["source"]])[q["choice"]]
            t = rolls(current[0][q["bank"]])[q["choice"]]
            assert sum(t[2::5]) == 100 and s[2::5] == t[2::5] == bytes(q["weights"])
            assert list(t[4::5]) == [choices.MAP[i] for i in s[4::5]] == q["calls"]
            assert all(current[1][c] and current[1][c] != b"\xff" for c in t[4::5])
        assert len(meta["decisions"]) == 102
        print(
            "PASS 102 weighted choices read from the final GU archive, all destinations resolve"
        )
        for k in plains.zones:
            assert len(plains.paths(k)) == 7
        assert all(rows[i][2] == plains.travel(i) for i in (530, 532, 533))
        print(
            "PASS 7 Sandy Plains areas connected and all 9 loose quest files match the archive"
        )
        assert (
            z.read(runtime.NS) == runtime.module()
            and z.read(runtime.IPS) == runtime.ips()
        )
        db = list(catalog.tables(z.read(NX + equipment.TUNDRA)))
        armor = next(
            d
            for k, i, n, h, d in db
            if k.endswith("armorSeriesData") and i == 1420 and n == 2
        )
        upgrades = next(
            d for k, i, n, h, d in db if k.endswith("armorProcessA00") and i == 5595
        )
        assert len(upgrades) == 38 * 6
        for n in [0, 1]:
            assert up("<H", armor, n * 127 + 11)[0] == equipment.MODELS[n]
            assert [up("<H", upgrades, 38 * j + 8)[0] for j in range(6)] == list(
                range(2, 8)
            )
            for item in range(5):
                row = [
                    d for k, i, c, h, d in db if k.endswith(f"armorCreateA{item:02}")
                ][-1]
                assert up("<H", row, 2 * n)[0] == 1420 + n
                assert all(
                    SCALE <= up("<H", row, 10 + 4 * i)[0] < SCRAP for i in range(4)
                )
        for n, (_, _, _, src, slot) in equipment.WEAPONS.items():
            num = equipment.LAST[n]
            base = next(
                d
                for k, i, c, h, d in db
                if k.endswith(f"weapon{n:02}BaseData") and i == num
            )
            assert up("<IH", base) == (num, slot)
            recipe = [d for k, i, c, h, d in db if k.endswith(f"weaponCreateW{n:02}")][
                -1
            ]
            assert up("<H", recipe, 2)[0] == num and all(
                SCALE <= up("<H", recipe, 6 + 4 * i)[0] < SCRAP for i in range(4)
            )
        print(
            "PASS quest reward pool covers every forge material, smithy IDs and full upgrade range confirmed"
        )


if __name__ == "__main__":
    audit()
