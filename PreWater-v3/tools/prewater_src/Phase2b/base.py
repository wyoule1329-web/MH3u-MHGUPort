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
K,files=phase_tables(prewater,'Phase2b');ROOT=K['folder']+'/'
v2=os.environ.get("PW_V2")
z=[zipfile.ZipFile(os.environ.get("PW_PHASE2","Phase2/PreWater-Phase2.zip"))]+([zipfile.ZipFile(v2)] if v2 else [zipfile.ZipFile(n) for n in ['Frost/Frost-and-Quills.zip','Pulse/Pillars-and-Quills.zip','Moon/Lucent-Update.zip','Passage/PreWater-Passage.zip','PreWater-v1-EM-Private.zip']])
@lru_cache(None)
def get(n):
 owner,loc,size,digest=files[n]
 for f in z:
  for p in [ROOT+n,'PreWater-v1/'+loc.relative_to(project).as_posix()]:
   if p in f.NameToInfo:
    b=f.read(p)
    assert (size is None or len(b)==size) and hashlib.sha256(b).hexdigest()==digest,n
    return b
 raise KeyError(n)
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
