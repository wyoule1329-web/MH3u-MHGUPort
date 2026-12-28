"""Repair the Gigginox projectile resource list. Only Python's standard library is needed."""
import argparse, hashlib, io, json, re, struct, zipfile, zlib
from pathlib import Path
from collections import defaultdict

BOSS = 'romfs/nativeNX/arc/enemy/em003_12.arc'
EXPECTED = '971b04c40d35a84803e9862bc9bc8bb176d074914a44a2e74cb2f3fe84369faf'
UPDATE = 'Gigginox-G2-v18-to-v19.zip'
SHELL = r'arc\shell\em\em003_00_shell'
BROOD = r'effect\base\gnx03_brood'
OLD = r'effect\base\em003_00_000'
VENOM = r'effect\em\em003\gnx10_gas'
TEX, MRL, MOD, EFL, PEL, ARCS = 0x241f5deb,0x2749c8a8,0x58a15856,0x6d5ae854,0x5a525c16,0x73850d05
DIR = struct.Struct('<64sIIII')
PAIR = struct.Struct('<II')
HEADER = struct.Struct('<4sHHI')
PATH = re.compile(rb'(?:effect|enemy|sound|shell)\\[0-9A-Za-z_+\\./-]+')

def digest(b):
    return hashlib.sha256(b).hexdigest()

def key(name, kind):
    return zlib.crc32(name.encode('ascii')) ^ 0xffffffff, kind

def resources(blob):
    magic,ver,n,reserved=HEADER.unpack_from(blob)
    assert (magic,ver,reserved)==(b'ARC\0',17,0)
    p=(12+n*80+32767)&~32767
    out={}
    for i in range(n):
        name,kind,size,flags,offset=DIR.unpack_from(blob,12+80*i)
        name=name.partition(b'\0')[0].decode('ascii')
        assert flags>>29==2 and offset==p and 0<size<=len(blob)-offset
        obj=zlib.decompressobj()
        data=obj.decompress(blob[p:p+size])+obj.flush()
        assert obj.eof and not obj.unused_data and not obj.unconsumed_tail
        assert len(data)==flags&0x1fffffff and key(name,kind) not in out
        out[key(name,kind)]=(i,name,data)
        p+=size
    assert p==len(blob)
    return out

def manifest(data):
    magic,ver,n,pad=HEADER.unpack_from(data)
    assert magic==b'ARCS' and ver==17 and len(data)==12+8*n
    ids=list(PAIR.iter_unpack(data[12:]))
    assert len(set(ids))==n
    return ids

def dependencies(rows, members):
    # Search the path fields in the assets themselves as a second check.
    # A shared base name references both material and model in this archive.
    table=defaultdict(list)
    for k,(_,name,_) in rows.items():
        table[name].append(k)
    count=0
    ext=set()
    for k in members:
        if k not in rows: continue
        for item in PATH.finditer(rows[k][2]):
            name=item.group().decode('ascii')
            assert name in table, (k,name)
            count+=1
            ext.update(table[name])
    return count,ext-set(members)

def replace_member(blob,index,data):
    # Retain the other 671 zlib streams verbatim, including their compression settings.
    n=HEADER.unpack_from(blob)[2]
    entry=12+80*index
    _,_,old_size,old_flags,pos=DIR.unpack_from(blob,entry)
    stream=zlib.compress(data,9)
    delta=len(stream)-old_size
    buff=bytearray(blob[:pos]+stream+blob[pos+old_size:])
    struct.pack_into('<II',buff,entry+68,len(stream),(old_flags&0xe0000000)|len(data))
    for j in range(index+1,n):
        a=12+80*j+76
        struct.pack_into('<I',buff,a,struct.unpack_from('<I',blob,a)[0]+delta)
    return bytes(buff)

