"""Verify this MH3U port snapshot, rebuild it on Definitive 6.0.1, or create the single-file fix."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import struct
import zipfile
import zlib

BASE = '5a020ec73150b590fdfaed124abb1d5568e26bafbe424d5819f71aa64348deea'
PORT = '52cd13217223964a733b67d66955d1b80ae0ed9b6e98d00c6a51861a2d2978c5'
ROOT = 'MHGU Definitive Edition-MH3uPort/'
NX = 'romfs/nativeNX/'
FIX = NX + 'loc/quest/questLink/questLink_0011158.qdl'
OLD = '0d0e8d5f18d31850cc43b35481f1d514f7e3a9c3fca6f237e9c3c986ab1ea15d'
NEW = '3896b2e6d372f3301e86f7cd81b28f948e88150bc90a70c800a77247e98eebc1'
LANGS = 'eng fre ger ita spa chS chT'.split()
QUESTS = [11156,11157,11158,11159,11198,11295,11296,11297,11298,11299]


def check(condition, message):
    if not condition:
        raise ValueError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def index(z):
    files = {}
    roots = set()
    for info in z.infolist():
        if info.is_dir():
            continue
        prefix, name = info.filename.split('/', 1)
        roots.add(prefix)
        check(name not in files and not set(name.split('/')) & {'', '.', '..'}
              and '\\' not in name and ':' not in name, f'Invalid or duplicate path {name}')
        files[name] = info
    check(len(roots) == 1, 'Expected one mod folder per ZIP')
    return files


def arc(data):
    magic, version, count = struct.unpack_from('<4sHH', data)
    check(magic == b'ARC\0' and version == 17, 'Expected an ARC v17 file')
    for i in range(count):
        raw, kind, size, flags, offset = struct.unpack_from('<64sIIII', data, 12+i*80)
        name = raw.split(b'\0')[0].decode().replace('\\','/')
        check(12+count*80 <= offset <= len(data)-size, 'Bad offset for '+name)
        payload = zlib.decompress(data[offset:offset+size])
        check(len(payload) == flags & 0xffffff, 'Bad size for '+name)
        yield name, kind, payload


def check_links(link, keys):
    check(len(link) == 308, 'Unexpected QDL length')
    missing = []
    for offset in range(8, 308, 20):
        kind, raw = struct.unpack_from('<I16s', link, offset)
        name = raw.split(b'\0')[0].decode()
        if offset == 288:
            name = 'questPlus_' + name
        if (kind,name) not in keys:
            missing.append(name)
    return missing


def quest(read, number, original=False):
    q = f'{number:07d}'
    resources = {}
    keys = set()
    for name, kind, data in arc(read(NX+f'loc/arc/quest/q{q}.arc')):
        check(name not in resources, 'Duplicate resource '+name)
        resources[name] = data
        keys.add((kind, name.split('/')[-1]))
    ext = f'loc/quest/questData/questData_{q}'
    qdl = f'loc/quest/questLink/questLink_{q}'
    paths = {ext:'.ext', qdl:'.qdl'}
    for lang in LANGS:
        paths[f'{lang}/quest/questData/questData_{q}_{lang}'] = '.gmd'
    for path, suffix in paths.items():
        loose = read(NX+path+suffix)
        if original and NX+path+suffix == FIX:
            check(sha(loose) == OLD and sha(resources[path]) == NEW, 'Unexpected Jade Barroth files')
            check(check_links(loose, keys) == ['rem_230156'], 'Unknown reward mismatch')
        else:
            check(loose == resources[path], 'Loose/packed mismatch in '+path)
    check(not check_links(resources[qdl], keys), 'Unresolved QDL reference in '+q)
    check(struct.unpack_from('<I',resources[ext],12)[0] == number, 'Wrong quest ID '+q)
    fields = resources[f'eng/quest/questData/questData_{q}_eng'].split(b'\0')
    return [q,fields[-8].decode(),fields[-4].decode().replace('\r\n',' '),
            fields[-2].decode(),len(paths),15]


def replacement(read):
    quest(read, 11158, original=True)
    packed = dict((name, data) for name, _, data in arc(read(NX+'loc/arc/quest/q0011158.arc')))
    fixed = packed[FIX[len(NX):-4]]
    check(read(FIX).replace(b'rem_230156',b'rem_jade2\0') == fixed, 'Unexpected additional changes')
    return fixed


def write(z, name, data):
    entry = zipfile.ZipInfo(ROOT+name)
    entry.external_attr = 0o100644 << 16
    z.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=1)


def table(path, header, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def build(base, port, out):
    check(digest(base) == BASE, 'Wrong Definitive 6.0.1 ZIP')
    check(digest(port) == PORT, 'Wrong existing port ZIP')
    out.mkdir(parents=True, exist_ok=False)
    result = out/'MH3U-Port-fixed.zip'
    delta = out/'Crown-of-Frost-fix.zip'
    changes, hashes, quests = [], {}, []
    arcs = entries = unchanged = changed = added = 0
    with zipfile.ZipFile(base) as bz, zipfile.ZipFile(port) as pz:
        b, p = index(bz), index(pz)
        check(b.keys() <= p.keys(), 'Missing Definitive files')
        def read(name):
            return pz.read(p[name])
        fixed = replacement(read)
        for number in QUESTS:
            quest(read, number, original=True)
        manifest = json.loads(read('mhgu-de-install.json'))
        tracked = {r['path']:r for pkg in manifest['packages'].values() for r in pkg['files']}
        check(tracked.keys() == b.keys(), 'Installer file list differs from base')
        with zipfile.ZipFile(delta,'x') as dz:
            write(dz, FIX, fixed)
        with zipfile.ZipFile(result,'x') as z:
            for name in sorted(p):
                data = read(name)
                source_hash = sha(data)
                base_hash = ''
                if name in b:
                    stock = bz.read(b[name])
                    base_hash = sha(stock)
                    check(base_hash == tracked[name]['sha256'], 'Installer hash differs from base '+name)
                    if stock == data:
                        unchanged += 1
                        data = stock
                        status = 'same'
                    else:
                        changed += 1
                        status = 'changed'
                else:
                    added += 1
                    status = 'added'
                if name == FIX:
                    data = fixed
                hashes[name] = sha(data)
                if status != 'same':
                    changes.append([name,status,len(data),base_hash,source_hash,hashes[name]])
                    if name.endswith('.arc'):
                        arcs += 1
                        entries += sum(1 for _ in arc(data))
                write(z, name, data)
    with zipfile.ZipFile(result) as z:
        files = index(z)
        check(files.keys() == hashes.keys(), 'Incomplete output')
        def rebuilt(name):
            return z.read(files[name])
        for name, expected in hashes.items():
            check(sha(rebuilt(name)) == expected, 'Output mismatch '+name)
        for number in QUESTS:
            quests.append(quest(rebuilt,number))
    with zipfile.ZipFile(delta) as z:
        check(z.namelist() == [ROOT+FIX] and sha(z.read(ROOT+FIX)) == NEW, 'Invalid fix ZIP')
    table(out/'changes.csv', ['path','vs_base','bytes','base_sha256','original_port_sha256','fixed_sha256'], changes)
    table(out/'quests.csv', ['quest','title','objective','subquest','files_matched','links_resolved'], quests)
    (out/'files.sha256').write_text(''.join(f'{h}  {ROOT}{n}\n' for n,h in hashes.items()),encoding='utf-8')
    summary = dict(unchanged=unchanged,changed=changed,added=added,total=len(hashes),
                   port_arcs=arcs,arc_members=entries,quests=len(quests),corrected=FIX,
                   build_sha256=digest(result),fix_sha256=digest(delta))
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(summary,indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    full = commands.add_parser('build',help='Requires both original ZIPs and a new output directory')
    full.add_argument('base',type=Path)
    full.add_argument('port',type=Path)
    full.add_argument('output',type=Path)
    verify = commands.add_parser('check',help='Validate ten quests in a corrected mod ZIP')
    verify.add_argument('zip', type=Path)
    patch = commands.add_parser('fix',help='Create the one-file overlay from the original port ZIP')
    patch.add_argument('port',type=Path)
    patch.add_argument('output',type=Path)
    args = parser.parse_args()
    if args.command == 'build':
        build(args.base,args.port,args.output)
    elif args.command == 'check':
        with zipfile.ZipFile(args.zip) as z:
            files = index(z)
            for number in QUESTS:
                print(*quest(lambda name:z.read(files[name]),number)[:2], 'OK')
    else:
        with zipfile.ZipFile(args.port) as z:
            files = index(z)
            fixed = replacement(lambda name:z.read(files[name]))
        with zipfile.ZipFile(args.output,'x') as z:
            write(z,FIX,fixed)
        print('Created',args.output)


if __name__ == '__main__':
    main()
