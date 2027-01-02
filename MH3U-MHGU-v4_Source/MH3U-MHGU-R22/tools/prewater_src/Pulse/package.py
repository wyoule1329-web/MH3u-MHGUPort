from common import *
from maps import towerfix,volcano
from icons import icons
from volley import volley
from testlaunch import test
from glacier import glacial
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

def save(name,d):
 path=D/name
 with ZipFile(path,'w')as z:
  for k,v in d.items():
   zi=ZipInfo(ROOT+k);zi.external_attr=0o100644<<16
   z.writestr(zi,v,compress_type=ZIP_DEFLATED,compresslevel=6)
 with ZipFile(path)as z:
  assert z.namelist()==[ROOT+k for k in d]
  assert all(z.read(ROOT+k)==v for k,v in d.items())
 print(name,path.stat().st_size)
def main():
 assert __debug__
 new={CORE:volley(),**icons(),ICE:glacial(),MAP:towerfix(),FIRE:volcano()}
 old={k:current(k)for k in new}
 assert len(new)==6 and all(v!=old[k]for k,v in new.items())
 assert len(plugin)==len(new[CORE])
 test(new[CORE])
 for k,count in [(ICE,3),(MAP,4),(FIRE,1)]:
  before=list(arc(old[k]));after=list(arc(new[k]))
  assert [x[:2]for x in before]==[x[:2]for x in after]
  changes=[a[0]for a,b in zip(before,after)if a!=b]
  assert len(changes)==count
  print(k,changes)
 img=tex.decode(new[HD])
 Image.fromarray(img[864:1008,432:576]).save(D/'Sand-Barioth.png')
 save('Pillars-and-Quills.zip',new)
 split={'1-Lucent-and-Sand-Barioth.zip':[CORE,HD,SD],'2-Glacial-Agnaktor.zip':[ICE],'3-Tower-3.zip':[MAP],'4-Coastal-Volcano.zip':[FIRE]}
 assert sorted(k for ks in split.values()for k in ks)==sorted(new)
 for name,ks in split.items():save(name,{k:new[k]for k in ks})
 save('Restore-Previous.zip',old)
 m={ROOT+k:{label:hashlib.sha256(d[k]).hexdigest() for label,d in [('before',old),('after',new)]}for k in new}
 (D/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
if __name__=='__main__':main()
