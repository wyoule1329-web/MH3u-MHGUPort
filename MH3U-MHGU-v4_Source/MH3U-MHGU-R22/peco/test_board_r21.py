"""Check exact Village/Hub insertion order against the R20 release."""

import inspect
import json
import sys
from pathlib import Path

import board_r21 as r
import test_hr as t
from base import NX, STAGE, arcpack, ext, files, quest, sha, stock, table
from hr_data import QUESTS
from runtime import NS, asm
from test_r16 import unzip
from test_routes import RAM, B, F, M, machine
from unicorn.arm_const import UC_ARM_REG_R2, UC_ARM_REG_R9

# Expected visible runs listed separately from the builder's anchor rules.
RUNS = {
    "Village": {
        7: [[728, 851, 753], [706, 737, 751, 752], [717, 852], [716, 754]],
        8: [[832, 1087], [805, 853, 854]],
        9: [[904, 1088], [901, 1086], [648, 649, 855]],
    },
    "Hub": {
        4: [[10409, 10450, 10461, 10462], [10421, 10452, 10561, 10463], [10430, 10464]],
        5: [[10515, 10549, 10563, 10564, 10550], [10520, 10687], [10544, 10562]],
        6: [[10670, 10686], [10626, 10786]],
        7: [[10676, 10677, 10688]],
    },
}
EXPECTED = {
    q: star
    for tiers in RUNS.values()
    for star, runs in tiers.items()
    for run in runs
    for q in run
    if q in QUESTS
}


