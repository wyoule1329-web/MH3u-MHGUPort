"""Offline entry point for the MH3U port source handoff. Run with Python 3.12."""
from pathlib import Path
import argparse
import hashlib
import io
import json
import os
import sys
import zipfile

ROOT = Path(__file__).resolve().parent
sys.dont_write_bytecode = True

def load(name):
    return json.loads((ROOT / 'offline' / name).read_text(encoding='utf-8'))

def sha(path):
    with path.open('rb') as inp:
        return hashlib.file_digest(inp, 'sha256').hexdigest()

def verify_inputs():
    files = load('inputs.json')
    problems = []
    for name, (size, checksum) in files.items():
        path = ROOT / name
        if not path.is_file():
            problems.append('Missing  ' + name)
        elif path.stat().st_size != size or sha(path) != checksum:
            problems.append('Different  ' + name)
    if problems:
        print(*problems, sep='\n')
        raise SystemExit(f'{len(problems)} of {len(files)} V2 inputs need attention. See INPUTS.md.')
    print(f'Confirmed all {len(files)} V2 build inputs.')

def check_sources():
    lines = (ROOT / 'SHA256SUMS').read_text(encoding='utf-8').splitlines()
    errors = []
    count = 0
    for line in lines:
        checksum, name = line.split('  ', 1)
        path = ROOT / name
        if not path.is_file() or sha(path) != checksum:
            errors.append(name)
        elif name.endswith('.py'):
            compile(path.read_bytes(), name, 'exec')
            count += 1
    if errors:
        print(*errors, sep='\n')
        raise SystemExit(f'{len(errors)} changed or missing files.')
    print(f'Confirmed {len(lines)} checksums and compiled {count} Python files in memory.')

def verify_release(path):
    lock = load('release.json')
    if sha(path) == lock['sha256']:
        print('Exact match for the supplied NoSwim ZIP.')
        return
    with zipfile.ZipFile(path) as z:
        found = {}
        for row in z.infolist():
            if row.is_dir():
                continue
            name = row.filename.replace(chr(92), '/')
            if not name.startswith(('romfs/', 'exefs/')) and '/' in name:
                name = name.split('/', 1)[1]
            if name in found:
                raise SystemExit('Duplicate path  ' + name)
            found[name] = [row.file_size, row.CRC]
        want = {name: values[:2] for name, values in lock['files'].items()}
        diff = sorted(n for n in found.keys() | want.keys() if found.get(n) != want.get(n))
        if diff:
            for n in diff[:30]:
                print('Extra' if n not in want else 'Missing' if n not in found else 'Changed', n)
            raise SystemExit(f'{len(diff)} differences from NoSwim.')
        bad = z.testzip()
        if bad:
            raise SystemExit('CRC failed for ' + bad)
        print(f'ZIP encoding differs. All {len(found)} member sizes and CRCs match NoSwim.')

class MemoryZip(io.BytesIO):
    """The original ZIP writer also re-opens its output to check the contents."""
    def stat(self):
        return os.stat_result((0, 0, 0, 0, 0, 0, len(self.getbuffer()), 0, 0, 0))
    def read_bytes(self):
        return self.getvalue()

def build(out):
    if not __debug__:
        raise SystemExit('Run without -O so the original build assertions are active.')
    verify_inputs()
    if out is not None and out.exists():
        raise SystemExit('Choose a new output directory to protect existing builds.')
    os.chdir(ROOT)
    sys.path[:0] = [str(ROOT / d) for d in
                    ('offline', 'SandyFix', 'Subspecies', 'CartReturn',
                     'Venom4/src', 'scratch/wh', 'scratch/vh4')]
    import release as v2
    expected = load('outputs.json')
    raw = v2.build(v2.water)
    v2.swimtest(raw)
    v2.work(raw)
    v2.passboard(raw)
    bundles = [{v2.f.SUB: raw, **v2.cv()}, v2.spawns(), v2.rustmodel()]
    v2.checkdata({n: d for group in bundles for n, d in group.items()})
    if out is not None:
        out.mkdir(parents=True, exist_ok=False)
    mismatch = []
    for name, group in zip(v2.names, bundles, strict=True):
        dst = MemoryZip() if out is None else out / name
        v2.ship.write(dst, group)
        digest = hashlib.sha256(dst.read_bytes()).hexdigest()
        if digest != expected[name]:
            mismatch.append(name)
    if mismatch:
        print('Differs from original V2', *mismatch, sep='\n')
        if out is None:
            raise SystemExit(1)
    else:
        print('All three V2 archives match the published SHA-256 values.')
    if out is not None:
        print('Output directory', out)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest='action', required=True)
    subs.add_parser('check', help='check this source snapshot, without game files')
    subs.add_parser('inputs', help='check the local inputs for the V2 patch')
    subs.add_parser('replay', help='rebuild V2 in memory and compare SHA-256')
    subs.add_parser('release', help='compare a local NoSwim ZIP').add_argument('zip', type=Path)
    subs.add_parser('build', help='build the three V2 updates').add_argument('out', type=Path)
    args = parser.parse_args()
    if args.action == 'check':
        check_sources()
    elif args.action == 'inputs':
        verify_inputs()
    elif args.action == 'release':
        verify_release(args.zip)
    else:
        build(args.out.resolve() if args.action == 'build' else None)

if __name__ == '__main__':
    main()
