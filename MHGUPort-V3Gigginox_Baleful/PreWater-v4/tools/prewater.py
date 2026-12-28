"""Reconstruct, check and package the PreWater v4 install using only Python 3.11+."""
import argparse
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import tomllib
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

import paths

ROOT = Path(paths.ROOT)
DUMP = ROOT / 'dump' / 'prewater'
LOCK = Path(__file__).with_name('prewater.lock.json')
RELEASE = ROOT / 'dump' / 'release' / 'prewater'
PROFILE = 'prewater'
LIMIT = 1900 * 1024**2


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(stream):
    return hashlib.file_digest(stream, 'sha256').hexdigest()


def digest(path):
    with path.open('rb') as f:
        return sha(f)


def safe_name(name):
    p = PurePosixPath(name)
    require(name and not p.is_absolute() and '..' not in p.parts and
            str(p) == name and not any(c in name for c in ':\\\0'), f'unsafe path {name!r}')


def destination(package, name, directories):
    if package == 'core':
        return ROOT / 'module' / 'out' / PROFILE / name
    require(name.startswith('romfs/'), f'unexpected non-RomFS file in {package}: {name}')
    base = directories[package]
    if name.startswith('romfs/nativeNX/mhgu_de/') and name.endswith('.bin'):
        return base / 'gen' / Path(name).name
    return base / name


def tables():
    with (ROOT / 'allocations.toml').open('rb') as f:
        reg = tomllib.load(f)[PROFILE]
    lock = json.loads(LOCK.read_text(encoding='utf-8'))
    require(lock['profile'] == PROFILE and lock['schema'] == 1, f'unsupported format in {LOCK}')
    safe_name(lock['folder'])
    require('/' not in lock['folder'], 'expected one archive root')
    dirs = {}
    for kind in ('monsters', 'maps', 'shared'):
        for file in (ROOT / kind).glob('*/*/package.toml'):
            key = file.parent.name
            require(key not in dirs, f'duplicate package {key}')
            dirs[key] = file.parent
    entries = {}
    outputs = set()
    for key, name, size, checksum in lock['files']:
        safe_name(name)
        require(key == 'core' or key in dirs, f'{name}: unknown package {key}')
        require(isinstance(size, int) and size >= 0 and re.fullmatch('[0-9a-f]{64}', checksum),
                f'{name}: invalid size or digest')
        dest = destination(key, name, dirs)
        normalized = dest.as_posix().casefold()
        require(name not in entries and normalized not in outputs, f'duplicate destination {dest}')
        outputs.add(normalized)
        entries[name] = (key, dest, size, checksum)
    validate(reg, dirs, entries, lock)
    return lock, entries


def validate(reg, dirs, entries, lock):
    """Check the imported IDs separately from the upstream registry. No registry slots are allocated."""
    require(len(entries) == 5513 and len(reg) == 16, 'expected the PreWater v4 catalog')
    ids = {}
    expected = set()
    def claim(owner, key, slot):
        value = (key, slot)
        require(value not in ids, f'{owner}: {value} already belongs to {ids.get(value)}')
        ids[value] = owner
    def need(owner, relative):
        n = 'romfs/nativeNX/' + relative
        require(n in entries and entries[n][0] == owner, f'{owner}: missing or incorrectly assigned {n}')
        expected.add(n)
    staged = {k: r['stage_actors'] for k, r in reg.items() if r.get('stage_actors')}
    require(staged == {'great_baggi': ['ems034_00']}, 'expected the Tundra small Baggi override')
    need('tundra', 'loc/arc/stage/map_com/m38.arc')
    for key, row in reg.items():
        spec = paths.package_toml(key)
        kind = row['kind']
        game = row.get('game', '3u')
        require(spec['name'] == key and spec['kind'] == kind and spec['game'] == game
                and spec['profile'] == PROFILE and spec['requires_core'] == lock['base']
                and dirs[key] == ROOT / (kind + 's') / game / key, f'invalid package.toml for {key}')
        if row.get('actors'):
            codes = [spec.get('code'), *spec.get('companion_code', [])]
            require(codes == row['actors'] + row.get('stage_actors', []), f'{key}: module prefixes differ from the actor IDs')
            directory = dirs[key] / 'module'
            require({p.stem for p in directory.glob('*.c')} == set(codes),
                    f'{directory}: expected one C file per actor in {codes}')
        for dep in spec['requires']:
            require(dep in reg and reg[dep]['kind'] == 'map', f'{key}: unknown map dependency {dep}')
        for q in row.get('quests', []):
            claim(key, 'quest', q)
            need(key, f'loc/arc/quest/q{q:07}.arc')
            need(key, f'loc/quest/questData/questData_{q:07}.ext')
            need(key, f'loc/quest/questLink/questLink_{q:07}.qdl')
            for lang in ('eng', 'fre', 'ger', 'spa', 'ita', 'chT', 'chS'):
                need(key, f'{lang}/quest/questData/questData_{q:07}_{lang}.gmd')
        for stage in row.get('stages', []):
            claim(key, 'stage', stage)
        if kind == 'map':
            require(row['stages'][0] == spec['folder'], f'{key}: wrong folder')
        for actor in row.get('actors', []):
            claim(key, 'actor', actor)
            need(key, f'arc/enemy/{actor}.arc')
        for table in row.get('tables', []):
            need(key, f'mhgu_de/{table}.bin')
        for slot in row.get('armor', []):
            claim(key, 'armor', slot)
            for gender in 'mf':
                for piece in ('helm', 'body', 'arm', 'wst', 'leg'):
                    need(key, f'arc/player/com/{gender}/{slot:03}/{piece}.arc')
        for model in row.get('weapons', []) + row.get('retired', []):
            claim(key, 'weapon', model)
            need(key, f'arc/weapon/{model}.arc')
    for n, (key, *_) in entries.items():
        if key in reg and n not in expected:
            m = re.search(r'/stage/.*?m(\d\d)(?:d/|_|\.arc)', n)
            require(m and ids.get(('stage', int(m[1]))) == key, f'unallocated resource {n}')
    require(sum(k == 'quest' for k, v in ids) == 49, 'expected 49 port quests')


