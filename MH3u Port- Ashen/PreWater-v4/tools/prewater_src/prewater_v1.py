"""Restore earlier PreWater catalogs in memory for historical builds."""
from pathlib import Path
import json

V1 = '799074fa25c82adfee52ac53c1ce8f44f0c3ab56f3796b613e357067e6ea4bcd'
V2 = '6cccf6296fadc0618ca0a41e2bf3a0331e5bb5fc348d1128ec74586be501bd38'
PRIOR = [
    ["core", "exefs/subsdk1", 2334664, "bdcd1a5e3a7042cf62a517f4cf53641106a789c03fff40d6e79a8543be34fa93"],
    ["lucent_nargacuga", "romfs/nativeNX/arc/enemy/em037_02.arc", 13163450, "be66ec60e9e62120bcfd7663425d9efe4fc744e58fc128270a8d33bef1292db3"],
    ["steel_uragaan", "romfs/nativeNX/arc/enemy/em045_12.arc", 15958045, "174c16034d0fddd0ce6454b742d9059082216393ca6a478722c5c7ac7143bbfd"],
    ["glacial_agnaktor", "romfs/nativeNX/arc/enemy/em049_01.arc", 17872242, "cf19133328a2f8a55e31613b6ff2ab2ab242239b9310c4f3c0bf9cc450cfe405"],
    ["sandy_plains", "romfs/nativeNX/arc/stage/m40d/a03.arc", 2186975, "d25129e381870ddaac0e9349b675105e2f4539dd311429327276d74772122253"],
    ["lucent_nargacuga", "romfs/nativeNX/loc/arc/quest/q0011369.arc", 35340, "cd1917c03112da4b881947d73b06b878e4fb6a95d08a2caac15ebfce828c0d43"],
    ["tower_3", "romfs/nativeNX/loc/arc/stage/map_com/m39.arc", 12206959, "0be3dd5499f9e568b0e8f23c0aeb152e47a1cae8295dfce6a81ce99f08e85e19"],
    ["sandy_plains", "romfs/nativeNX/loc/arc/stage/map_com/m40.arc", 12116251, "936b5641fefec4e452eb03172313dcce5079f66fcc7a3545ecf57ad66f7934a6"],
    ["coastal_volcano", "romfs/nativeNX/loc/arc/stage/map_com/m42.arc", 12164073, "62d4435dfeb06a041575cf29608c817323e22ab14df71bb040c0627110d10f81"],
    ["lucent_nargacuga", "romfs/nativeNX/loc/quest/questData/questData_0011369.ext", 369, "ffebd518390d8b72564bbc4bf6a534b3f133e9b41975ae009bd2749c7e7705eb"],
    ["lucent_nargacuga", "romfs/nativeNX/loc/quest/questLink/questLink_0011369.qdl", 308, "616239f959f0026042d2a34b087d2367b3e4b586264704906858daf0f2709021"],
    ["core", "romfs/nativeNX/mhgu_de/micon_hd.tex", 1048600, "ff60c4da3a472670ad8789b869e65918b5669127f855af9c71297193e8b38e44"],
    ["core", "romfs/nativeNX/mhgu_de/micon_sd.tex", 262168, "5db2af2074de3f00756eeb6ba3420f22ee1152e4f6d6df13d5980e04c1eab181"],
    ["tundra", "romfs/nativeNX/mhgu_de/tundra.bin", 127492, "298051921ecc69c263ad28136bd09232503a81108691bf44b6adfcce0f50c619"],
]


V3 = 'f2aea52d1ab93aaf536636d2bccc574502944120cfb5c0c375e461170c2e429b'
V4 = 'a3bf8e66b9fefa64fcfbf26c1df43d3c42a5d82621878a7a7bead0b1473e903c'
STAGES = ('Phase2', 'Phase2b', 'Phase2c', 'Phase2d', 'Phase2e')


def v3_lock(lock_path):
    """Reconstruct the Phase 2e catalog without writing into the checkout."""
    lock = json.loads(lock_path.read_text(encoding='utf-8'))
    if lock['sha256'] in (V1, V2, V3):
        return lock
    if lock['sha256'] != V4:
        raise ValueError('Unrecognized PreWater revision')
    prior = json.loads(Path(__file__).with_name('v3-prior.json').read_text(encoding='utf-8'))
    old = {r[1]: r for r in prior['files']}
    added = set(prior['added'])
    if prior['sha256'] != V3 or len(old) != 5 or len(added) != 24:
        raise ValueError('Missing v3 history')
    restored = []
    for row in lock['files']:
        owner, name = row[:2]
        if name in added:
            if owner != 'ashen_lao_shan_lung':
                raise ValueError('Unexpected v4 package for ' + name)
            added.remove(name)
            continue
        previous = old.pop(name, row)
        if previous[0] != owner:
            raise ValueError('Package ownership changed for ' + name)
        restored.append(previous)
    if old or added or len(restored) != 5489:
        raise ValueError('Incomplete v3 history')
    lock.update(files=restored, folder=prior['folder'], sha256=V3)
    return lock


def v2_lock(lock_path):
    lock = v3_lock(lock_path)
    if lock['sha256'] in (V1, V2):
        return lock
    if lock['sha256'] != V3:
        raise ValueError('Unrecognized PreWater revision')
    prior = json.loads(Path(__file__).with_name('v2-prior.json').read_text(encoding='utf-8'))
    old = {r[1]: r for r in prior['files']}
    if prior['sha256'] != V2 or len(old) != 134:
        raise ValueError('Missing V2 history')
    for i, row in enumerate(lock['files']):
        if row[1] in old:
            before = old.pop(row[1])
            if before[0] != row[0]:
                raise ValueError('Package ownership changed for ' + row[1])
            lock['files'][i] = before
    if old:
        raise ValueError('Missing files in current catalog')
    lock.update(folder=prior['folder'], sha256=V2)
    return lock


def phase_tables(pw, until):
    """Return checksums immediately before one of the five Phase 2 builds."""
    _, entries = pw.tables()
    lock = v2_lock(pw.LOCK)
    prefix = lock['folder'] + '/'
    files = {n: (k, entries[n][1], size, digest) for k, n, size, digest in lock['files']}
    before = 'v2'
    for stage in STAGES:
        if stage == until:
            return lock, files
        updates = Path(__file__).parent / stage / 'manifest.json'
        for path, row in json.loads(updates.read_text(encoding='utf-8')).items():
            name = path.removeprefix(prefix)
            owner, dest, _, previous = files[name]
            if not path.startswith(prefix) or row[before] != previous:
                raise ValueError(f'Unexpected predecessor for {path} in {stage}')
            files[name] = (owner, dest, None, row[stage.lower()])
        before = stage.lower()
    raise ValueError('Unknown PreWater stage ' + until)


def baseline(lock_path):
    lock = v2_lock(lock_path)
    if lock["sha256"] == V1:
        return lock
    if lock["sha256"] != V2:
        raise ValueError("Historical builds require the PreWater v1 or v2 catalog")
    rows = {row[1]: row for row in PRIOR}
    for i, row in enumerate(lock["files"]):
        if row[1] in rows:
            old = rows.pop(row[1])
            if old[0] != row[0]:
                raise ValueError(f"Owner changed for {old[1]}")
            lock["files"][i] = old
    if rows:
        raise ValueError("Incomplete PreWater v2 catalog")
    lock["sha256"] = V1
    return lock
