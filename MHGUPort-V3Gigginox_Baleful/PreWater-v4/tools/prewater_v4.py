"""Verify the v3 to v4 catalog transition and optionally the private Ashen files."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

from prewater import LOCK, ROOT, digest, require, tables
from prewater_src.prewater_v1 import V3, V4, v3_lock

PACKAGE = 'ashen_lao_shan_lung'
V3_ROWS = '76b7a383a397dce5f3d0281b78d48b0c2c795fdc2512851849dd9dc6af58d3a1'
V4_ROWS = 'd6c5a28fb644acba1ed93db32f09756d2fc7d652271edfc188558fb5f7c2a6f7'


def index(lock, release, root, fingerprint):
    require(lock['sha256'] == release and lock['folder'] == root, 'Unexpected source archive')
    rows = json.dumps(lock['files'], separators=(',', ':')).encode()
    require(hashlib.sha256(rows).hexdigest() == fingerprint, 'Catalog rows changed for ' + root)
    return {name: (owner, size, sha) for owner, name, size, sha in lock['files']}


def sequence():
    lock, entries = tables()
    root = 'MHGU Definitive Edition-MH3uV2'
    old = index(v3_lock(LOCK), V3, root + ' - Copy', V3_ROWS)
    new = index(lock, V4, root, V4_ROWS)
    require(old.keys() <= new.keys(), 'One or more v3 files were removed')
    delta = {n for n in old if old[n] != new[n]}
    additions = new.keys() - old.keys()
    require(len(delta) == 5 and len(additions) == 24, 'Unexpected v4 changes')
    require(all(old[n][0] == new[n][0] for n in old), 'A v3 path changed owners')
    require(additions == {n for n in new if new[n][0] == PACKAGE}, 'Unexpected new package paths')
    portrait = ROOT / '.github/icons/Ashen_Lao-Shan_Lung.png'
    require(digest(portrait) == 'df2a46e5fd1c1db0204e0f8bebdd6fb7a517674b4ab5136ed83ab9254da92803', 'Ashen documentation portrait changed')
    print('Verified 5,489 earlier paths, five updates and 24 additions for Ashen Lao-Shan Lung.')
    return entries


def verify_import(entries, previous_core):
    """Check both supplied bundles, then test which quest has a live registration."""
    def read(name):
        _, path, size, sha = entries[name]
        data = path.read_bytes()
        require(len(data) == size and hashlib.sha256(data).hexdigest() == sha, 'Changed input ' + name)
        return data

    for quest in (11253, 11400):
        ext = read(f'romfs/nativeNX/loc/quest/questData/questData_{quest:07}.ext')
        require(struct.unpack_from('<I', ext, 12)[0] == quest and
                struct.unpack_from('<H', ext, 100)[0] == 12 and ext[214] == 200 + 46,
                f'{quest} has an unexpected ID, host or portrait')
    core = read('exefs/subsdk1')
    # These are module-relative offsets in the uncompressed PreWater build.
    image = memoryview(core)[256:]
    unlocks = struct.unpack_from('<37H', image, 0x17a03c)
    require(unlocks[-1] == 11253 and 11400 not in unlocks, 'Unexpected unlock order')
    require(struct.unpack_from('<3I', image, 0x183e14) == (11253, 11319, 254), 'Board row mismatch')
    require(struct.unpack_from('<6H', image, 0x176c90) == (11253, 12, 0xc0c, 0, 0, 0),
            'Record mapping or table terminator changed')
    print('Checked both Fortress bundles, the board and the separate hunt record for 11253.')
    if previous_core:
        from prewater_em import layout
        expected = next(h for _, n, _, h in v3_lock(LOCK)['files'] if n == 'exefs/subsdk1')
        require(digest(previous_core) == expected, 'Expected the Phase 2e subsdk1')
        before = previous_core.read_bytes()[256:]
        require(len(before) == len(image), 'Changed executable layout')
        changes = {i for i, (a, b) in enumerate(zip(before, image)) if a != b}
        covered = {i for actor, _, start, size in layout() if actor == 'em012_01'
                   for i in range(start, start + size)}
        require(changes and changes <= covered, 'Unaccounted changes outside the Ashen sections')
        print(f'All {len(changes)} changed bytes after the NSO header fall within the Ashen sections.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--installed', action='store_true', help='also inspect private imported files')
    parser.add_argument('--previous-core', type=Path, help='compare with a separate v3 subsdk1')
    args = parser.parse_args()
    try:
        files = sequence()
        if args.installed or args.previous_core:
            verify_import(files, args.previous_core)
    except (ValueError, OSError, KeyError, struct.error) as exc:
        parser.error(str(exc))
