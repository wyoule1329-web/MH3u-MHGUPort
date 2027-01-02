"""Build a three-file overlay only when every other file is byte-identical to v1."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from hashlib import sha256
import sys,json
def main(v1,v2):
 prior,now=ZipFile(v1),ZipFile(v2)
 assert prior.testzip() is now.testzip() is None
 assert len(prior.namelist())==len(now.namelist()) and len(now.namelist())in (42,121)
 assert set(prior.namelist())==set(now.namelist())
 changes={k:now.read(k)for k in now.namelist()if prior.read(k)!=now.read(k)}
 assert set(changes)=={'romfs/nativeNX/'+x for x in ('arc/enemy/em003_12.arc','mhgu_de/micon_sd.tex','mhgu_de/micon_hd.tex')}
 out=Path('Gigginox-G2-v1-to-v2.zip')
 with ZipFile(out,'w')as z:
  for k,v in sorted(changes.items()):
   info=ZipInfo(k,(2026,1,1,0,0,0));info.external_attr=0o100644<<16
   z.writestr(info,v,compress_type=ZIP_DEFLATED,compresslevel=6)
 digest=lambda data:sha256(data).hexdigest()
 with ZipFile(out)as z:
  assert z.testzip()is None and set(z.namelist())==set(changes)
  assert all(now.read(k)==(z if k in changes else prior).read(k)for k in now.namelist())
 delta={k:{'v1':digest(prior.read(k)),'v2':digest(v)}for k,v in changes.items()}
 Path('upgrade.json').write_text(json.dumps(delta,indent=2)+'\n')
 print('PASS v1 + three-file update equals v2 on all',len(now.namelist()),'files. ZIP CRC verified.')
 print('  Changed paths',*sorted(changes),sep='\n    ')
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Run with assertions enabled')
 main(*sys.argv[1:])
