"""Build and test small, in-place NoSwim overlay downloads."""
from preview_models import *
from live import runtime
import io
import stats_test,profile_test,records,check_models,check_hud
WEAPONS='NoSwim-Smithy-1-Weapons.zip'
CORE='NoSwim-Smithy-2-Records.zip'
def write_zip(filename,items):
 buf=io.BytesIO()
 with zipfile.ZipFile(buf,'w')as z:
  for n,d in sorted(items.items()):
   assert n.startswith(('romfs/','exefs/'))and '..'not in n and '\\'not in n
   info=zipfile.ZipInfo(n)
   info.external_attr=0o100644<<16
   z.writestr(info,d,compress_type=8,compresslevel=9)
 dst=Path(filename)
 if dst.exists():assert dst.read_bytes()==buf.getvalue()
 else:dst.write_bytes(buf.getvalue())
 dst.chmod(0o644)
 print(filename,dst.stat().st_size,hashlib.sha256(dst.read_bytes()).hexdigest())
def unpack():
 out={}
 for n in (WEAPONS,CORE):
  with zipfile.ZipFile(n)as z:
   assert z.testzip()is None
   for fpath in z.namelist():
    assert fpath not in out
    out[fpath]=z.read(fpath)
 return out
def verify():
 files=unpack()
 assert len(files)==19
 check_models.verify(files)
 b=files[f.SUB]
 assert b==records.build()and len(b)==len(runtime)
 assert b[0x183000:0x183020]==runtime[0x183000:0x183020]
 for i in range(3):
  off,_,size=struct.unpack_from('<III',b,16+i*16);h=0xa0+i*32
  if any(b[h:h+32]):assert hashlib.sha256(b[off:off+size]).digest()==b[h:h+32]
 profile_test.verify(b,files)
 stats_test.verify(b);stats_test.hooks(b)
 check_hud.verify(b)
 print('All checks passed on the packaged files')
if __name__=='__main__':
 out=assets()
 write_zip(WEAPONS,out)
 write_zip(CORE,{f.SUB:records.build()})
 verify()
