"""R20 rank profiles, quest archives and the High Rank field/result tables."""

import re
from functools import lru_cache

from hr_data import HUNTS, QUESTS
from hr_gear import get, items
from loot import HAGI, RESULT
from scan import NX, arc, emc, ext, pk, put, quest, readarc, up, w

# Same-rank native references for progression, boss multipliers and stamina.
GATES = {
    7: 703,
    8: 802,
    9: 901,
    10: 1001,
    104: 10409,
    105: 10508,
    106: 10601,
    107: 10701,
}
ACTORS = [
    "008_12",
    "008_13",
    "085_02",
    "085_13",
    "047_13",
    "044_01",
    "003_12",
    "003_13",
    "042_12",
    "045_12",
    "046_01",
    "092_12",
]
HOSTS = [8, 8, 85, 85, 47, 44, 3, 3, 42, 45, 46, 12]
TARGETS = [8, 8, 597, 597, 47, 300, 3, 3, 42, 45, 302, 92]
BREAK_GROUPS = [2, 2, 3, 3, 3, 2, 4, 4, 3, 4, 5, 4]
CMD = 0x3AABBA02
ROLL = re.compile(rb"\x02\x00((?:\x02\x01.\x14.){2,})\x02\xff", re.DOTALL)
# Selected longer moves in the existing converted GU scripts. Shift a little of
# their frequency to a shorter alternative in the same decision, preserving branches.
LONG = {
    11156: {4, 18, 19, 24},
    11276: {4, 18, 19, 24},
    11277: {6, 9, 20, 21, 42},
    11158: {0, 62},
    11162: {58},
    11163: {58},
    11252: {72, 76},
    11293: {29},
    11299: {53, 57, 61, 82},
}


def commands(h):
    idx = HUNTS.index(h)
    path = "arc/enemy/em" + ACTORS[idx] + ".arc"
    old = next(d for _, t, d in readarc(get(path))[1] if t == CMD)
    ver, groups = emc.parse(old)
    changes = 0
    if h.base in (11165, 11166):
        # 7/115 is the R5/R13 triple, 7/109 the same approach with two strikes.
        for bank in groups[:2]:
            for i, s in enumerate(bank):
                changes += s.count(b"\0\x07\x73")
                bank[i] = s.replace(b"\0\x07\x73", b"\0\x07\x6d")
    elif h.base != 11160:

        def lower(m):
            nonlocal changes
            data = bytearray(m[1])
            target = LONG[h.base]
            options = list(data[4::5])
            if sum(data[2::5]) != 100 or max(options) >= len(groups[1]):
                return m[0]
            choices = [
                i
                for i, v in enumerate(options)
                if v not in target and data[2 + 5 * i] > 0
            ]
            if not choices:
                return m[0]
            dst = 2 + 5 * min(choices, key=lambda j: len(groups[1][options[j]]))
            for j, n in enumerate(options):
                if n not in target:
                    continue
                src = 2 + j * 5
                step = data[src] // 3
                if step:
                    data[src] -= step
                    data[dst] += step
                    changes += 1
            assert sum(data[2::5]) == 100
            return b"\2\0" + data + b"\2\xff"

        for bank in groups[:2]:
            for i, s in enumerate(bank):
                bank[i] = ROLL.sub(lower, s)
    new = emc.build(groups, ver)
    assert emc.parse(new) == (ver, groups)
    assert changes or h.base == 11160, (h.name, changes)
    return ("enemy\\cmd_tbl\\hr20_" + str(h.base), CMD, new), changes


@lru_cache(None)
def resultrows():
    return readarc(get(RESULT))[1]


