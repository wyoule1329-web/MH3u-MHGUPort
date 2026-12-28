"""Check the packed v3 release against the two working input archives."""
from pathlib import Path
import sys
from struct import unpack_from as unpack
from zipfile import ZipFile
from zlib import decompress
from repair import TARGETS, ARCHIVE, source, BALEFUL, tag
from manifest import resources, manifest, dependencies


def table(blob):
    assert unpack('<4sHHI',blob)==(b'ARC\0',17,672,0)
    for i in range(672):
        key,kind,size,flags,pos=unpack('<64s4I',blob,12+80*i)
        assert flags>>29==2
        yield key,kind,flags,blob[pos:pos+size]


def check(before,after):
    r0,r1=list(table(before)),list(table(after))
    assert [i for i in range(672) if r0[i]!=r1[i]]==[5]
    assert r0[5][:3]==r1[5][:3]
    orig,m=decompress(r0[5][3]),decompress(r1[5][3])
    # Only the old alternate's own header, parameter allocation and
    # animation allocation may be edited.
    assert len(orig)==len(m)==9212
    assert all(x==y or 800<=i<860 or 0x1110<=i<0x1450 or i>=0x2240
               for i,(x,y) in enumerate(zip(orig,m)))
    primary=unpack('<15I',m,560)
    old=unpack('<15I',orig,800)
    fixed=unpack('<15I',m,800)
    assert old[3]==0xd3b1d18e and fixed[3:6]==primary[3:6]==(0x62b2d186,0xb81391b9,0x108cf1c2)
    assert fixed[1]==old[1] and fixed[6]==0x208dc020 and fixed[7:12]==primary[7:12]
    assert old[13:]==fixed[13:]==(0x1110,0x2240)
    assert m[0x1110:0x1450]==m[0x410:0x750]
    assert unpack('<4f',m,0x1110+384)==(1.,1.,1.,1.)
    assert unpack('<II',m,0x1110+13*12+4)==(4,0xcd06f371)
    # Independent check against the user package's old clip names, lengths,
    # loop flags and frame domain, including the end key of each clip.
    count=0
    assert unpack('<I',m,0x2240)==(5,)
    for j in range(5):
        at=0x2240+unpack('<I',m,0x2244+j*4)[0]
        duration,flags,cb,name,track=unpack('<5I',m,at)
        assert cb==0 and flags in (4,5) and at+20==0x2240+track
        if j<3:
            a=0x2240+unpack('<I',orig,0x2244+j*4)[0]
            n,f,_,key=unpack('<4I',orig,a)
            assert (duration,flags&1,name)==(n,f&1,key)
        else:
            assert name==tag('G2R' if j==4 else 'G2N')
        # Every attack clip is a stationary diffuse-map selection.
        # Only the private rage selector requests the alternate skin.
        tid = 1 if j==4 else 4
        assert unpack('<IBBH4I',m,at+20)==(0xcd06f371,3,2,0,0,tid,duration,tid)
        if j<3: count+=duration+1
    assert count==243
    all_keys=resources(after)
    shell=manifest(decompress(r1[649][3]))
    assert set(shell)<=all_keys.keys() and not dependencies(all_keys,shell)[1]
    assert not dependencies(all_keys,all_keys)[1]
    print('PASS 671/672 compressed streams identical. Only the material library changed.')
    print('PASS alternate matches primary skin shading. All 243 attack clip samples including endpoints select calm.')
    print('PASS independent rage clip and all',len(shell),'projectile resources.')


if __name__=='__main__':
    base=Path(sys.argv[1])
    alt=Path(sys.argv[2]) if len(sys.argv)>2 else base
    with ZipFile(Path('dist')/ARCHIVE) as z:
        assert z.namelist()==list(TARGETS) and z.testzip() is None
        for k in TARGETS:
            print(k)
            check(source(alt if k==BALEFUL else base,k),z.read(k))
