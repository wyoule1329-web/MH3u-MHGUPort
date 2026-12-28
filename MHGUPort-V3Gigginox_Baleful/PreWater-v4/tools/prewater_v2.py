"""Verify the PreWater v1 to v2 update sequence, optionally rebuilding each step."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

from prewater import LOCK, ROOT, require, tables
from prewater_src.prewater_v1 import V2, baseline, v2_lock

SOURCES = ROOT / 'tools' / 'prewater_src'
STAGES = (
    ('Passage', 'PreWater-Passage.zip'),
    ('Moon', 'Lucent-Update.zip'),
    ('Pulse', 'Pillars-and-Quills.zip'),
    ('Frost', 'Frost-and-Quills.zip'),
)


def sequence():
    """Check intermediate hashes even when a later stage replaces the same path."""
    tables()
    lock = v2_lock(LOCK)
    require(lock['sha256'] == V2, 'Expected the V2 input')
    start = baseline(LOCK)
    prefix = lock['folder'] + '/'
    state = {prefix + n: sha for _, n, _, sha in start['files']}
    final = {prefix + n: sha for _, n, _, sha in lock['files']}
    changed = {n for n in final if final[n] != state[n]}
    require(len(changed) == 14, 'Expected 14 updated files')
    steps = {}
    for stage, archive in STAGES:
        path = SOURCES / stage / 'manifest.json'
        delta = json.loads(path.read_text(encoding='utf-8'))
        for name, update in delta.items():
            require(name in changed and update['before'] == state[name],
                    f'{stage} has the wrong predecessor for {name}')
            state[name] = update['after']
        steps[stage] = {n: state[n] for n in delta}
    require(state == final, 'Update sequence does not produce the V2 catalog')
    print(f'Checked {len(steps)} stages and {len(changed)} changed paths against the V2 catalog.')
    return steps


def verify(folder, steps):
    """Read back every built member, including intermediate versions."""
    for stage, archive in STAGES:
        with zipfile.ZipFile(folder / stage / archive) as z:
            members = z.infolist()
            expected = steps[stage]
            require(len(members) == len(expected) and {m.filename for m in members} == set(expected),
                    f'{archive} has unexpected members')
            for member in members:
                with z.open(member) as f:
                    actual = hashlib.file_digest(f, 'sha256').hexdigest()
                require(actual == expected[member.filename], f'{archive} differs at {member.filename}')
        print(f'Verified {archive} ({len(members)} files).')


def rebuild(options):
    base, icons, steel, glacial = [p.resolve(strict=True) for p in options.inputs]
    out = options.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    previous = []
    for stage, archive in STAGES:
        src = SOURCES / stage
        if stage == 'Passage':
            args = ['build_update.py', ROOT, out / stage, '--input', base]
        else:
            references = {'Moon': [], 'Pulse': [icons, glacial], 'Frost': [steel, glacial]}
            args = ['package.py', ROOT, base, *previous, *references[stage], out / stage]
        subprocess.run([sys.executable, '-X', 'utf8', *args], cwd=src, check=True)
        previous.append(out / stage / archive)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command')
    build = commands.add_parser('rebuild', help='run the four offline builders using the earlier private inputs')
    build.add_argument('inputs', nargs=4, type=Path, metavar='FILE',
                       help='v1 private ZIP, resident_eng.arc, em055.arc, em057.arc in this order')
    build.add_argument('output', type=Path, help='unused local output directory under dump/')
    check = commands.add_parser('verify', help='verify existing update ZIPs')
    check.add_argument('output', type=Path)
    opts = parser.parse_args()
    try:
        steps = sequence()
        if opts.command == 'rebuild':
            verify(rebuild(opts), steps)
        elif opts.command == 'verify':
            verify(opts.output, steps)
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
