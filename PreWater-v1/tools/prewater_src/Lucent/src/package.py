"""Combine the overlay with the corrected build, then verify all contents."""
import sys, zipfile, json, struct, copy, hashlib
from pathlib import Path
import port, names, runtime
from port import ROOT, NX
from build import CHANGED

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

def pack(base,out):
    full=out/'MH3U-Port-Lucent.zip'
    with zipfile.ZipFile(base) as src,zipfile.ZipFile(out/'Lucent-overlay.zip') as delta,zipfile.ZipFile(out/'Restore-original-files.zip') as undo:
        originals=set(src.namelist())
        changes=set(delta.namelist())
        assert originals&changes==set(undo.namelist())=={ROOT+n for n in CHANGED}
        for name in undo.namelist():assert src.read(name)==undo.read(name)
        assert delta.read(ROOT+'exefs/subsdk1')==runtime.extend(src.read(ROOT+'exefs/subsdk1'))
        assert delta.read(ROOT+names.TUNDRA)==names.labels(src.read(ROOT+names.TUNDRA))
        with zipfile.ZipFile(full,'w') as dest:
            for n in sorted(originals|changes):
                source=delta if n in changes else src
                copy_entry(source,dest,source.getinfo(n))
        print('Checking all files',flush=True)
        with zipfile.ZipFile(full) as check:
            assert len(check.namelist())==len(set(check.namelist()))==len(originals)+14
            for n in check.namelist():
                assert check.read(n)==(delta if n in changes else src).read(n),n
            def read(n):return check.read(ROOT+n)
            for q in port.QUESTS+[runtime.Q]:port.quest(read,q)
            print(len(check.namelist()),'files verified, 11 quest bundles match')
            print('New ARC member count',sum(len(list(port.arc(check.read(n)))) for n in changes if n.endswith('.arc')))
    with (out/'SHA256SUMS.txt').open('w') as f:
        for name in [full.name,'Lucent-overlay.zip','Restore-original-files.zip']:
            print(port.digest(out/name),name,sep='  ',file=f)
if __name__=='__main__':pack(Path(sys.argv[1]),Path(sys.argv[2]))
