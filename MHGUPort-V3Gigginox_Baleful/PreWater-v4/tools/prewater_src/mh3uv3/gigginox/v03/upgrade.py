"""Package only v3's changed path, verifying the v2 baseline."""
from pathlib import Path
from zipfile import ZipFile,ZipInfo,ZIP_DEFLATED
from hashlib import sha256
import sys,json
def main(v2,v3):
 prior,now=ZipFile(v2),ZipFile(v3)
 assert prior.testzip() is now.testzip() is None
 assert len(prior.namelist())==len(now.namelist()) and len(now.namelist())in (42,121)
 assert set(prior.namelist())==set(now.namelist())
 key='romfs/nativeNX/arc/enemy/em003_12.arc'
 assert [k for k in now.namelist()if prior.read(k)!=now.read(k)]==[key]
 out=Path('Gigginox-G2-v2-to-v3.zip')
 with ZipFile(out,'w')as z:
  info=ZipInfo(key,(2026,1,1,0,0,0));info.external_attr=0o100644<<16
  z.writestr(info,now.read(key),compress_type=ZIP_DEFLATED,compresslevel=6)
 digest=lambda data:sha256(data).hexdigest()
 with ZipFile(out)as z:
  assert z.testzip()is None and z.namelist()==[key]
  assert all(now.read(k)==(z if k==key else prior).read(k)for k in now.namelist())
 delta={key:{'v2':digest(prior.read(key)),'v3':digest(now.read(key))}}
 Path('upgrade.json').write_text(json.dumps(delta,indent=2)+'\n')
 print('PASS v2 + one-file update equals v3 on all',len(now.namelist()),'files. ZIP CRC verified.')
 print('Changed path',key)
if __name__=='__main__':
 if not __debug__:raise RuntimeError('Run with assertions enabled')
 main(*sys.argv[1:])
