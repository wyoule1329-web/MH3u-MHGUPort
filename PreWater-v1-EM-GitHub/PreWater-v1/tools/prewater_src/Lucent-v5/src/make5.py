"""Build and verify a v4 to v5 update, a reverse overlay, and a full v5 archive."""
from lucent5 import *
import test5,sys

def copy_entry(src,dest,info):
    # The verified build uses ordinary ZIP32 entries with no data descriptors.
    assert not info.flag_bits & 9 and info.file_size < 0x7fffffff
    f=src.fp
    f.seek(info.header_offset)
    header=f.read(30)
    assert header[:4]==b'PK\x03\x04'
    clone=copy.copy(info)
    clone.header_offset=dest.fp.tell()
    count=sum(struct.unpack_from('<HH',header,26))+info.compress_size
    payload=f.read(count)
    assert len(payload)==count
    dest.fp.write(header)
    dest.fp.write(payload)
    dest.start_dir=dest.fp.tell()
    dest.filelist.append(clone)
    dest.NameToInfo[clone.filename]=clone
    dest._didModify=True

def build(v4,gu,out,original):
    assert port.digest(v4)==BASE
    out.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(v4) as src:
        old=lambda p:src.read(ROOT+p)
        files=quest(old)
        files[SUB]=rewards(old(SUB),gu)
        expected={ROOT+p for p in (DATA,LINK,QUEST,SUB)}
        with zipfile.ZipFile(out/UPDATE,'w') as delta,zipfile.ZipFile(out/ROLLBACK,'w') as undo:
            for path,content in sorted(files.items()):
                assert content!=old(path)
                port.write(delta,path,content)
                port.write(undo,path,old(path))
        with zipfile.ZipFile(out/UPDATE) as delta,zipfile.ZipFile(out/ROLLBACK) as undo:
            assert expected==set(delta.namelist())==set(undo.namelist())
            for path,content in files.items():
                assert delta.read(ROOT+path)==content and undo.read(ROOT+path)==old(path)
            read=lambda p:delta.read(ROOT+p) if ROOT+p in expected else old(p)
            test5.check_quest(read,old,src,gu)
            test5.check_module(read(SUB),old(SUB),gu)
            with zipfile.ZipFile(original) as base:
                test5.sim.test(base.read(ROOT+SUB),read(SUB))
            print('Verified update and v4 rollback. Building the complete archive.')
            with zipfile.ZipFile(out/FULL,'w') as full:
                for n in src.namelist():
                    donor=delta if n in expected else src
                    copy_entry(donor,full,donor.getinfo(n))
            with zipfile.ZipFile(out/FULL) as full:
                assert full.namelist()==src.namelist()
                for n in full.namelist():
                    assert n.startswith(ROOT) and full.read(n)==read(n[len(ROOT):])
                print(len(full.namelist()),'entries read back. 4 changed and all other files match v4.')
    checks=''.join(port.digest(out/name)+'  '+name+'\n' for name in [UPDATE,ROLLBACK,FULL])
    (out/'SHA256SUMS.txt').write_text(checks)
    print(checks)
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
