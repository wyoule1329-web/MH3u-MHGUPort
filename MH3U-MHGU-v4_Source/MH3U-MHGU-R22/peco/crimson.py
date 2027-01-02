"""Crimson Qurupeco, G1. Build a reversible add-on over the R10 release."""

from crimson_gear import *
import json, re, island
import bird, runtime as rt, loot, revision, revision5, revision9
import crimson_runtime as hooks
import numpy as np

R10 = OUT / "Qurupeco-R10"
BASE10 = "01e71e338cda4a464e09844f58942b6fdde3d3c03dc876bc90625d10a64323f7"
DEST = OUT / "Crimson-Qurupeco-R11"
UPDATE = DEST / "Crimson-Qurupeco-G1-R10-to-R11.zip"
CUMULATIVE = DEST / "Both-Qurupecos-G1-R11-V3-patch.zip"
BACKUP = DEST / "Restore-R10-shared-files.zip"
OLD = NX + bird.BOSS
ACTOR = NX + "arc/enemy/em008_13.arc"
RESULT = NX + loot.RESULT
SHARED = {rt.NS, rt.IPS, TABLE, RESULT}
TEXT = {
    "eng": (
        "Thunder Without Rain",
        "Caravan Lookout",
        "Blue sky, dry sand, and thunder?\nThen a red bird clapped its wings\nand my hair stood on end. Break\nthose stones before it calls again!",
        "Hunt a Crimson Qurupeco",
    ),
    "fre": (
        "Tonnerre sans pluie",
        "Guetteur",
        "Du tonnerre par ciel bleu ?\nUn Qurupeco vermillon a frappé\nses ailes. Brisez ses pierres\navant son prochain appel !",
        "Chasser un Qurupeco vermillon",
    ),
    "ger": (
        "Donner ohne Regen",
        "Karawanenwache",
        "Donner bei blauem Himmel?\nEin roter Vogel schlägt die Flügel\nzusammen. Zerbrich die Steine,\nbevor er wieder ruft!",
        "Erjage einen Karmesin-Qurupeco",
    ),
    "ita": (
        "Tuoni senza pioggia",
        "Sentinella",
        "Tuoni col cielo sereno? Un uccello\nrosso batte le ali. Spezza le sue\npietre prima che chiami aiuto!",
        "Caccia un Qurupeco cremisi",
    ),
    "spa": (
        "Truenos sin lluvia",
        "Vigía",
        "¿Truenos sin nubes? Un ave roja\nha batido las alas. ¡Rompe sus\npiedras antes de que pida ayuda!",
        "Caza un Qurupeco carmesí",
    ),
    "chT": (
        "晴天霹靂",
        "商隊守衛",
        "萬里無雲，怎麼會打雷？\n原來是紅彩鳥拍打雙翼！\n趁牠呼叫幫手之前破壞翼石吧！",
        "狩獵１頭紅彩鳥",
    ),
    "chS": (
        "晴天霹雳",
        "商队守卫",
        "万里无云，怎么会打雷？\n原来是红彩鸟拍打双翼！\n趁它呼叫帮手之前破坏翼石吧！",
        "狩猎１头红彩鸟",
    ),
}


def original():
    with archive(R10 / "Qurupeco-G1-R10-V3-patch.zip", BASE10) as z:
        return {k: z.read(k) for k in z.namelist()}


def questfiles(before):
    # Native Deserted Island spawns and small monsters. Keep R10's single target.
    spawn = island.actors()
    out = {}
    rows = []
    for key, kind, data in readarc(before[NX + quest(Q)])[1]:
        data = spawn.get(len(rows), data)
        rename = [
            (str(Q), str(CQ)),
            ("b_m05em008_65", "b_m06em008_66"),
            ("b_m05em001_90", "b_m06em001_00"),
            ("z_m05d_11166", "z_m06d_11166"),
        ]
        for a, b in rename:
            key = key.replace(a, b)
            if "questData_" in key or "questLink_" in key:
                data = data.replace(a.encode(), b.encode())
        last = key.split(chr(92))[-1]
        suffix = ""
        if last == "rem_sp11166a":
            data = hooks.materials(data)
        if last.startswith("questLink_"):
            suffix = ".qdl"
        if last.startswith("questData_"):
            if last.endswith(str(CQ)):
                d = bytearray(data)
                assert up("<I", d, 12)[0] == Q and d[214] == ICON + 4 and d[215] == 0
                put("<I", d, 12, CQ)
                for off, v in [(49, 700), (57, 7500), (65, 600), (77, 415)]:
                    put("<I", d, off, v)
                d[20] = 6
                d[214] = CICON + 4
                data = bytes(d)
                suffix = ".ext"
            else:
                lang = last.split("_")[-1]
                title, client, story, goal = TEXT[lang]
                fields = data[58:].decode().split(chr(0))
                assert len(fields) == 8
                fields[:3] = [title, client, story.replace("\n", "\r\n")]
                fields[4] = goal
                body = chr(0).join(fields).encode()
                data = data[:32] + pk("<I", len(body)) + data[36:58] + body
                suffix = ".gmd"
        if suffix:
            out[NX + key.replace(chr(92), "/") + suffix] = data
        rows.append((key, kind, data))
    out[NX + quest(CQ)] = arc(rows)
    assert len(out) == 10 and not set(out) & (stock | files | before.keys())
    return out


