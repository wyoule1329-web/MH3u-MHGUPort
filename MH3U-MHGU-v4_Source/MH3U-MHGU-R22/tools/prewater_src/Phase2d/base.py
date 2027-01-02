import sys,json,struct,hashlib,zipfile,re,os,math,zlib
from pathlib import Path
from functools import lru_cache
from collections import Counter,defaultdict
if not __debug__:raise SystemExit('Enable assertions')
here=Path(__file__).resolve().parent
project=Path(os.environ.get("PW_PROJECT",here.parents[2])).resolve()
sys.path[:0]=[str(project/'tools/prewater_src/Coastal-Volcano-v7/src'),str(project/'tools')]
import prewater,port,xfs,tex,arcpack
from port import NX,arc
from build import pack,encode
from prewater_src.prewater_v1 import phase_tables
K,files=phase_tables(prewater,'Phase2d');ROOT=K['folder']+'/'
installed=os.environ.get('PW_MOD')
layers=[zipfile.ZipFile(p) for p in json.loads(os.environ.get('PW_LAYERS','[]'))] if not installed else []
@lru_cache(None)
def get(n):
 owner,loc,size,digest=files[n]
 if installed:
  b=(Path(installed)/n).read_bytes()
 else:
  f=next((a for a in layers if ROOT+n in a.NameToInfo),None)
  if f is None:raise FileNotFoundError('Use rebuild.py with your previous install. Missing '+n)
  b=f.read(ROOT+n)
 assert (size is None or len(b)==size) and hashlib.sha256(b).hexdigest()==digest,n
 return b
GREEN=NX+'arc/enemy/em037_12.arc'
def mp(m):return NX+'loc/arc/stage/map_com/m%02d.arc'%m
def qarc(q):return NX+'loc/arc/quest/q%07d.arc'%q
def qdata(q):return NX+'loc/quest/questData/questData_%07d.ext'%q
def qlink(q):return NX+'loc/quest/questLink/questLink_%07d.qdl'%q
def u(b,i):return struct.unpack_from('<I',b,i)[0]
def h(b,i):return struct.unpack_from('<H',b,i)[0]
def sf(i):return struct.unpack('<f',struct.pack('<I',i))[0]
CORE='exefs/subsdk1'
core=get(CORE)
sys.path.insert(0,str(Path(os.environ.get('PW_PRIOR',here.parent/'Phase2')).resolve()))
import numpy as np,sbc,mod,waypoint,fields
gu=Path(os.environ.get('PW_GU','scratch/gu/nativeNX'))
STEEL=NX+'arc/enemy/em045_12.arc'
SAND=NX+'arc/enemy/em042_12.arc'
def area(a):return NX+f'arc/stage/m40d/a{a:02}.arc'
def items(n):return list(arc(get(n)))
def replace(n,func):
 old=items(n);new=[(k,t,func(k,t,b))for k,t,b in old]
 print(n,[(k.split('/')[-1],len(b),len(c))for (k,t,b),(_,_,c)in zip(old,new) if b!=c][:14])
 assert old!=new
 data=pack(new);assert list(arc(data))==new
 return data
import importlib.util
spec=importlib.util.spec_from_file_location('sp',project/'tools/prewater_src/Sandy-Plains-v8/src/fields.py')
sp=importlib.util.module_from_spec(spec)
spec.loader.exec_module(sp)
sp.CAFE=Path(os.environ.get('PW_MH3U','scratch/3u'))
MOD=0x58a15856
MRL=0x2749c8a8
TEX=0x241f5deb
M40=mp(40)
@lru_cache(None)
def stage():return {n:b for n,t,b in items(M40) if not n.endswith('-info') or b.startswith(b'SIS')}
def room(a,key):return next(b for k,b in stage().items()if k.endswith(f'm05a{a:02}d-'+key))
def pp(a):return f'stage/_point_pos/map05/m05a{a:02}'
def ww(a):return f'stage/_way_point/map05/m05a{a:02}'
def meshlib(a):
 rows=items(area(a))
 models=[(n,b)for n,t,b in rows if t==MOD]
 for n,b in models:
  obj=mod.parse(b)
  lib=next(d for k,t,d in rows if k==n and t==MRL)
  refs=[]
  for j in range(len(obj['material_names'])):
   w=struct.unpack_from('<15I',lib,u(lib,24)+60*j)
   idx=u(lib,w[13]+(88 if w[2]==608 else 124))-1
   st=u(lib,20)+76*idx+12
   path=lib[st:st+64].split(b'\0')[0].decode().replace('\\','/')
   refs.append((path,w))
  yield n,obj,refs,lib

RUST=NX+'arc/enemy/em055_12.arc'
SHARED=NX+'arc/stage/m40d/m40d.arc'