def checked_path(path):
    # Do not follow a redirected output tree into the input dump or a different checkout.
    require(path.resolve() == path, f'redirected output path {path}')
    return path


def source_path(given):
    if given:
        return Path(given).expanduser().resolve(strict=True)
    if os.environ.get('PREWATER_ZIP'):
        return Path(os.environ['PREWATER_ZIP']).expanduser().resolve(strict=True)
    note = DUMP / 'source.txt'
    if note.is_file():
        return Path(note.read_text(encoding='utf-8')).resolve(strict=True)
    return DUMP / 'input.zip'


def install(lock, selected, source):
    missing = {}
    for n, (_, path, size, h) in selected.items():
        checked_path(path)
        if path.exists():
            require(path.is_file() and path.stat().st_size == size and digest(path) == h,
                    f'local change at {path}. Move it aside to restore. No files overwritten.')
        else:
            missing[n] = (path, size, h)
    if not missing:
        print('All selected files are already present and verified.')
        return
    inp = source_path(source)
    require(inp.is_file(), f'provide the original ZIP after build or place it at {inp}')
    # Check paths and individual members so a repacked copy with different ZIP metadata also works.
    with zipfile.ZipFile(inp) as archive:
        members = [m for m in archive.infolist() if not m.is_dir()]
        names = {m.filename: m for m in members}
        prefix = lock['folder'] + '/'
        require(len(names) == len(members) and set(names) == {prefix + row[1] for row in lock['files']},
                f'{inp}: layout differs from the expected PreWater v4 release')
        for _, n, size, _ in lock['files']:
            require(names[prefix + n].file_size == size, f'{n}: size differs from the release')
        exact = digest(inp) == lock['sha256']
        if not exact:
            for _, n, _, h in lock['files']:
                with archive.open(prefix + n) as f:
                    require(sha(f) == h, f'{n}: different input file')
        for n, (path, size, h) in missing.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            try:
                with archive.open(prefix + n) as inp_file, path.open('xb') as dest:
                    shutil.copyfileobj(inp_file, dest, 1024**2)
                require(path.stat().st_size == size and digest(path) == h, f'copy failed for {n}')
            except FileExistsError:
                raise
            except BaseException:
                path.unlink(missing_ok=True)
                raise
    if source:
        note = checked_path(DUMP / 'source.txt')
        note.parent.mkdir(parents=True, exist_ok=True)
        if not note.exists():
            with note.open('x', encoding='utf-8') as f:
                f.write(str(inp))
    print(f'Imported {len(missing)} files. Verified {len(selected)} files.')


def check(selected, allow_edits=False):
    changes = []
    for n, (owner, path, size, h) in selected.items():
        require(checked_path(path).is_file(), f'{path.relative_to(ROOT)} is missing. Run prewater build.')
        if path.stat().st_size != size or digest(path) != h:
            changes.append(n)
    if changes:
        for n in changes[:20]:
            print('Changed:', n)
        require(allow_edits, f'{len(changes)} file(s) differ. Review and use package --allow-edits to keep them.')
    print(f'{len(selected)} files checked, {len(changes)} changed.')
    return changes


