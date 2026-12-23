"""Rebuild the local Tundra Baggi overlay from the compiled C profile and verified v3 inputs."""
import hashlib
import struct
import zlib

import arcpack
from prewater import ROOT, checked_path, require
from prewater_em import run

STAGE = 'loc/arc/stage/map_com/m38.arc'
QUESTS = (11156, 11157, 11158, 11159, 11198, 11295, 11296, 11297, 11298)
KEY = struct.Struct('<64sI')
ENCOUNTER = struct.Struct('<HBB10B')


def profile(folder):
    """Link the data-only stage object separately so no Baggi hook is added to subsdk1."""
    script = 'SECTIONS { .baggi 0 : { *(.pw.baggi) } }'
    (folder / 'baggi.ld').write_text(script, encoding='ascii')
    run(['ld.lld', '--oformat=binary', '-T', 'baggi.ld', '-o', 'baggi.bin', 'ems034_00.o'], folder)
    blob = (folder / 'baggi.bin').read_bytes()
    require(len(blob) == 404, 'unexpected Baggi record size')
    stage, host = struct.unpack_from('<HH', blob)
    require((stage, host) == (38, 0x1022), 'Baggi must use the native Jaggi host on Tundra only')
    keys = [(s.rstrip(b'\0').decode('ascii'), t) for s, t in KEY.iter_unpack(blob[4:276])]
    require(len(set(keys)) == 4 and all('ems034_00' in s for s, _ in keys), 'invalid Baggi resources')
    # The enclosing ARM struct has two bytes of trailing alignment.
    encounters = list(ENCOUNTER.iter_unpack(blob[276:402]))
    require(tuple(r[0] for r in encounters) == QUESTS, 'Baggi quest list differs from Tundra')
    require([q for q, goal, *_ in encounters if goal] == [11156, 11158, 11297], 'wrong Baggi subquests')
    require(all(n and not masks[0] and any(masks) for _, _, n, *masks in encounters),
            'invalid Baggi spawn count or area mask')
    print('Small Baggi profile linked separately for Tundra (4 resources, 9 quests).')
    return host, keys, encounters


def update_spawns(data, host, count, masks):
    """Only change the number in existing Baggi rows, keeping positions and respawn rules."""
    require(len(data) >= 64, 'truncated emSetList')
    out = bytearray(data)
    selected = set()
    for area, offset in enumerate(struct.unpack_from('<14I', data, 8), 1):
        if not offset:
            continue
        require(64 <= offset <= len(data) - 10, 'invalid spawn offset')
        rows, = struct.unpack_from('<H', data, offset + 8)
        require(offset + 10 + 36 * rows <= len(data), 'truncated spawn group')
        for i in range(rows):
            pos = offset + 10 + i * 36
            if struct.unpack_from('<H', data, pos)[0] == host:
                selected.add((area, i))
                struct.pack_into('<HB', out, pos, host, count)
    expected = {(area, i) for area, mask in enumerate(masks) for i in range(8) if mask & (1 << i)}
    require(selected and selected == expected, 'Baggi slots differ from the stage profile')
    return bytes(out), len(selected)


def archive(blob):
    version, rows = arcpack.read(blob)
    require(version == arcpack.GU_VERSION, 'expected a GU archive')
    return rows


def replace_rows(blob, rows, replacements):
    """Preserve the original stream and padding for every unchanged entry, including non-Baggi data."""
    out = bytearray(blob)
    shift = 0
    for i, (name, kind, data) in enumerate(rows):
        p = 12 + 80 * i
        length, size, start = struct.unpack_from('<III', blob, p + KEY.size)
        if shift:
            struct.pack_into('<I', out, p + 76, start + shift)
        if i in replacements:
            key, value = replacements[i]
            require((name, kind) == key, f'wrong Baggi resource at row {i}')
            out[p:p + KEY.size] = KEY.pack(key[0].encode('ascii'), key[1])
            if value != data:
                raw = zlib.compress(value, 9)
                at = start + shift
                out[at:at + length] = raw
                struct.pack_into('<II', out, p + KEY.size, len(raw), (size & 0xe0000000) | len(value))
                rows[i] = (*key, value)
                shift += len(raw) - length
    require(archive(bytes(out)) == rows, 'rebuilt ARC did not round-trip')
    return bytes(out)


def build(folder, files, allow_edits):
    host, keys, encounters = profile(folder)
    results = {}
    originals = {}

    def load(name):
        _, path, length, checksum = files['romfs/nativeNX/' + name]
        data = path.read_bytes()
        require(len(data) == length and hashlib.sha256(data).hexdigest() == checksum,
                f'expected the PreWater v3 import of {name}')
        originals[name] = data
        return data

    stage = load(STAGE)
    rows = archive(stage)
    # MRL and MOD use the same path. Match their type hashes as well.
    changed = {}
    for key in keys:
        indices = [i for i, row in enumerate(rows) if row[:2] == key]
        require(len(indices) == 1, f'expected a unique Baggi resource for {key}')
        i, = indices
        changed[i] = (key, rows[i][2])
    results[STAGE] = replace_rows(stage, rows, changed)
    total = 0
    for q, goal, count, *masks in encounters:
        name = f'loc/arc/quest/q{q:07}.arc'
        info = f'loc/quest/questData/questData_{q:07}'
        ext = load(info + '.ext')
        require(struct.unpack_from('<I', ext, 12)[0] == q, f'wrong quest ID for {q}')
        arc = load(name)
        rows = archive(arc)
        def find(path):
            matches = [i for i, row in enumerate(rows) if row[0].replace('\\', '/') == path]
            require(len(matches) == 1, f'expected one {path}')
            return matches[0]
        small = find(f'quest/zako/emSetList/z_m03d_{q}')
        meta = find(info)
        require(rows[meta][2] == ext, f'{q}: internal and external objectives differ')
        new, n = update_spawns(rows[small][2], host, count, masks)
        total += n
        target, = struct.unpack_from('<H', ext, 42)
        require((target == host) == bool(goal) and goal <= n * count, f'{q}: invalid Baggi subquest')
        if goal:
            ext = ext[:42] + struct.pack('<HH', host, goal) + ext[46:]
        results[info + '.ext'] = ext
        results[name] = replace_rows(arc, rows, {small: (rows[small][:2], new), meta: (rows[meta][:2], ext)})

    modified = [name for name, data in results.items() if data != originals[name]]
    require(allow_edits or not modified, f'changes to {modified} need --allow-edits')
    subdir = 'prewater-baggi-edited' if allow_edits else 'prewater-baggi'
    output = ROOT / 'module/out' / subdir / 'romfs/nativeNX'
    for name, data in results.items():
        path = checked_path(output / name)
        require(not path.exists() or path.read_bytes() == data, f'review existing output first: {path}')
    for name, data in results.items():
        path = output / name
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as f:
                f.write(data)
        require(path.read_bytes() == data, f'output check failed for {name}')
    print(f'{total} spawn rows and 3 Baggi subquests checked. {len(results)} outputs, {len(modified)} changed.')
    print(output)
