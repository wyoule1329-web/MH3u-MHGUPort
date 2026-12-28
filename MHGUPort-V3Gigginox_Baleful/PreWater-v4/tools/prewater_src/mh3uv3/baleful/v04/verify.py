"""Check the installer and prove that ordinary attack shapes are unchanged."""
from sweepfix import ARCHIVE,BASE,REGULAR,BALEFUL,MOD,checked,TABLE,FRONT,REAR
from pathlib import Path
from zipfile import ZipFile
from struct import unpack_from
from manifest import resources,manifest,dependencies
from hashlib import sha256


def parse_hts(data):
    assert data[:4]==b'HTS\0' and unpack_from('<I',data,8)==(32,)
    result=[]
    for i in range(32):
        n,p=unpack_from('<II',data,16+i*8)
        assert 272<=p<=len(data) and p+n*48<=len(data)
        result.append(data[p:p+n*48])
    return result


def inspect_archive(before,after):
    orig,final=resources(before),resources(after)
    assert len(orig)==len(final)==672 and orig.keys()==final.keys()
    assert [orig[k][0] for k in orig if orig[k]!=final[k]]==[650,651]
    rows=lambda table: {j:d for j,_,d in table.values()}
    a,b=rows(orig),rows(final)
    assert a[650][:16]==b[650][:16]
    xs,ys=parse_hts(a[651]),parse_hts(b[651])
    assert [i for i in range(32) if xs[i]!=ys[i]]==[14,29]
    assert all(len(ys[j])==4*48 for j in (14,29))
    n,=unpack_from('<I',a[650],8)
    for i in range(n):
        p=16+32*i
        old,new=a[650][p:p+32],b[650][p:p+32]
        assert new==old[:25]+bytes([24 if i in (40,52) else old[25]])+old[26:]
        assert new[25] not in (14,29) and xs[old[25]]==ys[new[25]]
    assert not dependencies(final,manifest(b[649]))[1] and not dependencies(final,final)[1]
    print('PASS',n-1,'ordinary attack records and terminator resolve to original shapes. 670 unchanged resources.')


def inspect_module(before,after):
    for data in (before,after):
        for k in range(3):
            p,_,sz=unpack_from('<3I',data,16+k*16)
            assert sha256(data[p:p+sz]).digest()==data[160+k*32:192+k*32]
    assert len(before)==len(after)
    changes=[j for j in range(len(after)) if before[j]!=after[j] and j not in range(160,192)]
    assert changes==[TABLE+12*i+6 for i in range(3,7)]
    assert all((before[j],after[j])==(4,14) for j in changes)
    for i,(slot,window) in enumerate({**FRONT,**REAR}.items()):
        original=unpack_from('<12B',after,TABLE+12*i)
        values=(62,14,14,25,40,1,2) if slot in REAR else (4,29,29,30,50,2,2)
        assert original==(slot,*window,*values)
    print('PASS four lead-tail shape selectors and module section checksum updated. No change to timing, power or instructions.')


if __name__=='__main__':
    import sys
    base=Path(sys.argv[1])
    module=Path(sys.argv[2]) if len(sys.argv)>2 else base
    with ZipFile(Path('dist')/ARCHIVE) as z:
        assert z.testzip() is None and sorted(z.namelist())==sorted(BASE)
        for k in (REGULAR,BALEFUL):
            print(k)
            inspect_archive(checked(base,k),z.read(k))
        inspect_module(checked(module,MOD),z.read(MOD))
