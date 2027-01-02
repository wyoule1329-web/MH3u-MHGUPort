"""Build the Gigginox X armor adjustment from the v19 data pack. Standard library only."""
from pathlib import Path
from hashlib import sha256
from struct import unpack_from, pack_into, pack
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
import argparse, io, json
from catalog import tables,sections,U,S

TARGET='romfs/nativeNX/mhgu_de/tundra.bin'
OUT='Gigginox-G2-v19-to-v20.zip'
BEFORE='c5053e6fc1e4583d7a43399ee321898451645b4359ce0bd0bfee351a61f5eb2e'
ARMOR=r'table\armorSeriesData'
UPGRADE=r'table\armorProcessA00'
# MHGU series 853 / 854, verified against armorSeriesData.asd.
# (rarity minus one, regular cap, limit levels, base defense, growth table)
REF=[(7,5,2,108,12),(7,5,2,64,14)]
CURVE={12:(6,6,8,4,8,10),14:(4,4,5,3,5,6)}
def hx(data): return sha256(data).hexdigest()

def read_base(path):
    if path.is_dir(): path=path/TARGET
    if path.suffix.lower()=='.zip':
        with ZipFile(path) as z:
            if z.namelist().count(TARGET)!=1:
                raise ValueError('Expected the original tundra.bin in '+str(path))
            return z.read(TARGET)
    return path.read_bytes()

def records(data):
    for i in range(U(data)):
        h=4+40*i
        name=S(data,U(data,h))
        width=unpack_from('<H',data,h+26)[0]
        first,total,p=unpack_from('<III',data,h+28)
        assert p+width*total<=len(data)
        yield name,first,total,width,h,p

def adjust(src):
    if hx(src)!=BEFORE: raise ValueError('Use the unmodified v19 tundra.bin from the Gigginox G2 mod.')
    assert src[:4]==b'MH4P' and unpack_from('<HH',src,4)==(2,16)
    a=bytearray(src)
    entry=32+14*12
    tag,off,size=unpack_from('<4sII',a,entry)
    assert tag==b'TBLA' and off+size==U(a,entry+16)
    s=a[off:off+size]
    directory=list(records(s))
    found={k:(idx,n,w,h,p)for k,idx,n,w,h,p in directory}
    assert len(found)==len(directory)
    idx,n,w,_,p=found[ARMOR]
    assert (idx,n,w)==(1416,2,127)
    for i,values in enumerate(REF):
        at=p+w*i
        assert U(s,at)==1416+i and s[at+15:at+17]==bytes((1-i,i))
        assert s[at+103:at+108]==bytes((8,4,2,110-44*i,13+2*i))
        s[at+103:at+108]=bytes(values)

    idx,n,w,h,p=found[UPGRADE]
    assert (idx,n,w)==(5583,5,38)
    for i in range(n):
        assert unpack_from('<5H',s,p+i*w)==(1416,1417,0,0,2+i)
    # Keep the existing costs for levels 2 through 6. Use one True Armor
    # Sphere and one Fearsome Maw for the new level 7 on either series.
    last=bytearray(s[p+4*w:p+5*w])
    assert unpack_from('<HBHB',last,10)==(352,1,3308,1) and not any(last[16:])
    pack_into('<H',last,8,7)
    pack_into('<H',last,13,3307)
    end=p+w*n
    boundary=(end+3)&~3
    assert not any(s[end:boundary]) and len(last)==38
    s[end:boundary]=last+bytes(-(end+w)%4)
    delta=len(s)-size
    assert delta==36
    pack_into('<I',s,h+32,n+1)
    # All TBLA names and payloads use offsets relative to this section.
    for _,_,_,_,row,_ in directory:
        for field in (row,row+36):
            old=U(s,field)
            if old>=boundary: pack_into('<I',s,field,old+delta)
    a[off:off+size]=s
    pack_into('<I',a,entry+8,len(s))
    pack_into('<I',a,entry+16,off+len(s))
    return bytes(a)

def verify(before,after):
    x,y=map(lambda data:list(sections(data)),(before,after))
    assert len(x)==len(y)==16 and [k for k in range(16) if x[k]!=y[k]]==[14]
    assert before[:32]==after[:32] and len(after)==len(before)+36
    a,b=list(tables(before)),list(tables(after))
    assert len(a)==len(b)
    changed=set()
    for (k,start,n,h,p),(kk,i,m,g,q) in zip(a,b):
        assert (k,start)==(kk,i)
        if k.startswith('GMD/'):
            assert (n,h,p)==(m,g,q)
            continue
        assert h[4:32]==g[4:32]
        if k==ARMOR and i==1416:
            assert n==m==2
            for j,fields in enumerate(REF):
                orig=p[127*j:127*j+127]
                obs=q[127*j:127*j+127]
                assert obs==orig[:103]+bytes(fields)+orig[108:]
                assert obs[104]+obs[105]==7
                assert sum(obs[6:11])==5
                curve=[obs[106]+sum(CURVE[obs[107]][:lv])for lv in range(7)]
                print('PASS',('Blademaster','Gunner')[j],'Rarity',obs[103]+1,'defense per piece by level',curve)
            changed.add(k)
        elif k==UPGRADE and start==5583:
            assert n==5 and m==6 and q[:len(p)]==p
            assert q[len(p):]==pack('<5HHBHB',1416,1417,0,0,7,352,1,3307,1)+bytes(22)
            changed.add(k)
        else: assert n==m and p==q,(k,start)
    assert changed=={ARMOR,UPGRADE}
    print('PASS All five forge recipes, all prior upgrade recipes, skills, slots, resistances, models, prices, names, weapon and item rows match v19.')
    print('PASS One new shared level 7 recipe for series 1416 and 1417. True Armor Sphere x1 and Fearsome Maw x1.')

def main():
    if not __debug__:raise SystemExit('Run with assertions enabled.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--base',required=True,type=Path,help='v19 mod root, matching tundra.bin, or v3-to-v4 update ZIP')
    p.add_argument('--out',required=True,type=Path,help='New output directory')
    args=p.parse_args()
    if args.out.exists():p.error('Use a new output directory')
    before=read_base(args.base)
    after=adjust(before)
    f=io.BytesIO()
    with ZipFile(f,'w') as z:
        info=ZipInfo(TARGET)
        info.create_system=3
        info.external_attr=0o100644<<16
        z.writestr(info,after,compress_type=ZIP_DEFLATED,compresslevel=9)
    with ZipFile(f) as z:
        assert z.namelist()==[TARGET] and z.testzip() is None
        data=z.read(TARGET)
        assert data==after
        verify(before,data)
    args.out.mkdir(parents=True)
    (args.out/OUT).write_bytes(f.getvalue())
    (args.out/'upgrade.json').write_text(json.dumps({TARGET:{'v19':hx(before),'v20':hx(after)}},indent=2)+'\n')
    print('Update SHA-256',hx(f.getvalue()))
if __name__=='__main__': main()
