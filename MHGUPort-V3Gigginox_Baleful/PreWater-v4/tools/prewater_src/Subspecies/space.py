import os,hashlib,pathlib as p
def dedup(a,b):
 a=p.Path(a);b=p.Path(b)
 if a.samefile(b):return
 assert a.is_file() and b.is_file() and not b.is_symlink() and not a.is_symlink()
 assert a.read_bytes()==b.read_bytes()
 sha=hashlib.sha256(a.read_bytes()).digest()
 tmp=b.with_suffix('.matchtmp')
 os.link(a,tmp);os.replace(tmp,b)
 assert hashlib.sha256(b.read_bytes()).digest()==sha
 print(a,b)
for a,b in [('VenomHunts-V1-Update.zip','VenomHunts.zip'),('shared/downloads/Lucent-update.zip','Lucent/build/Lucent-overlay.zip'),('VenomHuntsV3-4.zip','VenomHuntsV2-4.zip'),('CoastalVolcanoV3-1.zip','CoastalVolcanoV2-1.zip'),('SandyPlainsV8-1.zip','SandyPlainsV7-1.zip')]:
 for x in [p.Path(b),*list(p.Path('.').glob('*/build/'+b))]:dedup(a,x)