def package(lock, entries, out, split, edits, label="PreWater-v4"):
    changes = check(entries, edits)
    groups = [[]]
    count = 0
    for n, (_, path, _, _) in entries.items():
        size = path.stat().st_size
        if split and count + size > LIMIT:
            require(size <= LIMIT, f'{path}: larger than the split limit')
            groups.append([])
            count = 0
        groups[-1].append((n, path))
        count += size
    out = out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out) as tmp:
        ready = []
        for i, group in enumerate(groups, 1):
            suffix = f'-{i:02}-of-{len(groups):02}' if split else ''
            name = f'{label}{suffix}.zip'
            require(not (out / name).exists(), f'{out / name} exists. Choose another output directory.')
            dest = Path(tmp) / name
            with zipfile.ZipFile(dest, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as arc:
                for n, path in group:
                    arc.write(path, lock['folder'] + '/' + n)
            if split:
                require(dest.stat().st_size < 2**31, f'{name} exceeds the GitHub release size limit')
            with zipfile.ZipFile(dest) as arc:
                for n, path in group:
                    with arc.open(lock['folder'] + '/' + n) as f:
                        require(sha(f) == (digest(path) if n in changes else entries[n][3]), f'{n}: ZIP readback failed')
            ready.append(dest)
        for path in ready:
            path.rename(out / path.name)
            print('Verified:', out / path.name)


def steps_for(key):
    import steps
    commands = [
        ('import', 'Restore missing files from the PreWater ZIP',
         lambda: [steps.py(__file__, 'build', '--only', key)]),
        ('check', 'Check every file against the release digests',
         lambda: [steps.py(__file__, 'check', '--only', key)])]
    if paths.package_toml(key).get('code') and sys.argv[1:]:
        # Explicit step only. A normal import still needs just Python.
        commands.append(('em', 'Compile the package EM sources with Clang',
                         lambda: [steps.py('module/build.py', 'prewater', 'em', '--only', key)]))
        if key == 'great_baggi':
            commands.append(('baggi', 'Rebuild small Baggi resources and encounters from the Tundra import',
                             lambda: [steps.py('module/build.py', 'prewater', 'em', '--baggi')]))
    steps.main(key, commands)


def main(args=None):
    args = sys.argv[1:] if args is None else args
    if args[:1] == ['mh3uv3']:
        import prewater_mh3uv3
        return prewater_mh3uv3.main(args[1:])
    if args[:1] == ['jhen']:
        import prewater_jhen
        return prewater_jhen.main(args[1:])
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('mh3uv3', help='verify the V3 release or a local install, see mh3uv3 --help')
    sub.add_parser('jhen', help='Jhen G4 V6 overlay, see jhen --help')
    sub.add_parser('catalog', help='validate package ownership and IDs without any game files')
    build = sub.add_parser('build', help='import a local PreWater ZIP without replacing local changes')
    build.add_argument('source', nargs='?')
    for cmd in (build, sub.add_parser('check', help='verify the local tree')):
        cmd.add_argument('--only', help='one package name or core')
    pkg = sub.add_parser('package', help='export the local tree as a manual-install mod')
    pkg.add_argument('output', type=Path, nargs='?', default=RELEASE)
    pkg.add_argument('--split', action='store_true', help='make independent ZIPs below the GitHub release limit')
    pkg.add_argument('--allow-edits', action='store_true', help='include modifications to existing paths')
    opts = parser.parse_args(args)
    try:
        lock, entries = tables()
        if opts.command == 'catalog':
            print(f'{len(entries)} paths, {len(Counter(r[0] for r in entries.values()))} owners, 49 complete port quest bundles.')
            print('For Jhen, Hallowed Jhen and Great Desert Night, run python tools/release.py prewater jhen catalog')
        elif opts.command == 'package':
            package(lock, entries, opts.output, opts.split, opts.allow_edits)
        else:
            if opts.only:
                entries = {n: r for n, r in entries.items() if r[0] == opts.only}
                require(entries, f'unknown or empty package {opts.only}')
            if opts.command == 'build':
                install(lock, entries, opts.source)
            else:
                check(entries)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile, RuntimeError) as exc:
        parser.error(str(exc))
    return 0


if __name__ == '__main__':
    sys.exit(main())