def enemy(original):
    source = w.cafe(w.em(51))
    assert source[0][0].endswith("em051_BM") and all(
        source[i][2] == pe[i][2] for i in (14, 15, 16, 17, 18)
    )
    rows = readarc(original)[1]
    assert len(rows) == 546

    def edit(i, b):
        rows[i] = (*rows[i][:2], bytes(b))

    for i, texdata in enumerate(bird.skins(source)):
        edit(i, texdata)
    # Unique mesh and UVs, same rig and throat topology. Preserve R10
    # timing, which drives the actual damage windows and guest calls.
    body = bird.appearance(source)
    m = tm.parse(body)
    base = tm.parse(bird.appearance())
    assert base["bone_list"] == m["bone_list"]
    for group in (4, 5):

        def strip(x):
            s = next(i for i in x["mesh_list"] if i["group"] == group)
            v = s["streamOff"] + 28 * s["vertexStart"]
            return np.frombuffer(x["vb"], "u1", 28 * 146, v).reshape(-1, 28)

        assert np.array_equal(
            np.delete(strip(base), np.s_[12:16], 1),
            np.delete(strip(m), np.s_[12:16], 1),
        )
    body = revision.matte(body, {1: 222, 2: 324})
    edit(4, revision9.throat(revision5.nose(body, (1, 2))))
    tune = bytearray(rows[531][2])
    tune[140:220] = source[8][2][208:288]
    for slot in (1, 2, 6):
        put("<H", tune, 60 + 10 * slot, up(">H", source[8][2], 144 + 2 * slot)[0])
    edit(531, tune)
    island.travel(rows)
    edit(545, hooks.materials(rows[545][2]))
    # The contact flag field uses a different encoding from weapon elements.
    # Match the native Khezu thunder reaction in our two short clap volumes.
    donor = readarc(mod("arc/enemy/em003_01.arc"))[1]
    sample = donor[658][2][16 + 27 * 32 : 16 + 28 * 32]
    assert sample[11:14] == bytes([50, 65, 0])
    hits = bytearray(rows[526][2])
    for i in (68, 69):
        p = 16 + i * 32
        assert up("<H", hits, p + 12) == (5,)
        hits[p + 11 : p + 14] = sample[11:14]
    edit(526, hits)
    # Rebind the private burst event 880 to the native electrical arcs
    # and flash. Preserve world space, size and timing on both strikes.
    key, t, d = donor[390]
    assert key.endswith("em003_00_014") and t == rows[365][1] == 0x6D5AE854
    assert rows[365][0].endswith("em008_00_002")
    refs = set(s.decode("ascii") for s in re.findall(rb"effect\\[^\0]+", d))
    assert refs <= {k for k, t, v in rows} and r"effect\base\cm102_003" in refs
    refs.update(
        q.decode()
        for key, kind, buf in donor
        if key in refs and kind == L
        for q in re.findall(rb"effect\\[^\0]+", buf)
    )
    for key, kind, buf in donor:
        if key in refs and (key, kind, buf) not in rows:
            assert not any(k == key and t == kind for k, t, _ in rows)
            rows.append((key, kind, buf))
    key = donor[390][0]
    rows[365] = (key, t, d)
    pel = rows[392][2]
    old = r"effect\em\em008\em008_00_002".encode()
    assert len(old) == len(key) and pel.count(old) == 1
    edit(392, pel.replace(old, key.encode()))
    return arc(rows)


def result(before, actor):
    rows = readarc(before)[1]
    hagi = readarc(actor)[1][545]
    assert hagi[:2] == (loot.NATIVE, loot.HAGI)
    assert len(rows) == 1066 and rows[-1][:2] == (loot.NEW, loot.HAGI)
    assert all(loot.resid(k) != loot.resid(hooks.NEW) for k, t, d in rows)
    n = 12 + 80 * len(rows)
    assert n + 80 <= up("<I", before, 88)[0] and before[n : n + 80] == bytes(80)
    b = bytearray(before)
    put("<H", b, 6, len(rows) + 1)
    payload = zlib.compress(hagi[2], 9)
    put(
        "<64s4I",
        b,
        n,
        hooks.NEW.encode(),
        loot.HAGI,
        len(payload),
        0x40000000 | len(hagi[2]),
        len(b),
    )
    b += payload
    assert readarc(b)[1] == rows + [(hooks.NEW, *hagi[1:])]
    return bytes(b)


def assemble():
    before = original()
    extra = questfiles(before) | gear() | bird.portraits(5, 0, "cpeco")
    extra[ACTOR] = enemy(before[OLD])
    assert len(extra) == 40 and not set(extra) & (stock | files | before.keys())
    data, info = tables(before[TABLE])
    fileset = extra | {
        rt.NS: hooks.module(before[rt.NS]),
        rt.IPS: rt.ips(crimson=True),
        TABLE: data,
        RESULT: result(before[RESULT], extra[ACTOR]),
    }
    assert len(fileset) == 44 and set(fileset) & before.keys() == SHARED
    entire = before | fileset
    writezip(UPDATE, fileset)
    writezip(CUMULATIVE, entire)
    writezip(BACKUP, {k: before[k] for k in SHARED})
    info.update(
        revision=11,
        quest=CQ,
        map_id=6,
        locale="Deserted Island",
        start_area=5,
        guest_area=8,
        title=TEXT["eng"][0],
        previous=BASE10,
        actor=ACTOR,
        icon=CICON,
        notes=CNOTE,
        roster=171,
        delta=sha(UPDATE.read_bytes()),
        sha256=sha(CUMULATIVE.read_bytes()),
        rollback=sha(BACKUP.read_bytes()),
        files={
            k: dict(sha256=sha(v), size=len(v), replace=k in files, new=k in extra)
            for k, v in sorted(entire.items())
        },
    )
    (DEST / "build.json").write_text(json.dumps(info, indent=2) + "\n")
    for path in (UPDATE, CUMULATIVE, BACKUP):
        print(path.name, path.stat().st_size, sha(path.read_bytes()))


if __name__ == "__main__":
    assemble()
