"""Check the delivered overlay and the four-file restore package."""
from pathlib import Path
import sys, zipfile, json, struct
import numpy as np
import test_tower, emc, build, port, runtime, names, tex
from port import ROOT,NX

def verify(folder):
    with zipfile.ZipFile(folder/'Lucent-overlay.zip') as z, zipfile.ZipFile(folder/'Restore-original-files.zip') as back:
        def read(p):return z.read(ROOT+p)
        def old(p):return back.read(ROOT+p)
        hashes=json.loads((folder/'lucent-files.json').read_text())
        assert len(hashes)==40 and set(hashes)==set(port.index(z))
        assert build.CHANGED==set(port.index(back))
        for p,h in hashes.items():assert port.sha(read(p))==h
        assert runtime.extend(old('exefs/subsdk1'))==read('exefs/subsdk1')
        assert names.labels(old(names.TUNDRA))==read(names.TUNDRA)
        s=read(names.TUNDRA)[44:]
        def lookup(i):return s[i:].split(b'\0')[0].decode()
        for i in range(7):
            assert lookup(struct.unpack_from('<I',s,40+8*i)[0])==names.MOON[i]
            assert lookup(struct.unpack_from('<I',s,92+4*i)[0])==names.LUCENT[i]
        for path,cell in build.ATLASES.items():
            x=cell*(build.CELL%7)
            y=cell*(build.CELL//7)
            a=tex.decode(old(path))
            b=tex.decode(read(path))
            assert a[y:y+cell,x:x+cell,3].max()==0
            assert b[y:y+cell,x:x+cell,3].max()==255
            b[y:y+cell,x:x+cell]=a[y:y+cell,x:x+cell]
            assert np.array_equal(a,b)
        print('All 40 overlay hashes, 4 rollback paths, 14 new labels and both icon atlases verified.')
        qid=build.Q
        q=read(NX+f'loc/quest/questData/questData_{qid}.ext')
        assert q[0x12:0x15]==bytes([14,5,18]) and q[0x16]==50
        assert q[0x64:0x68]==bytes([37,0,0,0]) and q[0xd6]==200+build.CELL
        assert struct.unpack_from('<BHH',q,31)==(1,37,1)
        assert struct.unpack_from('<BHH',q,41)==(8,37,1)
        for j,lang in enumerate(build.LANGS):
            ref=q[227+j*20:243+j*20].split(b'\0')[0].decode()
            assert ref==qid+'_'+lang
            gmd=read(NX+f'{lang}/quest/questData/questData_{ref}.gmd')
            count,_,size,n=struct.unpack_from('<4I',gmd,24)
            assert count==7 and len(gmd)==41+n+size
            assert gmd[40:40+n]==('questData_'+qid).encode()
            assert len(gmd[-size:].decode().split('\0'))==8
        print('Quest verified',port.quest(read,runtime.Q))
        rows=list(port.arc(read(NX+'arc/enemy/em037_02.arc')))
        attack=next(b for n,t,b in rows if n.endswith('em037_00_attackdata'))
        shell=next(b for n,t,b in rows if n.endswith('em037_00_00_hitdata'))
        assert shell[32]==2
        assert [struct.unpack_from('<H',attack,20+i*32)[0] for i in [5,6,9,10,17,30]]==[50,50,60,50,50,45]
        cmd=next(b for n,t,b in rows if t==0x3aabba02)
        ver,groups=emc.parse(cmd)
        assert ver==0x20120804 and emc.build(groups)==cmd
        assert groups[1][9]==bytes([20,114,255])
        assert all(b'\x92\x00' not in x for x in groups[1][:120])
        assert groups[8][0].count(bytes([2,1]))==29
        count=sum(len(list(port.arc(read(n)))) for n in hashes if n.endswith('.arc'))
        assert count==1145
        print('All',count,'ARC entries, six power values, the command table and projectile status verified.')
        test_tower.check(read)
if __name__=='__main__':verify(Path(sys.argv[1]))