def packages():
    m = json.loads((r.DEST / "build.json").read_text())
    old = unzip(r.INPUT, r.DIGEST)
    updated = unzip(r.FULL, m["sha256"])
    update = unzip(r.UPDATE, m["delta"])
    undo = unzip(r.UNDO, m["rollback"])
    assert m["revision"] == 21 and m["previous"] == r.DIGEST
    assert set(updated) == set(old) == m["files"].keys() and len(updated) == 577
    assert old | update == updated and updated | undo == old
    assert set(update) == set(undo) == {k for k in old if old[k] != updated[k]}
    moved = {q for q in EXPECTED if EXPECTED[q] != q // 100 % 100}
    assert set(update) == {NS} | {NX + fn(q) for q in moved for fn in (ext, quest)}
    assert EXPECTED.keys() == QUESTS.keys() and len(moved) == 10
    checker = (r.DEST / "Check-R21.html").read_text()
    spec, _ = json.JSONDecoder().raw_decode(checker.split("const spec = ", 1)[1])
    assert spec["expected"] == {k: sha(d) for k, d in updated.items()}
    assert spec["earlier"] == {k: sha(d) for k, d in undo.items()}
    assert all(
        m["files"][k]["sha256"] == sha(v) and m["files"][k]["size"] == len(v)
        for k, v in updated.items()
    )
    print(
        "PASS R20 plus 21 files equals the complete R21 patch. Restore recreates R20. All 577 file hashes match."
    )
    for q, star in EXPECTED.items():
        header = updated[NX + ext(q)]
        prior = old[NX + ext(q)]
        assert header == prior[:18] + bytes([star]) + prior[19:]
        rows = arcpack.read(old[NX + quest(q)])[1]
        result = arcpack.read(updated[NX + quest(q)])[1]
        assert result == [(k, a, header if d == prior else d) for k, a, d in rows]
        assert sum(d == header for _, _, d in result) == 1
    print(
        "PASS Only the star byte changed in ten pairs of quest headers. All other quest content, gear, monsters, drops and maps are identical."
    )
    return old, updated


def compare(old, new):
    sys.path.insert(1, str(STAGE / "hunts/v18"))
    import board_check as bc

    group = table("loc/arc/village/common.arc")["quest_group"]
    names = stock | files | old.keys()
    data = {
        int(k[-11:-4]): old[k] if k in old else t.gear.get(k[len(NX) :])
        for k in sorted(names)
        if "questData/" in k and k.endswith(".ext")
    }
    current = data | {q: new[NX + ext(q)] for q in QUESTS}
    for side, tiers in RUNS.items():
        src = inspect.getsource(bc.simulate)
        if side == "Village":
            assert src.count("10000<=current<20000") == 1
            src = src.replace("10000<=current<20000", "0<current<10000")
        local = {}
        exec(src, bc.__dict__, local)  # noqa: S102 - project test harness
        go = local["simulate"]
        base, prev, _ = go(old[NS], data, group)
        actual, boards, calls = go(new[NS], current, group)
        assert base == actual and len(base) == 1809
        assert boards.keys() == prev.keys()
        for star, qs in boards.items():
            assert len(qs) == len(set(qs)) < 255
            assert [q for q in qs if q not in QUESTS] == [
                q for q in prev[star] if q not in QUESTS
            ]
            assert set(qs) & QUESTS.keys() == {
                q
                for q, v in EXPECTED.items()
                if v == star and (q < 10000) == (side == "Village")
            }
            for run in tiers.get(star, []):
                at = qs.index(run[0])
                assert qs[at : at + len(run)] == run, (side, star, run)
                print(f"PASS {side} {star}★  " + " → ".join(str(q) for q in run))
        placed = [q for _, q, _ in calls if q in QUESTS]
        assert len(placed) == len(set(placed)) == 12
        print(
            f"PASS {side} rebuilt twice. All 1,809 quest group entries identical to R20. Each of 12 hunts inserted exactly once and all unrelated quests retain their order."
        )
        # Exercise local record checks when a group has an absent resource.
        missing = {751, 853, 10461, 10563}
        partial = {q: d for q, d in current.items() if q not in missing}
        _, filtered, _ = go(new[NS], partial, group)
        assert filtered == {
            k: [q for q in v if q not in missing] for k, v in boards.items()
        }
        print(
            f"PASS {side} handles unavailable regular bird and Gigginox resources without losing either subspecies."
        )
    return base, data, current


def awards(old, new, base, data, current):
    def simulate(ns, headers):
        cpu, read, write, call = machine(ns)
        # The loaded resource matches the currently counted quest. Keep
        # the original class, quest owner and award logic in both modules.
        rec = RAM + 0x76000
        cpu.mem_write(B + 0xFA9C, asm(0, "mov r0,#1;bx lr"))
        cpu.mem_write(
            M + 0x3BA50C, asm(0, f"movw r0,#{rec & 65535};movt r0,#{rec >> 16};bx lr")
        )
        cpu.mem_write(M + 0x39B848, asm(0, "bx lr"))
        result = {}
        for q, *_ in base:
            if q >= 20000:
                continue
            cpu.mem_write(
                rec, bytes(8) + headers[q][12:52] if q in headers else bytes(48)
            )
            write(F, q // 100)
            write(F + 8, q // 10000 * 100)
            write(F + 16, q % 100)
            assert call(0x1878, 0x187C) == 0
            # Run the game's displaced 32-bit RSB, including the V8 → V9
            # transition where the saved subtrahend is 0xffffffff.
            cpu.reg_write(UC_ARM_REG_R2, read(F + 8))
            call(0x188C, 0x1890, r1=(q // 100) << 5)
            result[q] = cpu.reg_read(UC_ARM_REG_R9)
        return result

    before = simulate(old[NS], data)
    after = simulate(new[NS], current)
    assert after == before | EXPECTED
    assert sum(v != before[q] for q, v in after.items()) == 10
    print(
        f"PASS The award hook counted all 24 hunts under their new stars. All {len(after) - 24} other regular quest IDs kept their prior results."
    )


if __name__ == "__main__":
    old, full = packages()
    awards(old, full, *compare(old, full))
    path = Path(sys.argv[1])
    t.check.prepare()
    image = t.load_main(path)
    t.archives(full, stars=EXPECTED)
    t.runtime(full, image, stars=EXPECTED)
    t.gear_checks(full)
    t.sequence(image, t.r19.load18()[0], full)
    t.peco(full, image, path)