def repair(blob):
    if digest(blob)!=EXPECTED:
        raise ValueError('Expected em003_12.arc from the working v18 installation (unchanged from v17).')
    rows=resources(blob)
    sk=key(SHELL,ARCS)
    idx,_,data=rows[sk]
    old=manifest(data)
    wrong=[key(OLD+'_HQ_NOMIP',TEX),key(OLD,MRL),key(OLD,MOD)]
    correct=[key(BROOD+'_HQ_NOMIP',TEX),key(BROOD,MRL),key(BROOD,MOD)]
    gas=key(VENOM,EFL)
    assert len(rows)==672 and idx==649 and len(old)==427
    assert old[49:52]==wrong and set(old)-rows.keys()==set(wrong)
    assert [rows[k][0] for k in correct+[gas]]==[371,372,373,399]
    assert dependencies(rows,old)[1]==set(correct[1:]+[gas])
    assert rows[old[99]][0]==400 and old[99][1]==PEL
    assert rows[old[99]][2].count(VENOM.encode())==2
    assert not set(correct+[gas])&set(old)
    print('PASS v18 has three unresolved shell keys. The two venom cues also reference a file outside this list.')
    new=old.copy()
    new[49:52]=correct
    new.insert(99,gas)
    assert not set(new)-rows.keys()
    assert [rows[x][0] for x in new[49:52]]==[371,372,373]
    assert [rows[x][0] for x in new[99:101]]==[399,400]
    fixed=data[:6]+struct.pack('<H',len(new))+data[8:12]+b''.join(PAIR.pack(*x) for x in new)
    assert manifest(fixed)==new
    return replace_member(blob,idx,fixed)

def verify(before,after):
    a,b=resources(before),resources(after)
    sk=key(SHELL,ARCS)
    assert list(a)==list(b) and len(b)==672
    assert [x for x in a if a[x]!=b[x]]==[sk]
    for i in range(len(a)):
        p=12+80*i
        def block(blob):
            _,_,size,_,start=DIR.unpack_from(blob,p)
            return (blob[p:p+76],blob[start:start+size])
        if i!=a[sk][0]: assert block(before)==block(after)
    print('PASS Only the shell list changed. All 671 other compressed resources are identical.')
    old=manifest(a[sk][2])
    new=manifest(b[sk][2])
    assert len(new)==428 and old[:49]==new[:49] and old[52:99]==new[52:99] and old[99:]==new[100:]
    assert not set(new)-b.keys()
    assert [b[x][0] for x in new[49:52]]==[371,372,373]
    assert [b[x][0] for x in new[99:101]]==[399,400]
    count,extra=dependencies(b,new)
    assert not extra
    assert set(x for x in b if x[1]==EFL) <= set(new)
    print(f'PASS 428/428 unique shell keys resolve locally. All {count} detected nested paths in that list resolve inside it.')
    n,extra=dependencies(b,b)
    assert not extra
    print(f'PASS All {n} detected resource path strings in the full boss archive resolve.')

def get(root):
    if root.is_dir(): return (root/BOSS).read_bytes()
    if root.suffix.lower()=='.zip':
        with zipfile.ZipFile(root) as z:
            if z.namelist().count(BOSS)!=1: raise ValueError('ZIP must contain the v17 boss archive at '+BOSS)
            return z.read(BOSS)
    return root.read_bytes()

def main():
    if not __debug__: raise SystemExit('Run with assertions enabled, without -O.')
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base',type=Path,required=True,help='Working mod root, boss ARC, or v16-to-v17 update ZIP')
    parser.add_argument('--out',type=Path,required=True,help='New release directory')
    p=parser.parse_args()
    if p.out.exists(): parser.error('Use a new output directory')
    orig=get(p.base)
    updated=repair(orig)
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:
        info=zipfile.ZipInfo(BOSS)
        info.create_system=3
        info.external_attr=0o100644<<16
        z.writestr(info,updated,compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(buf) as z:
        assert z.testzip() is None and z.namelist()==[BOSS]
        actual=z.read(BOSS)
        assert actual==updated
        verify(orig,actual)
    print('PASS ZIP path, CRC and readback.')
    hashes={BOSS:{'v18':digest(orig),'v19':digest(actual)}}
    p.out.mkdir(parents=True)
    (p.out/UPDATE).write_bytes(buf.getvalue())
    (p.out/'upgrade.json').write_text(json.dumps(hashes,indent=2)+'\n')
    print('Update SHA-256',digest(buf.getvalue()))

if __name__=='__main__': main()
