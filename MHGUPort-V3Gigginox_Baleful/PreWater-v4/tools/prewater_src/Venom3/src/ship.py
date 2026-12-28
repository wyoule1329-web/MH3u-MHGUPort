from venom import *
PACK=Path('VenomHuntsV3.zip')
def write(path,files):
    with zipfile.ZipFile(path,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as dst:
        for n,b in files.items():
            e=zipfile.ZipInfo(ROOT+n,date_time=(2026,12,21,0,0,0))
            e.compress_type=8;e.external_attr=0o100644<<16
            dst.writestr(e,b)
    with zipfile.ZipFile(path) as src:
        assert not src.testzip()
        assert set(src.namelist())=={ROOT+n for n in files}
        for n,d in files.items():assert src.read(ROOT+n)==d
    print(path,path.stat().st_size,sha256(path.read_bytes()).hexdigest(),flush=True)
def build():
    files={f.SUB:module(),f.IPS:f.ips(get(f.IPS)),f.TUNDRA:buildgear(),COM:common()}
    for q in POOLS:files.update(questfile(q))
    for m in DONORS:
        name,b=creature(m)
        files[name]=b
    import journal,equip
    files[f.SUB]=journal.install(files[f.SUB])
    files[f.IPS]=journal.patches(files[f.IPS])
    files.update(journal.art())
    files.update(equip.equipment())
    assert len(files)==75
    write(PACK,files)
if __name__=='__main__':build()
