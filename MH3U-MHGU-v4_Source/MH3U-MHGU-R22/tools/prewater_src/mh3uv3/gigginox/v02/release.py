"""Create two merge-in overlays. Only game paths are placed in the install ZIPs."""
from mod import az,overlay,P,ZipFile
from zipfile import ZipInfo,ZIP_DEFLATED
from hashlib import sha256
import json
def digest(b):return sha256(b).hexdigest()
def create(path,files):
 with ZipFile(path,'w',compression=ZIP_DEFLATED,compresslevel=6)as z:
  for k,v in sorted(files.items()):
   assert k.startswith(('romfs/','exefs/')) and '..'not in k and chr(92) not in k
   info=ZipInfo(k,(2026,1,1,0,0,0));info.external_attr=0o100644<<16
   z.writestr(info,v,compress_type=ZIP_DEFLATED,compresslevel=6)
 with ZipFile(path)as z:
  assert z.testzip()is None and set(z.namelist())==set(files)
  for k in files:assert z.read(k)==files[k]
 print('PASS',path,len(files),'files. ZIP CRC and every stored file verified.')
 return {k:digest(v)for k,v in files.items()}
def main():
 root=next(k[:-len('exefs/subsdk1')]for k in az.namelist()if k.endswith('exefs/subsdk1'))
 orig={k[len(root):]for k in az.namelist() if k.startswith(root) and not k.endswith('/')}
 prev={k[6:]:overlay.read(k) for k in overlay.namelist() if k.startswith(('Patch/exefs/','Patch/romfs/')) and not k.endswith('/')}
 patch={f.relative_to('Patch').as_posix():f.read_bytes() for f in P('Patch').rglob('*') if f.is_file()}
 assert len(prev)==84 and len(patch)==42
 shared=set(patch)&(orig|prev.keys())
 assert len(shared)==5 and all(k.startswith('exefs/') or 'mhgu_de/' in k for k in shared)
 assert not any('quest' in k and k in orig for k in patch.keys()|prev.keys())
 assert not any('quest' in k and k in prev for k in patch)
 delta='Gigginox-G2-v2-for-Jhen-v6.zip'
 cumulative='Gigginox-G2-v2-with-Jhen-v6-for-PreWater-v4.zip'
 a=create(delta,patch);b=create(cumulative,prev|patch)
 assert {k:digest(d)for k,d in prev.items()}|a==b
 assert len(b.keys()-orig)==112
 assert len([k for k in orig|b.keys() if '/loc/quest/questData/' in k and k.endswith('.ext')])==284
 print('PASS both installs produce identical files, 37 additions over Jhen v6, 5 changes, all 283 existing mod quest headers preserved.')
 man={k:{'before':digest(prev[k] if k in prev else az.read(root+k))if k in shared else None,'after':v}for k,v in a.items()}
 P('manifest.json').write_text(json.dumps({'v6_update':man,'cumulative':b},indent=2)+'\n')
 P('SHA256SUMS.txt').write_text(''.join(digest(P(f).read_bytes())+'  '+f+'\n' for f in (delta,cumulative)))
if __name__=='__main__':main()
