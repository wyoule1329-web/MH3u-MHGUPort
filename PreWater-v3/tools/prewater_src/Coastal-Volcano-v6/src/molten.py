"""Build the private quest copy of GU Uroktor from the supplied Switch ARC."""
from pathlib import Path
from hashlib import sha256
import struct
from port import arc
from build import pack
BASE=Path('scratch/gu/nativeNX/arc/enemy/ems040_00.arc')
ALIAS='arc/enemy/ems040_13.arc'
EFL=0x6d5ae854
# Per native EFL select only the warm splash, glowing ring and ember units.
# Exclude both colors of the cm202_022_g rock, even in group 8, and the
# flat cm101_000 cloud. No shared template or resource is overwritten.
KEEP={1:[10,11,12,14],4:[10,11,12,14],5:[13,14,17,19],6:[15,16,19,21]}
SLOTS={('c',1,0):4,('c',1,5):1,('c',1,6):1,
       ('c',1,40):6,('c',1,41):6,('c',1,42):6,('u',2,1400):5}
def origin(i):return 'effect/cm/cm202_%03d'%i
def private(i):return 'effect/cm/cv042_%03d'%i

def narrow(data,family):
    magic,version,size,fps,n,m=struct.unpack_from('<4sIIfHH',data)
    assert magic==b'EFL\0' and version==0x20120306 and size==len(data)-48
    rows=[struct.unpack_from('<4I',data,48+16*i) for i in range(n)]
    tails=struct.unpack_from(f'<{m}I',data,48+16*n)
    extra=struct.unpack_from('<I',data,44)[0]
    offsets=sorted({w>>8 for row in rows for w in row if w>>8}|set(tails)|{size,extra or size})
    end=dict(zip(offsets,offsets[1:]))
    take=[rows[i] for i in KEEP[family]]
    wanted={w>>8 for row in take for w in row}|set(tails)
    if extra:wanted.add(extra)
    assert 0 not in wanted and all(end[t]-t in (112,176) for t in tails)
    heads={row[0]>>8 for row in take}
    # Rebuild the offset table. Each block uses its own relative offsets.
    # Keep GU's full transform table and optional footer at header +44.
    payload=bytearray((len(take)*16+4*m+15)&~15)
    rel={}
    for pos in sorted(wanted):
        block=bytearray(data[48+pos:48+end[pos]])
        assert len(block)%16==0 and len(payload)%16==0
        if pos in heads:
            assert len(block)==192 and struct.unpack_from('<I',block,4)[0]==8
            # GU's all-terrain mask. Only molten elements exist in this list.
            struct.pack_into('<I',block,4,0xffffffff)
        rel[pos]=len(payload)
        payload.extend(block)
    for i,row in enumerate(take):
        struct.pack_into('<4I',payload,16*i,*[(rel[w>>8]<<8)|(w&255) for w in row])
    struct.pack_into(f'<{m}I',payload,len(take)*16,*[rel[t] for t in tails])
    header=bytearray(data[:48])
    struct.pack_into('<I',header,8,len(payload))
    struct.pack_into('<H',header,16,len(take))
    if extra:struct.pack_into('<I',header,44,rel[extra])
    return bytes(header+payload)

def redirect(name,data,seen):
    result=bytearray(data)
    assert struct.unpack_from('<4sI',data)==(b'PEL\0',15)
    pos=8
    for group in range(3):
        count=struct.unpack_from('<I',data,pos)[0];pos+=4
        for _ in range(count):
            ln=data[pos];start=pos+1
            pos+=ln+3
            slot=struct.unpack_from('<H',data,pos+48)[0]
            tag=(name[-1],group,slot)
            if tag in SLOTS:
                i=SLOTS[tag]
                assert tag not in seen
                seen.add(tag)
                assert data[start:start+ln].decode().replace(chr(92),'/')==origin(i)
                result[start:start+ln]=private(i).replace('/',chr(92)).encode()
                if i==6:
                    # Motion contacts 40..42 omit the ring and spark bits.
                    old=struct.unpack_from('<I',data,pos+72)[0]
                    assert old in (0xd3c00,0x92c00)
                    struct.pack_into('<I',result,pos+72,old|0x8200)
                # Suppress the common terrain colour lerp on these contacts.
                result[pos+0x70]=0
            pos+=160
    assert pos==len(data)==len(result)
    return bytes(result)

def build():
    source=BASE.read_bytes()
    assert sha256(source).hexdigest()=='807956bb45ddc50022cbbff903360c91dca6780809fdb26afa0d11d2521ab72a'
    out=[];seen=set();made=set()
    for n,t,b in arc(source):
        if b[:4]==b'PEL\0':b=redirect(n,b,seen)
        out.append((n,t,b))
        for i in KEEP:
            if n==origin(i) and t==EFL:
                out.append((private(i),t,narrow(b,i)));made.add(i)
    assert seen==set(SLOTS) and made==set(KEEP)
    print('Uroktor',len(seen),'contacts',len(made),'private effect lists in',ALIAS)
    return pack(out)
