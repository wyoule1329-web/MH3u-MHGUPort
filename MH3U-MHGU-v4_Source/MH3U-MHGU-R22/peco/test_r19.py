"""Exercise both orders on the packaged ARM hooks with an intentionally persistent cache."""

import json
import sys
from collections import defaultdict
from pathlib import Path

import check
import numpy as np
import revision19 as r
import test_crimson as hunts
import test_r15 as sac
from scan import files, gx, readarc, sha, tex, tm, up, w
from test_r3 import load_main
from test_r16 import unzip
from test_r18 import EarPose, controller
from test_routes import RAM, RET, B, F, M, machine
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import (
    UC_ARM_REG_LR,
    UC_ARM_REG_R0,
    UC_ARM_REG_R1,
    UC_ARM_REG_R2,
    UC_ARM_REG_R3,
)


def packages():
    before, _ = r.load18()
    info = json.loads((r.R19 / "build.json").read_text())
    full = unzip(r.FULL, info["sha256"])
    delta = unzip(r.UPDATE, info["delta"])
    undo = unzip(r.UNDO, info["rollback"])
    assert info["revision"] == 19 and info["previous"] == r.BASE18
    assert (
        set(delta)
        == set(undo)
        == set(r.ACTORS) | {r.rt.NS}
        == {p for p in full if full[p] != before[p]}
    )
    assert before | delta == full and full | undo == before
    assert (
        len(full) == 97
        and len(files | set(full)) == 5762
        and set(info["files"]) == set(full)
    )
    for k, b in full.items():
        rec = info["files"][k]
        assert (
            rec["size"] == len(b)
            and rec["sha256"] == sha(b)
            and rec["replace"] == (k in files)
        )
    assert up("<HB", full[r.r18.r17.DATA], 109) == (135, 0)
    print(
        "PASS Three-file update over R18 equals the complete patch. Rollback restores R18. The other 94 files, including quests, icons, maps, 135% regular size and equipment, are unchanged."
    )
    return before, full


def rows(parts):
    return [readarc(parts[k])[1] for k in r.ACTORS]


def identities(old, new):
    def differences(pair):
        a, b = [{r.key(row): row[2] for row in variant} for variant in pair]
        shared = a.keys() & b.keys()
        return len(shared), sum(a[k] != b[k] for k in shared)

    print(
        "Shared keys and conflicting payloads, R18 and R19",
        differences(old),
        differences(new),
    )
    assert differences(old) == (545, 12) and differences(new) == (525, 0)
    assert r.members(old[1][525][2])[174] == r.key(old[0][365]) != r.key(old[1][365])
    print("PASS No conflicting resource keys remain between monster archives.")
    for j, (a, b) in enumerate(zip(old, new, strict=True)):
        assert [
            i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x[:2] != y[:2]
        ] == list(r.PRIVATE)
        assert [
            i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x[2] != y[2]
        ] == [3, 482, 513, 524, 525]
        for i in (3, 482, 513, 524):
            assert b[i][2].replace(f"em008_{12 + j}".encode(), b"em008_00") == a[i][2]
        byname = defaultdict(set)
        data = {r.key(row): row[2] for row in b}
        assert len(data) == len(b)
        for row in b:
            byname[row[0]].add(r.key(row))
        manifest = r.members(b[525][2])
        assert len(manifest) == 509 + j and manifest[174] == r.key(b[365])
        shell = set(manifest)
        assert shell <= data.keys()
        for key, raw in data.items():
            for path in r.PATH.findall(raw):
                assert byname[path.decode()]
                if key in shell:
                    assert byname[path.decode()] <= shell
        model = next(check.materials(b[:6]))[0]
        reference = tex.decode(gx.gu(w.cafe(w.em(51 if j else 3))[0][2]))
        assert np.array_equal(tex.decode(b[0][2])[:, :, :3], reference[:, :, :3])
        print(
            f"PASS {model} binds its own material and original MH3U body colors. All {len(manifest)} shell references resolve, including the variant's own wing effect."
        )
        print(
            "PASS R18 geometry, joint mapping, motion banks, texture pixels, combat, roaming and drops retained."
        )


TABLE = 0x15A0CE0
MANAGER = RAM + 0x50000
LOOKUP = RAM + 0x52000