def hagi(h, mat):
    d = bytearray(
        next(d for k, t, d in resultrows() if k.endswith("p11_" + str(h.base)))
    )
    assert len(d) == 346
    # Retain counts, group boundaries, carves, shinies and siege mining offsets.
    pos = 26
    while pos < len(d) and d[pos] not in (0, 255):
        end = next(i for i in range(pos, len(d), 4) if d[i] == 255)
        n = (end - pos) // 4
        weights = [9, 6, 4, 2, 1, 2, 1, 1][:n]
        assert len(weights) == n
        chance = [100 * x // sum(weights) for x in weights]
        chance[0] += 100 - sum(chance)
        for i, prob in enumerate(chance):
            index = i if pos == 26 else i + 1
            if (pos - 26) // 4 == d[8] and i == 0 and h.base in (11158, 11252):
                index = 4 if h.base == 11158 else 3
            put("<BBH", d, pos + 4 * i, prob, 1, mat[index % len(mat)])
        pos = end + 4
    assert pos > 26 and not any(
        up("<H", d, i)[0] not in (*mat, 0) for i in range(28, 346, 4)
    )
    return ("enemy\\hagi\\hr20_" + str(h.base), HAGI, bytes(d))


def broken(h, mat):
    j = HUNTS.index(h)
    buf = bytearray(468)
    put("<H", buf, 4, TARGETS[j])
    start = 2 if h.base == 11160 else 1
    pos = 42
    for n in range(BREAK_GROUPS[j]):
        buf[6 + n] = (n + start) * 10
        buf[24 + n] = 3
        focus = {
            11165: [3, 4],
            11166: [3, 4],
            11156: [3, 1, 0],
            11276: [3, 1, 0],
            11277: [2, 1, 0],
            11158: [3, 1],
            11162: [3, 4, 2, 1],
            11163: [3, 0, 2, 1],
            11252: [4, 2, 2],
            11293: [2, 0, 1, 3],
            11299: [3, 1, 2, 0, 2],
            11160: [3, 2, 1, 0],
        }[h.base][n]
        for chance, index in [
            (60, focus),
            (25, (focus + 1) % len(mat)),
            (15, (focus + 2) % len(mat)),
        ]:
            if h.base == 11160 and index == 4:
                index = 0
            put("<BBH", buf, pos, chance, 1, mat[index])
            pos += 4
        put("<BBH", buf, pos, 255, 0, 0)
        pos += 4
    return bytes(buf)


def rem(old, mat, num, h):
    groups = []
    for i in range(8):
        cond = old[8 + i * 2]
        if not cond:
            break
        if num == 0 or cond == 4:
            rates = [35, 28, 21, 16] if len(mat) == 4 else [30, 25, 19, 14, 12]
            if h.base == 11160:
                rates = [36, 28, 20, 13, 3]
            pool = [(item, 1, p) for item, p in zip(mat, rates, strict=True)]
        elif cond == 3 or num > 1:
            pool = [(mat[0], 1, 40), (mat[1], 1, 35), (mat[2], 1, 25)]
        else:
            pool = [
                (mat[0], 1, 27),
                (mat[1], 1, 20),
                (mat[2], 1, 18),
                (414, 1, 15),
                (348, 1, 12),
                (349, 1, 8),
            ]
        groups.append((cond, pool))
    assert groups
    head = b"".join(bytes([c, len(vals)]) for c, vals in groups)
    body = b"".join(
        b"".join(pk("<HBB", *v) for v in vals) + pk("<HBB", 0, 0, 255)
        for c, vals in groups
    )
    result = old[:8] + head.ljust(16, b"\0") + body
    assert len(result) <= 184
    return result.ljust(184, b"\0")


def title(h, q):
    src = h.story if q == h.village else h.port
    data = w.raw(f"quest/us/q_{src:05}.quest")
    assert data[:4] == b"QTDS"
    name = data[12 : 12 + up("<I", data, 8)[0]].decode().strip("\0")
    return name.removeprefix("[Canteen] ")


def header(h, q, d):
    ref = get(ext(GATES[q // 100]))
    assert ref[18] == q // 100 % 100 and ref[19] == 3 and ref[46:49] == b"\2" * 3
    stats = ref if h.base != 11160 else get(ext(648 if q < 10000 else 10677))
    b = bytearray(d)
    put("<I", b, 12, q)
    b[18:20] = ref[18:20]
    b[26:31] = ref[26:31]
    b[46:49] = ref[46:49]
    village = q < 10000
    reward = {
        7: 2700,
        8: 4200,
        9: 5700,
        10: 8100,
        104: 4800,
        105: 7200,
        106: 10800,
        107: 15000,
    }[q // 100]
    if h.base == 11160:
        reward = 8400 if village else 15000
    sub = reward // 5 if b[41] else 0
    for off, val in [
        (49, reward // 10),
        (57, reward),
        (61, sub),
        (65, reward // 10),
        (73, sub // 10),
        (77, reward // 20),
        (81, sub // 30),
    ]:
        put("<I", b, off, val)
    for i in range(100, 165, 13):
        if not b[i]:
            continue
        b[i + 5 : i + 9] = stats[105:109]
        b[i + 12] = stats[112]
        if i != 100 or h.base in (11156, 11276):
            b[i + 5] -= 4
    b[165:168] = stats[165:168]
    return bytes(b)


def make(h, q, extra, mat):
    original = readarc(get(quest(h.base)))[1]
    rows = []
    files = {}
    swaps = {}
    count = 0
    for k, t, d in original:
        if "rem_" in k and d[8]:
            swaps[k.split("\\")[-1]] = f"rem_h{q:05}{len(swaps)}"
    for k, t, d in original:
        leaf = k.split("\\")[-1]
        if leaf in swaps:
            d = rem(d, mat, count, h)
            count += 1
            k = k[: -len(leaf)] + swaps[leaf]
        if "questLink_" in k:
            link = bytearray(d)
            for a in range(12, 308, 20):
                n = d[a : a + 16].split(b"\0")[0].decode()
                if n in swaps:
                    put("<16s", link, a, swaps[n].encode())
            d = bytes(link)
        if "questLink_" in k or "questData_" in k:
            k = k.replace(f"{h.base:07}", f"{q:07}")
            # Keep the original spawn, supply and questPlus names, which remain in this ARC.
            if "questLink_" in k:
                suffix = ".qdl"
            elif k.endswith(f"_{q:07}"):
                d = header(h, q, d)
                suffix = ".ext"
            else:
                suffix = ".gmd"
                fields = d[58:].decode().split(chr(0))
                assert len(fields) == 8
                if k.endswith("_eng"):
                    fields[0] = title(h, q)
                else:
                    fields[0] = (
                        fields[0]
                        .replace("G-Rank", "HR")
                        .replace("G級", "上位")
                        .replace("G级", "上位")
                    )
                body = chr(0).join(fields).encode()
                d = d[:32] + pk("<I", len(body)) + d[36:58] + body
            files[NX + k.replace(chr(92), "/") + suffix] = d
        rows.append((k, t, d))
    assert len(files) == 9 and count == len(swaps)
    files[NX + quest(q)] = arc(rows + extra)
    return files


def quests():
    out = {}
    results = []
    info = []
    refs, _ = items()
    for h in HUNTS:
        mat = [refs[i] for i in h.parts]
        cmds, n = commands(h)
        carves = hagi(h, mat)
        results.append(carves)
        for q in h.ids:
            out.update(make(h, q, [carves, cmds], mat))
            info.append(
                {
                    "id": q,
                    "title": title(h, q),
                    "monster": h.name,
                    "reference": h.story if q == h.village else h.port,
                    "base": h.base,
                    "materials": mat,
                    "command_changes": n,
                }
            )
    assert len(out) == len(QUESTS) * 10
    out[NX + RESULT] = arc(resultrows() + results)
    return out, info
