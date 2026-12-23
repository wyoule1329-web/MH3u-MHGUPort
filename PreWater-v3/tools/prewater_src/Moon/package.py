from check import *
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from pathlib import Path

def save(name,d):
 zpath=F/name
 with ZipFile(zpath,'w')as z:
  for k,v in d.items():
   zi=ZipInfo(ROOT+k);zi.external_attr=0o100644<<16
   z.writestr(zi,v,compress_type=ZIP_DEFLATED,compresslevel=6)
 with ZipFile(zpath)as z:
  assert z.namelist()==[ROOT+k for k in d]
  assert all(z.read(ROOT+k)==v for k,v in d.items())
 print(name,zpath.stat().st_size)
def main():
 assert hashlib.sha256(core).hexdigest()=='715ff3914139ab0fee1f6b50e31edfb42c98663abfd7ea6d58d35089388062c2'
 out={CORE:plugin(),**makequest(),TUNDRA:labels(tup(TUNDRA)),MON:monster(),MAP:mapfix()}
 check(out)
 old={k:core if k==CORE else tup(k) if k==TUNDRA else get(k)for k in out}
 assert len(old)==7 and all(old[k]!=out[k]for k in old)
 assert len(out[CORE])==len(old[CORE])
 F.mkdir(parents=True,exist_ok=False)
 save('Lucent-Update.zip',out)
 save('1-Quest-and-Combat.zip',{k:v for k,v in out.items() if k not in [MON,MAP]})
 save('2-Lucent.zip',{MON:out[MON]})
 save('3-Tower-3.zip',{MAP:out[MAP]})
 save('Restore-Before-Lucent.zip',old)
 manifest={ROOT+k:{label:hashlib.sha256(d[k]).hexdigest() for label,d in [('before',old),('after',out)]} for k in out}
 (F/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
if __name__=='__main__':main()
