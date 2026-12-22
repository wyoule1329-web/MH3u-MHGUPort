"""Load the exact NoSwim snapshot from the release catalog, plus donor inputs."""
from now import *
from collections import Counter,defaultdict
import ast, json, zlib, hashlib, inspect
from pathlib import Path
from functools import lru_cache
from materials import crc
from PIL import Image
def catalog():
 if Path('offline/release.json').exists():return json.loads(Path('offline/release.json').read_text())
 with zipfile.ZipFile('MH3U-MHGU-NoSwim-Source.zip') as z:
  return json.loads(z.read(next(n for n in z.namelist() if n.endswith('/offline/release.json'))))
cat=catalog()
@lru_cache(None)
def package(i):return zipfile.ZipFile(cat['packages'][i])
def snapshot(path):
 size,checksum,index=cat['files'][path]
 raw=package(index).read(ROOT+path)
 assert len(raw)==size and zlib.crc32(raw)==checksum
 return raw
def weapons():
 for src,tpl,old,out in equip.equip_paths():
  if '/weapon/' in src:yield src,NX+tpl.replace(f'{old:03}',f'{out:03}')
 orig=next(ast.literal_eval(a.value)for a in ast.parse(Path('Subspecies/armor.py').read_text()).body if isinstance(a,ast.Assign)and getattr(a.targets[0],'id',None)=='LINES')
 for k,j,src,key,idx,cid,new,tpl in orig+armor.LINES:
  yield armor.eq.weapon(k,cid),NX+f'arc/weapon/w{k:02}/{new:03}.arc'
def crows(src):return list(cafe_arc(CAFE/src))
def arows(path):return list(arc(snapshot(path)))
def select(rows,t):return {n:d for n,g,d in rows if t==g}
def names(b,cafe=False):return mod.parse(equip.le(b) if cafe else b)['material_names']
def mats(b,be=False):
 e='>'if be else '<'
 nm,nt,_,to,mo=struct.unpack_from(e+'5I',b,8)
 labels=['']+[f.cstr(b,to+76*i+12).replace('\\','/')for i in range(nt)]
 for j in range(nm):
  w=list(struct.unpack_from(e+'15I',b,mo+60*j))
  block=b[w[13]:w[13]+w[2]]
  cmds=list(struct.iter_unpack(e+'III',block[:96 if be else 12*(w[6]&4095)]))
  yield w,cmds,labels,block
def teximg(b):return tex.decode(b)
