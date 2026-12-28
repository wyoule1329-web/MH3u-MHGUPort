"""Run from the workspace per BUILD.md. A v2 install supplies the working quest and v2 runtime."""
from pathlib import Path
import sys,zipfile
import forge,tower,port,package,test3,test_tower,test_runtime
from port import ROOT,NX
from forge import SUB,IPS,TUNDRA
BASE='69577a5830af871228b845d5c624eed2a3660cc898d9bcdfb7bedddf316459d5'
PATCH='Lucent-v3-update.zip'
ROLLBACK='Lucent-v2-rollback.zip'
FULL='MH3U-Port-Lucent-v3.zip'
def update(src,gu,cafe):
    read=lambda k:src.read(ROOT+k)
    base=tower.STAGE.replace('39d','34d')
    arena=read(base+'a01.arc')
    files={SUB:forge.module(read(SUB)),IPS:forge.ips(read(IPS)),TUNDRA:forge.forge(src,gu,cafe),
           tower.STAGE+'a00.arc':tower.scene(cafe,read(base+'a00.arc'),arena),
           tower.STAGE+'a01.arc':tower.scene(cafe,arena),tower.COMMON:tower.common(cafe,read)}
    files.update(forge.loot(read))
    files.update(tower.hud(cafe,read))
    files={k:b for k,b in files.items() if read(k)!=b}
    print(len(files),'changed files')
    return files
def main(v2,gu,cafe,out,pre):
    assert port.digest(v2)==BASE
    out.mkdir(exist_ok=True,parents=True)
    with zipfile.ZipFile(v2) as src:
        files=update(src,gu,cafe)
        old=lambda k:src.read(ROOT+k)
        read=lambda k:files[k] if k in files else old(k)
        test3.obtained(files[SUB])
        with zipfile.ZipFile(pre) as original:test_runtime.test(original.read(ROOT+SUB),files[SUB])
        test3.drops(read,old)
        test3.gear(read,gu)
        test3.camp(read)
        test_tower.check(read)
        with zipfile.ZipFile(out/PATCH,'w') as delta,zipfile.ZipFile(out/ROLLBACK,'w') as undo:
            for k,b in sorted(files.items()):
                port.write(delta,k,b)
                port.write(undo,k,old(k))
        with zipfile.ZipFile(out/PATCH) as delta,zipfile.ZipFile(out/ROLLBACK) as undo,zipfile.ZipFile(out/FULL,'w') as full:
            assert set(delta.namelist())==set(undo.namelist())=={ROOT+k for k in files}
            for k,b in files.items():
                assert delta.read(ROOT+k)==b and undo.read(ROOT+k)==old(k)
            for entry in src.infolist():
                n=entry.filename
                if n in delta.NameToInfo:package.copy_entry(delta,full,delta.getinfo(n))
                else:package.copy_entry(src,full,entry)
        print('Update and rollback checked. Verifying full archive.')
        with zipfile.ZipFile(out/FULL) as full:
            assert full.namelist()==src.namelist()
            for n in full.namelist():
                assert n.startswith(ROOT)
                assert full.read(n)==read(n[len(ROOT):])
            print(len(full.namelist()),'entries checked against v2 and update.')
    checks=''.join(port.digest(out/p)+'  '+p+'\n' for p in [FULL,PATCH,ROLLBACK])
    (out/'SHA256SUMS.txt').write_text(checks)
    print(checks)
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
