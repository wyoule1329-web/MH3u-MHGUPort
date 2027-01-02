"""Verify the R12 overlays, active guest selection and native island routes."""

import sys
from pathlib import Path
from revision12 import (
    R12,
    QUEST,
    HEADER,
    LINK,
    CQ,
    Q,
    AREA,
    CHANGES,
    NARGA,
    GUEST_MASK,
    ZONES,
    BASE11,
    DELTA,
    DIRECT,
    ROLLBACK,
    PATCH,
    rt,
    archive,
    load11,
    original,
    sha,
    gu,
    quest,
    readarc,
    json,
)
from test_routes import F, RAM, machine
import test_crimson as r11


def verify_files():
    prev, _ = load11()
    base = original()
    meta = json.loads((R12 / "build.json").read_text())
    assert meta["previous"] == BASE11

    def load(p, key):
        with archive(p, meta[key]) as z:
            assert z.testzip() is None and len(set(z.namelist())) == len(z.namelist())
            return {k: z.read(k) for k in z.namelist()}

    combined = load(PATCH, "sha256")
    delta = load(DELTA, "delta")
    direct = load(DIRECT, "direct")
    undo = load(ROLLBACK, "rollback")
    assert delta.keys() == undo.keys() == CHANGES and len(combined) == 85
    assert prev | delta == base | direct == combined and combined | undo == prev
    assert {k for k in prev if prev[k] != combined[k]} == CHANGES
    assert all(sha(b) == meta["files"][k]["sha256"] for k, b in combined.items())
    print(
        "PASS R11 update and direct R10 update match the cumulative overlay. 81 R11 files unchanged. Rollback restores all 85 files."
    )
    rows = readarc(combined[QUEST])[1]
    old = readarc(prev[QUEST])[1]
    assert len(rows) == len(old) and [
        i for i, (a, b) in enumerate(zip(rows, old)) if a != b
    ] == [1, 10, 18]
    assert rows[1][0].endswith("b_m06em037_00") and rows[1][2][12] == AREA
    for q in (837, 10223, 10637, 11470):
        assert rows[1] in readarc(gu(quest(q)))[1]
    assert (
        combined[LINK]
        == prev[LINK].replace(b"b_m06em001_00", b"b_m06em037_00")
        == rows[10][2]
    )
    assert (
        combined[HEADER]
        == prev[HEADER][:113] + bytes([NARGA]) + prev[HEADER][114:]
        == rows[-1][2]
    )
    assert NARGA == 37 and GUEST_MASK == 0x1EC
    print(
        "PASS native Area 6 Nargacuga spawn shared by four GU hunts, G1 guest stats, objective and Crimson-only board preserved"
    )
    return base, combined


def guest_test(ns, path):
    image = r11.tests.tests.load_main(path)
    # Quest-specific resource redirects must let regular Nargacuga pass
    # through to the base loader in 11166, with no variant substitution.
    _, u, w, call = machine(ns)
    w(RAM + 0xA0E0, CQ)
    w(F + 4, NARGA)
    call(0x28C, 0xE0D8)
    assert u(F + 4) == NARGA
    print("PASS regular Nargacuga reaches the original V3 resource handler")

    def arena(q, em, a):
        ar = r11.tests.Arena(ns, image)
        ar.w(RAM + 0xA0E0, q)
        ar.w(ar.r + 0xB5F0, em)
        ar.w(ar.r + 0x1054, a)
        ar.w(ar.q + 0x1054, 5)
        return ar

    for q, em in [
        (CQ, 1),
        (Q, NARGA),
        (11294, NARGA),
        (11369, NARGA),
        (11470, NARGA),
        (CQ, 0xC25),
        (CQ, 0x225),
        (CQ, 57),
    ]:
        ar = arena(q, em, 6)
        ar.frame(ar.r)
        assert not any(ar.c.mem_read(ar.state, 128)), (q, em)
    print(
        "PASS no guest state for the other bird’s guest, Green and Lucent Nargacuga, other hunts or other bosses"
    )
    for a in ZONES:
        ar = arena(CQ, NARGA, a)
        r, s = ar.r, ar.state
        dest = 5 if a != 5 else 2
        ar.w(ar.q + 0x1054, dest)
        ar.frame(ar.q)
        ar.frame(r)
        assert ar.u(s + 4) == r and ar.u(s + 8) == a and ar.u(r + 0xB5F0) == NARGA
        ar.release(202, 359)
        assert ar.u(s + 12) == 0
        ar.release(202, 361)
        assert ar.u(s + 12) == dest
        ar.w(r + 0x7420, 0)
        ar.frame(r)
        assert ar.u8(r + 0x73F6) == 0
        ar.w(r + 0x7420, 1)
        ar.frame(r)
        assert bytes(ar.c.mem_read(r + 0x73F3, 4)) == bytes((1, 0, 7, dest))
        ar.w(r + 0x30370, 0)
        ar.frame(r)
        assert not ar.u(s + 12) and not ar.u(s + 8)
        ar.w(F, r)
        ar.call(0x84BC, 0x84C0)
        assert not ar.u(s + 4)
    print(
        "PASS all six Nargacuga source areas, interrupted calls, controller guard, travel request, dead guest and cleanup"
    )


if __name__ == "__main__":
    path = Path(sys.argv[1])
    base, parts = verify_files()
    guest_test(parts[rt.NS], path)
    r11.combat(parts, path, narga=True)
    r11.integrity(parts, narga=True)
    r11.routing(base, parts)