class Replay:
    def __init__(self, ns, image):
        c, u, write, self.call = machine(ns)
        self.c, self.read, self.write = c, u, write
        c.mem_write(M, image)
        # Two old V3 fallbacks address the same table PC-relatively, not via the relocated base.
        mirror = (B + 0x182910 + 0xFED093D0) & 0xFFFFFFFF
        c.mem_map(mirror & ~4095, 0x86000)
        c.mem_write(mirror, image[TABLE : TABLE + 8 * 0x106D1])
        write(M + 0x1839450, M + 0x2126A64)
        write(M + 0x2126A64, MANAGER)
        write(MANAGER, MANAGER + 0x1000)
        write(MANAGER + 0x1038, LOOKUP)
        c.mem_write(LOOKUP, r.rt.asm(0, "bx lr"))
        self.cache = {}
        self.assets = {}
        self.log = []

        def lookup(cpu, pc, size, ctx):
            assert (
                cpu.reg_read(UC_ARM_REG_R0) == MANAGER
                and cpu.reg_read(UC_ARM_REG_R1) == LOOKUP
            )
            key = cpu.reg_read(UC_ARM_REG_R2), cpu.reg_read(UC_ARM_REG_R3)
            self.log.append(key)
            cpu.reg_write(UC_ARM_REG_R0, self.cache.get(key, 0))

        c.hook_add(UC_HOOK_CODE, lookup, begin=LOOKUP, end=LOOKUP)

    def load(self, archive):
        for row in archive:
            key = r.key(row)
            if key not in self.cache:
                handle = RAM + 0x60000 + 16 * len(self.assets)
                self.cache[key] = handle
                self.assets[handle] = row

    def quest(self, live, posted):
        self.write(RAM + 0xA0E0, live)
        self.write(RAM + 0xBD68, posted)
        # The base mod caches unrelated quest-specific overrides in 11314.
        # Model an empty override list without bootstrapping the game's UI.
        cache_slot = (B + 0x11320 + self.read(B + 0x11498)) & 0xFFFFFFFF
        self.write(cache_slot, (posted or live) << 8)

    def request(self, incoming, skip=False):
        self.write(F + 4, 0x56780000 | incoming)
        self.call(0x28C, 0x1732E0 if skip else 0x290)
        assert self.read(F + 4) >> 16 == 0x5678
        return self.read(F + 4) & 0xFFFF

    def find(self, idx, native=True):
        self.write(F + 4, idx)
        self.write(F, 0xABCDE)
        if self.call(0x7AC, 0x7B0):
            return self.assets[self.read(F)]
        assert self.read(F) == 0xABCDE
        if not native:
            return None
        # Run the original game lookup on the same cache for non-intercepted file IDs.
        self.c.reg_write(UC_ARM_REG_R1, idx)
        self.c.reg_write(UC_ARM_REG_LR, RET)
        self.c.emu_start(M + 0x152960, RET, count=20)
        return self.assets.get(self.c.reg_read(UC_ARM_REG_R0))


