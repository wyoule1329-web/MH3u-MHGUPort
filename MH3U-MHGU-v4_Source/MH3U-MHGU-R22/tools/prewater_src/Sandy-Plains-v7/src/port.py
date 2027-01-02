"""GU archive and quest checks shared with the previous build."""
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


def write(z, name, data):
    entry = zipfile.ZipInfo(ROOT+name)
    entry.external_attr = 0o100644 << 16
    z.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=8)


