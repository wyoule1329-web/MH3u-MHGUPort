"""Audit the PreWater Phase 2 series or reproduce it with private reference archives."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import zipfile

from prewater import ROOT, LOCK, require, tables
from prewater_src.prewater_v1 import STAGES, V3, v2_lock, v3_lock

SRC = ROOT / 'tools/prewater_src'
COUNTS = (117, 3, 14, 16, 2)


def sequence():
    tables()
    current = v3_lock(LOCK)
    require(current['sha256'] == V3, 'Expected the Phase 2e source ZIP checksum')
    old = v2_lock(LOCK)
    prefix = old['folder'] + '/'
    hashes = {prefix + name: sha for _, name, _, sha in old['files']}
    final = {prefix + name: sha for _, name, _, sha in current['files']}
    require(len(hashes) == len(final) == 5489, 'Wrong archive size')
    changed = {key for key in hashes if hashes[key] != final[key]}
    require(len(changed) == 134, 'Expected 134 updated files')
    previous = 'v2'
    expected = {}
    for stage, count in zip(STAGES, COUNTS, strict=True):
        delta = json.loads((SRC / stage / 'manifest.json').read_text(encoding='utf-8'))
        require(len(delta) == count, f'Wrong file count in {stage}')
        for name, row in delta.items():
            require(name in changed and hashes[name] == row[previous], f'Wrong predecessor for {stage}/{name}')
            hashes[name] = row[stage.lower()]
        expected[stage] = {name: hashes[name] for name in delta}
        previous = stage.lower()
    require(hashes == final, 'Phase 2e does not match the imported archive')
    print('Checked all five Phase 2 updates and 134 changed paths against 5,489 catalog entries.')
    return expected


def verify(directory, stage, expected):
    archives = ([directory / 'PreWater-Phase2.zip'] if stage == 'Phase2' else
                sorted(directory.glob('[1-9]-*.zip')))
    actual = {}
    for archive in archives:
        with zipfile.ZipFile(archive) as z:
            for info in z.infolist():
                name = info.filename
                require(name in expected and name not in actual, f'Unexpected or duplicate {name} in {stage}')
                with z.open(info) as f:
                    actual[name] = hashlib.file_digest(f, 'sha256').hexdigest()
    require(actual == expected, f'{stage} files differ from the recorded build')
    print(f'{stage} verified {len(actual)} output files across {len(archives)} archives.')
    return archives


def rebuild(args, steps):
    # Keep the old NoSwim member names in historical layers. The current
    # importer and package builder both preserve the new archive root.
    source, gu, mh3u = (p.resolve(strict=True) for p in (args.v2, args.gu, args.mh3u))
    base = args.output.resolve()
    require(base.is_relative_to(ROOT / 'dump'), 'Choose a fresh output folder under dump/')
    base.mkdir(parents=True, exist_ok=False)
    layers = [source]
    env = {k: v for k, v in os.environ.items() if not k.startswith('PW_')}
    for stage, expected in steps.items():
        path = SRC / stage
        output = base / stage
        if stage == 'Phase2':
            cmd = ['package.py', ROOT, source, output]
        elif stage == 'Phase2b':
            cmd = ['rebuild.py', ROOT, source, layers[0], gu / 'arc/enemy/em037_00.arc', output]
        else:
            env.update(PW_PROJECT=str(ROOT), PW_GU=str(gu), PW_MH3U=str(mh3u),
                       PW_LAYERS=json.dumps([str(p) for p in layers]))
            cmd = ['package' + stage[-2:] + '.py', output]
        subprocess.run([sys.executable, '-X', 'utf8', *cmd], cwd=path, env=env, check=True)
        layers[:0] = verify(output, stage, expected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='action')
    build = subs.add_parser('rebuild', help='reproduce the five updates from V2 and local dumps')
    build.add_argument('v2', type=Path, help='Frost-era V2 installation ZIP')
    build.add_argument('gu', type=Path, help='GU nativeNX directory')
    build.add_argument('mh3u', type=Path, help='MH3U directory containing arc/')
    build.add_argument('output', type=Path, help='new directory under dump/')
    subs.add_parser('verify', help='check existing update ZIPs').add_argument('output', type=Path)
    opts = parser.parse_args()
    try:
        steps = sequence()
        if opts.action == 'rebuild':
            rebuild(opts, steps)
        elif opts.action == 'verify':
            for stage, expected in steps.items():
                verify(opts.output / stage, stage, expected)
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError, zipfile.BadZipFile) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