def sequence(image, before, full):
    old, new = rows(before), rows(full)
    native = {up("<II", image, TABLE + i * 8): i for i in range(1, 0x106D1)}
    indices = {
        i: native[r.key(old[0][i])] for i in r.PRIVATE if r.key(old[0][i]) in native
    }
    assert len(indices) == 15 and indices[4] == 0x7889 and indices[545] == 0x86FB
    q = (r.Q, r.CQ)
    ids = (r.ID, r.CID)
    rewards = {k: (k, t, d) for k, t, d in readarc(full[hunts.RESULT])[1]}
    results = [rewards[rf"enemy\hagi\p11_{quest}"] for quest in q]
    replay = Replay(before[r.rt.NS], image)
    for i in (0, 1):
        replay.quest(q[i], q[i])
        assert replay.request(r.HOST) == ids[i]
        replay.load(old[i])
        assert replay.find(indices[4]) == old[0][4]
    replay.quest(q[1], q[0])
    assert replay.request(r.HOST) == ids[0]
    print(
        "PASS R18 control reproduced a green model on the second hunt with the first resources retained. A stale regular posting also selected the regular archive."
    )
    samples = []
    for start in (0, 1):
        replay = Replay(full[r.rt.NS], image)
        for j in (start, 1 - start, start, 1 - start, 1 - start, start):
            for live, posted in ((q[j], q[j]), (0, q[j]), (q[j], 0), (q[j], q[1 - j])):
                replay.quest(live, posted)
                for incoming in (r.HOST, *ids):
                    assert replay.request(incoming) == ids[j]
                replay.load(new[j])
                for i, idx in indices.items():
                    resolved = replay.find(idx)
                    assert resolved == new[j][i], (j, i, hex(idx), replay.log[-2:])
                mesh = replay.find(indices[4])
                actual = [replay.assets[replay.cache[r.key(row)]] for row in new[j]]
                assert actual[4] == mesh and actual == new[j]
                assert actual[3][0] == mesh[0]
                if len(samples) < 2 and (not samples or mesh != samples[0][4]):
                    samples.append(actual)
        replay.load(results)
        for i in (0, 1):
            replay.quest(q[i], q[1 - i])
            assert (
                replay.find(indices[545]) == results[i]
                and results[i][2] == new[i][545][2]
            )
        print(
            f"PASS Starting with G1 {q[start]}, six visits without eviction. Native and both private actor IDs, 15 game file IDs, matched, posted-only, live-only and stale postings. Result carves take priority when present."
        )
    replay.quest(11106, 11106)
    assert (
        replay.request(r.HOST, True) == r.HOST
        and replay.find(indices[4], False) is None
    )
    replay.quest(q[1], q[0])
    assert replay.request(27, True) == 27
    idx = indices[4]
    for off in (0, 4):
        addr = M + TABLE + idx * 8 + off
        word = replay.read(addr)
        replay.write(addr, word ^ 1)
        assert replay.find(idx, False) is None
        replay.write(addr, word)
    replay.write(M + 0x2126A64, 0)
    assert replay.find(idx, False) is None
    replay.write(M + 0x2126A64, MANAGER)
    del replay.cache[r.key(new[1][4])]
    assert replay.find(idx, False) is None
    print(
        "PASS Wrong hash, wrong type, absent manager, missing Crimson file, unrelated monster and unrelated quest all defer to the previous handlers."
    )
    for live, posted, expected in [
        (q[0], q[1], q[0]),
        (q[1], q[0], q[1]),
        (q[1], 11106, 11106),
        (11106, q[0], q[0]),
        (0, q[1], q[1]),
        (q[1], 0, q[1]),
        (0, 0, 0),
    ]:
        replay.quest(live, posted)
        for pc in r.PLAY:
            replay.c.ctl_flush_tb()
            assert replay.call(pc, pc + 4) == expected
            assert replay.c.reg_read(UC_ARM_REG_R1) == M
            assert replay.c.reg_read(UC_ARM_REG_R2) == 0x188AD90
    replay.quest(0, q[1])
    replay.write(M + 0x188AD90, 0)
    assert replay.request(r.HOST) == ids[1]
    replay.write(M + 0x188AD90, RAM + 0xA000)
    for j in (0, 1):
        replay.quest(11162 + j, 11163 - j)
        for incoming in (3, 0xC03, 0xD03):
            assert replay.request(incoming) == 0xC03 + 256 * j
    print(
        "PASS All 11 runtime selectors follow the live hunt on conflicting Qurupeco IDs. Missing live quest uses the posting. Both existing Gigginox archive routes work in either order."
    )
    return samples


def verify(path):
    before, full = packages()
    check.prepare()
    image = load_main(path)
    identities(rows(before), rows(full))
    selected = sequence(image, before, full)
    arm = EarPose(image)
    prev, _ = r.r18.load17()
    for pre, post in zip(rows(prev), selected, strict=True):
        print(post[4][0], "R19 uses the R18 joint data")
        controller(arm, pre, post, tm.parse(pre[4][2]), tm.parse(post[4][2]))
    hunts.routing(hunts.original(), full)
    hunts.combat(
        full,
        path,
        narga=True,
        sparks=True,
        dynamic_sac=True,
        regular_fit=True,
        separate=True,
    )
    hunts.integrity(full, narga=True)
    sac.visibility(full[r.rt.NS], selected[1], path)


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
