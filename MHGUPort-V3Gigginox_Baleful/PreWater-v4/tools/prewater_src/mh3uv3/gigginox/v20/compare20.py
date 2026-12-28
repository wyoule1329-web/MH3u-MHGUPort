"""Compare both Gigginox sets with Khezu X using extracted MHGU reference tables."""
from pathlib import Path
from struct import unpack_from
from argparse import ArgumentParser
from catalog import tables,U
from build20 import TARGET, ARMOR, UPGRADE, hx, verify, BEFORE

def table(file,width):
    raw=file.read_bytes()
    assert len(raw)==8+U(raw,4)*width
    return [raw[i:i+width] for i in range(8,len(raw),width)]
def messages(file):
    raw=file.read_bytes()
    return raw[-U(raw,32):].decode('utf8').split('\0')[:-1]
def stats(row,build):
    r,normal,extra,initial,curve=row[103:108]
    result=[initial]
    for step in build[curve][:normal+extra-1]:
        assert step>0
        result.append(result[-1]+step)
    return (r+1,normal,extra,result)

def check(gu,blob):
    asd=table(gu/'table/armorSeriesData.asd',127)
    abd=table(gu/'table/armorBuildData.abd',20)
    apd=table(gu/'table/armorProcessA00.apd',38)
    labels=messages(gu/'eng/table/armorSeriesData_eng.gmd')
    items=messages(gu/'eng/table/itemData_eng.gmd')
    res={(k,idx):data for k,idx,n,h,data in tables(blob)}
    text=res['GMD/armorSeriesData',14160]
    pieces=res[ARMOR,1416]
    forge=[data for (k,i),data in res.items() if k.startswith('table\\armorCreateA') and data[:4]==bytes.fromhex('88058905')]
    assert len(forge)==5 and all(len(row)==42 for row in forge)
    for j,name in enumerate(['Khezu Helm X','Khezu Cap X']):
        a=labels.index(name)//10
        assert a==853+j
        b=1416+j
        donor=asd[a]
        row=pieces[j*127:j*127+127]
        assert U(row)==b and U(donor)==a
        assert row[6:11]==donor[6:11]==bytes([1]*5)
        assert row[13:17]==donor[13:17]
        assert stats(row,abd)==stats(donor,abd)
        assert row[103:108]==donor[103:108]
        for i in range(5):
            assert labels[a*10+i].startswith('Khezu ') and labels[a*10+i].endswith(' X')
            assert text[j*10+i].startswith('Gigginox ') and text[j*10+i].endswith(' X')
        print('PASS',text[j*10],'matches',name,'across five parts and seven levels.',stats(row,abd)[3])
    rec=res[UPGRADE,5583]
    expected=[unpack_from('<H',d,8)[0]for d in apd if 853 in unpack_from('<4H',d)]
    assert expected==list(range(2,8))
    assert [unpack_from('<5H',rec,i) for i in range(0,len(rec),38)]==[(1416,1417,0,0,lv) for lv in expected]
    a,n,b,m=unpack_from('<HBHB',rec,len(rec)-28)
    assert (items[a*2],n,res['GMD/itemData',6608][(b-3304)*2],m)==('True Armor Sphere',1,'Fearsome Maw',1)
    print('PASS 70 armor piece and level combinations, six upgrade rows and both final material names checked.')
if __name__=='__main__':
    if not __debug__: raise SystemExit('Enable assertions.')
    p=ArgumentParser(description=__doc__)
    p.add_argument('--gu',required=True,type=Path)
    p.add_argument('--v19',required=True,type=Path)
    p.add_argument('--v20',required=True,type=Path)
    a=p.parse_args()
    before=(a.v19/TARGET).read_bytes()
    assert hx(before)==BEFORE
    after=(a.v20/TARGET).read_bytes()
    verify(before,after)
    check(a.gu,after)
